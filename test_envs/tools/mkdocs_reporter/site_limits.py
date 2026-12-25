"""Keep the published result views small while retaining the Markdown archive."""

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from mkdocs.config.defaults import MkDocsConfig
    from mkdocs.structure.files import File, Files
    from mkdocs.structure.pages import Page


RECENT_EXECUTION_LIMIT = 20
RECENT_EXECUTION_NOTE = f"""!!! note "Why show only {RECENT_EXECUTION_LIMIT} executions?"
    The site publishes the latest {RECENT_EXECUTION_LIMIT} Pytest executions and
    the latest {RECENT_EXECUTION_LIMIT} Unittest executions. This keeps the result
    pages and search index smaller. The full Markdown archive is in `docs/tests/`
    in the repository.
"""

_PYTEST = PurePosixPath("tests/pytest")
_UNITTEST = PurePosixPath("tests/unittest")
_RESULT_FOLDERS = {_PYTEST, _UNITTEST}
_EXECUTION_ID = re.compile(r"\d{8}[-_]\d{6}(?:_\d{6})*")
_GITHUB_REQUEST = re.compile(r"^\| test_request \| github_issue \|", re.MULTILINE)
_REPORT_LINK = re.compile(r"\]\(([^()]+\.md)\)")


def execution_sort_key(execution_id: str) -> str:
    return execution_id.replace("-", "_", 1)


def _execution_key(path: PurePosixPath) -> str | None:
    if path.suffix != ".md" or path.parent not in _RESULT_FOLDERS:
        return None
    execution_id = path.stem
    if path.parent == _PYTEST:
        _, _, execution_id = execution_id.partition("__")
    if _EXECUTION_ID.fullmatch(execution_id):
        return execution_sort_key(execution_id)
    return None


def on_files(files: Files, *, config: MkDocsConfig) -> Files:
    executions: dict[PurePosixPath, list[tuple[str, File]]] = {
        folder: [] for folder in _RESULT_FOLDERS
    }
    for file in files:
        path = PurePosixPath(file.src_uri)
        key = _execution_key(path)
        if key is not None and file.inclusion.is_included():
            executions[path.parent].append((key, file))

    for entries in executions.values():
        entries.sort(key=lambda entry: (entry[0], entry[1].src_uri), reverse=True)
        for _, file in entries[RECENT_EXECUTION_LIMIT:]:
            # An Issue comment links to its result page, so that page stays on the site.
            if not _GITHUB_REQUEST.search(file.content_string):
                files.remove(file)
    return files


def on_page_markdown(
    markdown: str, *, page: Page, config: MkDocsConfig, files: Files
) -> str:
    path = PurePosixPath(page.file.src_uri)
    if path.parent not in _RESULT_FOLDERS or _execution_key(path) is not None:
        return markdown

    # The generated indexes and case histories link to one execution per row.
    rows = []
    for line in markdown.split("\n"):
        link = _REPORT_LINK.search(line) if line.startswith("|") else None
        if link:
            target = path.parent / link[1]
            if _execution_key(target) is not None:
                report = files.get_file_from_path(target.as_posix())
                if report is None or not report.inclusion.is_included():
                    continue
        rows.append(line)
    return "\n".join(rows)
