"""Publish the result of a GitHub request to the MkDocs site.

The reports are kept on the `ct-result_NNNN` branches. New reports go to the branch with the
highest number. The site is built from a documentation revision plus the reports of all these
branches, so a result page needs no commit on `main`.
"""

from __future__ import annotations

import argparse
import os
import re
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

BRANCH_PREFIX = "ct-result_"
RESULTS = "docs/tests"
PUSH_ATTEMPTS = 5


def _git(*arguments: str, cwd: str | Path = ".", check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *arguments], cwd=cwd, check=check, text=True, stdout=subprocess.PIPE)


def _fetch_results() -> dict[str, str]:
    """Fetch every results branch and return its commit, the highest number last."""
    heads = _git("ls-remote", "--heads", "origin", f"{BRANCH_PREFIX}*").stdout
    names = sorted(re.findall(rf"refs/heads/({BRANCH_PREFIX}\d{{4}})$", heads, re.MULTILINE))
    if names:
        _git("fetch", "--quiet", "origin", *(f"+refs/heads/{name}:refs/remotes/origin/{name}" for name in names))
    return {name: _git("rev-parse", f"refs/remotes/origin/{name}").stdout.strip() for name in names}


def add_branch() -> str:
    """Create the next empty results branch on GitHub and return its name."""
    names = list(_fetch_results())
    name = f"{BRANCH_PREFIX}{int(names[-1].removeprefix(BRANCH_PREFIX)) + 1 if names else 0:04}"
    tree = subprocess.run(["git", "mktree"], input="", check=True, text=True, stdout=subprocess.PIPE).stdout.strip()
    commit = _git("commit-tree", tree, "-m", f"result: start {name}").stdout.strip()
    _git("push", "--quiet", "origin", f"{commit}:refs/heads/{name}")
    return name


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
        branches = _fetch_results()
        if not branches:
            add_branch()
            branches = _fetch_results()
        branch, current = list(branches.items())[-1]
        with tempfile.TemporaryDirectory() as temporary:
            tree = Path(temporary) / "results"
            _git("worktree", "add", "--quiet", "--detach", str(tree), current)
            try:
                for result in results:
                    copy_report(result, reports_root, tree / "docs")
                if len(results) > 1:
                    write_group_page(results, reports_root, tree / "docs")
                _git("add", "docs", cwd=tree)
                _git("commit", "--quiet", "-m", f"result: {names}", cwd=tree)
                commit = _git("rev-parse", "HEAD", cwd=tree).stdout.strip()
                # Another request can push first; then start again from its commit.
                if _git("push", "--quiet", "origin", f"HEAD:refs/heads/{branch}", cwd=tree, check=False).returncode == 0:
                    return commit
            finally:
                _git("worktree", "remove", "--force", str(tree))
    raise RuntimeError(f"Could not push the result to {branch}")


def add_results() -> dict[str, str]:
    """Add the results of all branches to docs/ and refresh the result indexes."""
    branches = _fetch_results()
    for commit in branches.values():
        if _git("ls-tree", commit, RESULTS).stdout:  # A new branch is empty.
            _git("checkout", commit, "--", RESULTS)
    MarkdownReporter().refresh()
    write_group_index(Path("docs"))
    return branches


def deploy(docs_ref: str) -> None:
    """Deploy the documentation of docs_ref with all published results."""
    while True:
        shutil.rmtree("docs")
        _git("checkout", docs_ref, "--", "docs", "mkdocs.yml")
        branches = add_results()
        subprocess.run([sys.executable, "-m", "mkdocs", "gh-deploy", "--force", "--strict"], check=True)
        # A request that finished during the build must not disappear from the site.
        if _fetch_results() == branches:
            return


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish GitHub request results to the MkDocs site")
    commands = parser.add_subparsers(dest="command", required=True)
    publish_command = commands.add_parser("publish", help="Commit the reports to the newest results branch")
    publish_command.add_argument("--reports-root", type=Path, default=Path("test_reports"))
    commands.add_parser("add-results", help="Add the published results to docs/")
    commands.add_parser("add-branch", help="Create the next results branch on GitHub")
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
    elif args.command == "add-branch":
        print(add_branch())
    else:
        if os.getenv("GITHUB_ACTIONS") != "true":
            parser.error("deploy replaces docs/ and runs only in GitHub Actions")
        deploy(args.docs_ref)


if __name__ == "__main__":
    main()
