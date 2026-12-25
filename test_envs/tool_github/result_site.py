"""Publish the result of a GitHub request to the MkDocs site.

The reports are kept on the `ct-result_0000` branch. The site is built from a documentation
revision plus the reports of that branch, so a result page needs no commit on `main`.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from test_envs.tool_github.github_reporter import (
    capture_names,
    load_reported,
    markdown_report_path,
    page_name,
    site_url,
)
from test_envs.tool_github.group_page import group_page_name, render_group_page, write_group_index
from test_envs.tool_github.latency import LATENCY_FILE
from test_envs.tools.mkdocs_reporter import MarkdownReporter
from test_envs.tools.result_normalizer import ResultRecord

BRANCH = "ct-result_0000"
PUSH_ATTEMPTS = 5


def _git(*arguments: str, cwd: str | Path = ".", check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *arguments], cwd=cwd, check=check, text=True, stdout=subprocess.PIPE)


def _fetch_results() -> str:
    """Return the commit of the results branch, or an empty string when it does not exist."""
    if not _git("ls-remote", "--heads", "origin", BRANCH).stdout.strip():
        return ""
    _git("fetch", "--quiet", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
    return _git("rev-parse", f"origin/{BRANCH}").stdout.strip()


def copy_report(result: ResultRecord, reports_root: Path, docs_root: Path) -> Path:
    """Copy one report and its captures into the MkDocs result folder."""
    source = markdown_report_path(result, reports_root / "markdown")
    target = docs_root / "tests" / page_name(result)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    for name in capture_names(result):
        shutil.copyfile(source.parent / name, target.parent / name)
    return target


def write_group_page(results: list[ResultRecord], reports_root: Path, docs_root: Path) -> Path:
    """Write the page of one group request."""
    latency = reports_root / LATENCY_FILE
    target = docs_root / "tests" / group_page_name(results)
    target.parent.mkdir(parents=True, exist_ok=True)
    page = render_group_page(
        results,
        os.getenv("GITHUB_REPOSITORY", "owner/repository"),
        os.getenv("ISSUE_NUMBER", ""),
        latency.read_text(encoding="utf-8") if latency.is_file() else "",
    )
    target.write_text(page, encoding="utf-8")
    return target


def publish(reports_root: Path) -> str:
    """Commit the reports of this request to the results branch and return the commit."""
    results = load_reported(reports_root)
    if not results:
        raise FileNotFoundError(f"No report exists under {reports_root}")
    names = ", ".join(f"{result.test_id} {result.execution_id}" for result in results)
    for _ in range(PUSH_ATTEMPTS):
        current = _fetch_results()
        with tempfile.TemporaryDirectory() as temporary:
            tree = Path(temporary) / "results"
            _git("worktree", "add", "--quiet", "--detach", str(tree), current or "HEAD")
            try:
                if not current:
                    _git("checkout", "--quiet", "--orphan", BRANCH, cwd=tree)
                    _git("rm", "-rfq", ".", cwd=tree)
                for result in results:
                    copy_report(result, reports_root, tree / "docs")
                if len(results) > 1:
                    write_group_page(results, reports_root, tree / "docs")
                _git("add", "docs", cwd=tree)
                _git("commit", "--quiet", "-m", f"result: {names}", cwd=tree)
                commit = _git("rev-parse", "HEAD", cwd=tree).stdout.strip()
                # Another request can push first; then start again from its commit.
                if _git("push", "--quiet", "origin", f"HEAD:refs/heads/{BRANCH}", cwd=tree, check=False).returncode == 0:
                    return commit
            finally:
                _git("worktree", "remove", "--force", str(tree))
                if not current:
                    _git("branch", "-D", BRANCH, check=False)
    raise RuntimeError(f"Could not push the result to {BRANCH}")


def add_results() -> str:
    """Add the published results to docs/ and refresh the result indexes."""
    commit = _fetch_results()
    if commit:
        _git("checkout", commit, "--", "docs/tests")
    MarkdownReporter().refresh()
    write_group_index(Path("docs"))
    return commit


def deploy(docs_ref: str) -> None:
    """Deploy the documentation of docs_ref with all published results."""
    while True:
        shutil.rmtree("docs")
        _git("checkout", docs_ref, "--", "docs", "mkdocs.yml")
        commit = add_results()
        subprocess.run([sys.executable, "-m", "mkdocs", "gh-deploy", "--force", "--strict"], check=True)
        # A request that finished during the build must not disappear from the site.
        if _fetch_results() == commit:
            return


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish GitHub request results to the MkDocs site")
    commands = parser.add_subparsers(dest="command", required=True)
    publish_command = commands.add_parser("publish", help="Commit the reports to the results branch")
    publish_command.add_argument("--reports-root", type=Path, default=Path("test_reports"))
    commands.add_parser("add-results", help="Add the published results to docs/")
    deploy_command = commands.add_parser("deploy", help="Build and deploy the site (CI only, replaces docs/)")
    deploy_command.add_argument("--docs-ref", required=True, help="Documentation revision, normally the latest tag")
    args = parser.parse_args()
    if args.command == "publish":
        commit = publish(args.reports_root)
        print(commit)
        if os.getenv("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
                output.write(f"commit={commit}\n")
                page = page_name(load_reported(args.reports_root)[-1]).removesuffix(".md")
                output.write(f"page_url={site_url(os.environ['GITHUB_REPOSITORY'])}/tests/{page}.html\n")
    elif args.command == "add-results":
        add_results()
    else:
        if os.getenv("GITHUB_ACTIONS") != "true":
            parser.error("deploy replaces docs/ and runs only in GitHub Actions")
        deploy(args.docs_ref)


if __name__ == "__main__":
    main()
