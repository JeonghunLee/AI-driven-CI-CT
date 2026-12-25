"""MkDocs pages for the results of group requests such as CT-FTDI-*."""

from __future__ import annotations

import re
from pathlib import Path

from test_envs.tools.mkdocs_reporter.site_limits import BRANCH_WARNING
from test_envs.tools.result_normalizer import ResultRecord, reported_test_envs

FOLDER = "groups"
_ROW = re.compile(r"^\| ([^|]+) \| (.*) \|$", re.MULTILINE)
_TEST_LINK = re.compile(r"\[([^\]]+)\]\(\.\./pytest/([^)]+)\.(?:html|md)\)")


def group_name(results: list[ResultRecord]) -> str:
    """Return the target that the tests share, such as CT-FTDI."""
    targets = dict.fromkeys(result.test_id.rpartition("-")[0] for result in results)
    return "_".join(targets)


def group_page_name(results: list[ResultRecord]) -> str:
    return f"{FOLDER}/{group_name(results)}__{results[0].execution_id}.md"


def _total_latency(latency: str) -> str:
    match = re.search(r"\*\*Total latency\*\* \|[^|]*\| \*\*([^*]+)\*\*", latency)
    return match[1] if match else "-"


def _captures(result: ResultRecord) -> str:
    images = [
        f"    **{entry['name']}: {entry['status']}**\n\n"
        f"    ![{entry['name']}](../pytest/{Path(str(entry['capture'])).name})"
        for entry in result.sub_results
        if entry.get("capture")
    ]
    if not images:
        return ""
    passed = result.status == "PASS"
    kind = "??? success" if passed else "???+ failure"
    return f'{kind} "{result.test_id}: {result.status}"\n\n' + "\n\n".join(images)


def render_group_page(results: list[ResultRecord], repository: str, issue: str = "", latency: str = "") -> str:
    passed = sum(result.status == "PASS" for result in results)
    link = f"[#{issue}](https://github.com/{repository}/issues/{issue})" if issue else "-"
    rows = "\n".join(
        f"| [{item.test_id}](../pytest/{item.test_id}__{item.execution_id}.md) | {item.description} | "
        f"**{item.status}** | {item.duration:.2f} |"
        for item in results
    )
    envs = "\n".join(f"| {name} | {value} |" for name, value in reported_test_envs(results[0].test_envs).items())
    captures = "\n\n".join(filter(None, map(_captures, results))) or "None"
    return f"""# {group_name(results)}-*: {passed} of {len(results)} passed

<br/>

Go back to the [Group Results](./index.md)

| Item | Value |
|---|---|
| Request | `{group_name(results)}-*` |
| Issue | {link} |
| Passed | {passed} of {len(results)} |
| Fixture mode | {results[0].test_mode} |
| Date | {results[0].timestamp[:19].replace("T", " ")} |
| Total latency | {_total_latency(latency)} |

<br/>

{latency}
## Test Summary

<br/>

| Test ID | Description | Result | Time (s) |
|---|---|---|---:|
{rows}

## Test envs

<br/>

| Test envs | Value |
|---|---|
{envs}

## Captures

<br/>

{captures}
"""


def _check_test_links(page: Path) -> None:
    """Link the test pages that exist, and show only the TEST ID of the others."""
    def link(match: re.Match[str]) -> str:
        exists = (page.parent.parent / "pytest" / f"{match[2]}.md").is_file()
        return f"[{match[1]}](../pytest/{match[2]}.md)" if exists else match[1]

    page.write_text(_TEST_LINK.sub(link, page.read_text(encoding="utf-8")), encoding="utf-8")


def write_group_index(docs_root: Path) -> Path:
    """List every group page, the newest first, and check the links of the pages."""
    folder = docs_root / "tests" / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    pages = [path for path in folder.glob("*.md") if path.name != "index.md"]
    rows = []
    for path in sorted(pages, key=lambda item: item.stem.partition("__")[2], reverse=True):
        _check_test_links(path)
        value = dict(reversed(_ROW.findall(path.read_text(encoding="utf-8").partition("## ")[0])))
        rows.append(
            f"| {value['Date']} | [{value['Request']}](./{path.name}) | **{value['Passed']}** | "
            f"{value['Fixture mode']} | {value['Total latency']} | {value['Issue']} |"
        )
    table = "\n".join(rows) or "| - | - | - | - | - | - |"
    index = folder / "index.md"
    index.write_text(
        f"""# Group Results

<br/>

!!! abstract "Group Results"
    One GitHub Issue with a TEST ID such as `CT-FTDI-*` checks a whole equipment.
    Each page shows the request latency, all results, and the captures of one request.
    [Request a test](../../test-operation/github-actions.md) · [Pytest Results](../pytest/index.md)

{BRANCH_WARNING}
| Date | Request | Passed | Fixture mode | Total latency | Issue |
|---|---|---|---|---|---|
{table}
""",
        encoding="utf-8",
    )
    return index
