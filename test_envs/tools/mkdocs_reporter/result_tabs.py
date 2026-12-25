"""MkDocs hook: show the DB Branch of each Test Result, and one tab for each DB Branch in the overview."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mkdocs.config.defaults import MkDocsConfig
    from mkdocs.structure.files import File, Files
    from mkdocs.structure.pages import Page

MARKER = "<!-- result-tabs -->"
ROWS = 20
_REF = "refs/remotes/origin/ct-result_*"
_EXECUTION_ID = re.compile(r"(?:^|__)(\d{8}[-_]\d{6}(?:_\d{6})*)$")
_ROW = re.compile(r"^\| ([^|]+) \| ([^|]*) \|$", re.MULTILINE)
_LINK = re.compile(r"\]\((?:\./)?([^()/]+)\.md\)")
_TABLE = re.compile(r"^\|.*\|[ ]*\n\|[-:| ]+\|[ ]*\n(?:\|.*\|[ ]*(?:\n|\Z))+", re.MULTILINE)
_PAGES = {"groups": "Group Results", "pytest": "Pytest Results", "unittest": "Unittest Results"}
_RUNNERS = {
    "local": ("Local", "-"),
    "self_hosted_runner": ("**Remote**", "Self-hosted Runner"),
    "github_local_runner": ("**Remote**", "Self-hosted Runner"),  # Name in older results.
    "github_hosted_runner": ("**Remote**", "GitHub-hosted Runner"),
}


def _git(*arguments: str) -> list[str]:
    try:
        return subprocess.run(
            ["git", *arguments], check=True, text=True, encoding="utf-8", capture_output=True
        ).stdout.splitlines()
    except (OSError, subprocess.CalledProcessError):
        return []


def branch_pages() -> dict[str, set[str]]:
    """Return the result pages of every ct-result branch, the newest branch first."""
    refs = sorted(_git("for-each-ref", "--format=%(refname)", _REF), reverse=True)
    return {
        ref.rpartition("/")[2]: {
            path.removeprefix("docs/") for path in _git("ls-tree", "-r", "--name-only", ref) if path.endswith(".md")
        }
        for ref in refs
    }


def _row(file: File, execution_id: str) -> str:
    values = {key.strip(): value.strip() for key, value in reversed(_ROW.findall(file.content_string))}
    folder, name = PurePosixPath(file.src_uri).parts[1:]
    date = f"{execution_id[:4]}-{execution_id[4:6]}-{execution_id[6:8]} {execution_id[9:11]}:{execution_id[11:13]}"
    test = name.partition("__")[0] + "-*" if folder == "groups" else name.partition("__")[0]
    if folder == "unittest":
        test = "Unittest"
    result = values.get("Passed" if folder == "groups" else "Pass" if folder == "unittest" else "Result", "-")
    mode = values.get("Fixture mode", "-")
    place, runner = _RUNNERS.get(values.get("test_environment", "local"), ("-", "-"))
    if runner == "Self-hosted Runner" and values.get("test_name"):
        runner += f" `{values['test_name']}`"
    return f"| {date} | [`{test}`](../tests/{folder}/{name}) | **{result.strip('*')}** | {mode} | {place} | {runner} |"


def _tab(name: str, files: list[tuple[str, File]]) -> str:
    parts = []
    for folder, title in _PAGES.items():
        entries = sorted(
            (entry for entry in files if entry[1].src_uri.startswith(f"tests/{folder}/")),
            key=lambda entry: entry[0].replace("-", "_"),
            reverse=True,
        )
        if entries:
            count = f"latest {ROWS} of {len(entries)}" if len(entries) > ROWS else str(len(entries))
            rows = "\n".join(_row(file, execution_id) for execution_id, file in entries[:ROWS])
            parts.append(
                f"**[{title}](../tests/{folder}/index.md)**: {count}\n\n"
                f"| Date | Test | Result | Fixture mode | Remote / Local | Runner |\n|---|---|---|---|---|---|\n{rows}"
            )
    text = "\n\n".join(parts) or "The working folder does not contain these results. Open this page on the website."
    return f'=== "{name}"\n\n' + "\n".join(f"    {line}" if line else "" for line in text.split("\n"))


def render_tabs(files: list[File], branches: dict[str, set[str]]) -> str:
    """Return one tab for each branch. A page that is on no ct-result branch belongs to main."""
    groups: dict[str, list[tuple[str, File]]] = {name: [] for name in [*branches, "main"]}
    for file in files:
        path = PurePosixPath(file.src_uri)
        execution = _EXECUTION_ID.search(path.stem)
        if execution and path.suffix == ".md" and path.parts[0] == "tests" and path.parts[1] in _PAGES:
            branch = next((name for name, pages in branches.items() if file.src_uri in pages), "main")
            groups[branch].append((execution[1], file))
    return "\n\n".join(_tab(name, entries) for name, entries in groups.items())


def add_branch_column(markdown: str, folder: str, docs: Path, branches: dict[str, set[str]]) -> str:
    """Add a DB Branch column to every table whose rows link to result pages of this folder."""

    def branch_of(stem: str) -> str:
        return next((name for name, pages in branches.items() if f"tests/{folder}/{stem}.md" in pages), "main")

    def cell(line: str) -> str:
        link = _LINK.search(line)
        if not link:
            return ""
        if _EXECUTION_ID.search(link[1]):
            return branch_of(link[1])
        # The history page of a TEST ID can contain the results of several branches.
        found = {branch_of(path.stem) for path in (docs / "tests" / folder).glob(f"{link[1]}__*.md")}
        return ", ".join(name for name in [*branches, "main"] if name in found)

    def table(match: re.Match[str]) -> str:
        header, separator, *rows = match[0].rstrip("\n").split("\n")
        cells = [cell(row) for row in rows]
        if not any(cells):
            return match[0]
        lines = [f"{header} DB Branch |", f"{separator}---|", *(f"{row} {value or '-'} |" for row, value in zip(rows, cells))]
        return "\n".join(lines) + "\n"

    return _TABLE.sub(table, markdown)


def on_page_markdown(markdown: str, *, page: Page, config: MkDocsConfig, files: Files) -> str:
    path = PurePosixPath(page.file.src_uri)
    if path.parts[0] == "tests" and path.parent.name in _PAGES and not _EXECUTION_ID.search(path.stem):
        return add_branch_column(markdown, path.parent.name, Path(config.docs_dir), branch_pages())
    if MARKER not in markdown:
        return markdown
    return markdown.replace(MARKER, render_tabs([file for file in files if file.inclusion.is_included()], branch_pages()))
