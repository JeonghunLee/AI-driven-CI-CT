from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from test_envs.tool_github.group_page import group_page_name
from test_envs.tools.local_llm import Analysis
from test_envs.tools.result_normalizer import ResultRecord, ResultStore, reported_test_envs
from test_envs.tools.test_catalog import catalog_by_id


def _test_envs_table(values: dict[str, Any]) -> str:
    rows = "\n".join(f"| {key} | {value} |" for key, value in reported_test_envs(values).items())
    return f"""| Test envs | Value |
|---|---|
{rows}"""


def markdown_report_path(result: ResultRecord, root: str | Path = "test_reports/markdown") -> Path:
    root_path = Path(root)
    if result.category.lower() == "unit":
        return root_path / "unittest" / f"{result.execution_id}_result.md"
    return root_path / "pytest" / "test_cases" / result.test_id / f"{result.execution_id}_result.md"


def load_markdown_report(result: ResultRecord, root: str | Path = "test_reports/markdown") -> str:
    path = markdown_report_path(result, root)
    if not path.is_file():
        raise FileNotFoundError(f"Canonical Markdown report does not exist: {path}")
    return path.read_text(encoding="utf-8")


def capture_names(result: ResultRecord) -> list[str]:
    return [Path(str(item["capture"])).name for item in result.sub_results if item.get("capture")]


def page_name(result: ResultRecord) -> str:
    """Return the MkDocs source path of one result, relative to docs/tests."""
    if result.category.lower() == "unit":
        return f"unittest/{result.execution_id}.md"
    return f"pytest/{result.test_id}__{result.execution_id}.md"


def site_url(repository: str) -> str:
    owner, _, name = repository.partition("/")
    return f"https://{owner.lower()}.github.io/{name}"


def load_reported(reports_root: str | Path) -> list[ResultRecord]:
    """Return the results that have a Markdown report, ordered by TEST ID and execution."""
    store = ResultStore(reports_root)
    results = [store.load(path) for path in store.result_paths()]
    reported = [item for item in results if markdown_report_path(item, Path(reports_root) / "markdown").is_file()]
    return sorted(reported, key=lambda item: (item.test_id, item.execution_id))


def render_group_comment(
    results: list[ResultRecord], repository: str, results_commit: str = "", latency: str = ""
) -> str:
    """Summarize the results of one group request; the captures are folded for each test."""
    failed = [item for item in results if item.status != "PASS"]
    base = f"{site_url(repository)}/tests"
    rows, captures = [], []
    for item in results:
        name = item.test_id
        if results_commit:
            name = f"[{name}]({base}/{page_name(item).removesuffix('.md')}.html)"
        rows.append(f"| {name} | {item.description} | **{item.status}** | {item.duration:.2f} |")
        images = "\n\n".join(
            f"**{entry['name']}: {entry['status']}**\n\n"
            f"![{entry['name']}](https://raw.githubusercontent.com/{repository}/{results_commit}/docs/tests/pytest/"
            f"{Path(str(entry['capture'])).name})"
            for entry in item.sub_results
            if entry.get("capture")
        )
        if images and results_commit:
            state = " open" if item in failed else ""
            captures.append(f"<details{state}><summary>{item.test_id}: {item.status}</summary>\n\n{images}\n\n</details>")
    table = "\n".join(rows)
    page = ""
    if results_commit:
        url = f"{base}/{group_page_name(results).removesuffix('.md')}.html"
        page = f"**[Open this result on the documentation site]({url})**\n\n"
    return f"""# Test Result: {len(results) - len(failed)} of {len(results)} passed

{page}Go to the [Pytest TEST All Index]({base}/pytest/index.html)

{latency}
## Test Summary

| Test ID | Description | Result | Time (s) |
|---|---|---|---:|
{table}

### Test envs

{_test_envs_table(dict(results[0].test_envs))}

### Captures

{chr(10).join(captures) or "None"}
"""


def with_absolute_links(report: str, result: ResultRecord, repository: str, results_commit: str = "") -> str:
    """Replace the relative MkDocs links, which do not work in an Issue comment.

    `results_commit` is the commit on the results branch that holds the report and its captures.
    """
    page = page_name(result)
    folder = page.partition("/")[0]
    tests_url = f"{site_url(repository)}/tests"
    report = report.replace("](./index.md)", f"]({tests_url}/{folder}/index.html)")
    for name in capture_names(result):
        if results_commit:
            url = f"https://raw.githubusercontent.com/{repository}/{results_commit}/docs/tests/{folder}/{name}"
            report = report.replace(f"](./{name})", f"]({url})")
        else:
            report = re.sub(rf"!\[[^]]*\]\(\./{re.escape(name)}\)", f"`{name}` is in the workflow artifact.", report)
    if results_commit:
        link = f"[Open this result on the documentation site]({tests_url}/{page.removesuffix('.md')}.html)"
        title, separator, rest = report.partition("\n")
        report = f"{title}\n\n**{link}**\n{separator}{rest}"
    return report


def render_environment_comment(
    check: dict[str, Any],
    context: dict[str, str] | None = None,
) -> str:
    context = context or {}
    requested_environment = context.get(
        "requested_environment", os.getenv("REQUESTED_TEST_ENVIRONMENT", "unknown")
    )
    requested_os = context.get("requested_os", os.getenv("REQUESTED_TEST_OS", "unknown"))
    inferred_environment = (
        "self_hosted_runner"
        if requested_environment == "Self-hosted Runner"
        else "github_hosted_runner"
        if requested_environment == "GitHub-hosted Runner"
        else "unknown"
    )
    runner_environment = context.get(
        "test_environment", os.getenv("TEST_ENVIRONMENT", inferred_environment)
    )
    runner_name = context.get("test_name", os.getenv("RUNNER_NAME", "unknown"))
    runner_os = os.getenv("RUNNER_OS", str(check.get("os", {}).get("detected", "unknown")))
    runner_arch = os.getenv("RUNNER_ARCH", "unknown")
    test_envs = {
        "host_os": os.getenv("TEST_HOST_OS", requested_os.lower()),
        "test_os": os.getenv("TEST_OS", requested_os.lower()),
        "test_name": runner_name,
        "test_environment": runner_environment,
        "test_request": context.get("test_request", os.getenv("TEST_REQUEST", "github_issue")),
    }
    os_check = dict(check.get("os", {}))
    python_check = dict(check.get("python", {}))
    ollama_check = dict(check.get("ollama", {}))
    return f"""## Test Environment Check

**Result: CHECKED**

### Test envs

{_test_envs_table(test_envs)}

### Host
- Requested environment: `{requested_environment}`
- Requested OS: `{requested_os}`
- Type: `{runner_environment}`
- Runner: `{runner_name}`
- Runner OS: `{runner_os}`
- Architecture: `{runner_arch}`

### Operating System
- Detected: `{os_check.get('detected', 'unknown')}`
- Platform: `{os_check.get('name', 'unknown')}`

### Python
- Installed: `{python_check.get('installed', False)}`
- Version: `{python_check.get('version', 'unknown')}`
- Executable: `{python_check.get('executable', 'unknown')}`

### Ollama
- Installed: `{ollama_check.get('installed', False)}`
- API available: `{ollama_check.get('available', False)}`
- Version: `{ollama_check.get('version') or 'Not available'}`
- Endpoint: `{ollama_check.get('endpoint', 'unknown')}`
- Selected model: `{ollama_check.get('selected_model') or 'Not configured'}`
- Selected model installed: `{ollama_check.get('selected_model_installed', False)}`
"""


def render_comment(result: ResultRecord, analysis: Analysis) -> str:
    def rows(values: dict[str, Any]) -> str:
        return "\n".join(f"- {key}: {value}" for key, value in values.items()) or "- None"

    repository = os.getenv("GITHUB_REPOSITORY", "owner/repository")
    run_id = os.getenv("GITHUB_RUN_ID")
    artifact = f"https://github.com/{repository}/actions/runs/{run_id}" if run_id else "Available in the workflow run"
    report_type = "unittest" if result.category.lower() == "unit" else "pytest"
    is_unittest = report_type == "unittest"
    catalog_entry = {} if is_unittest else catalog_by_id().get(result.test_id, {})
    mkdocs_name = f"{result.execution_id}.md" if is_unittest else f"{result.test_id}.md"
    mkdocs_source = f"docs/tests/{report_type}/{mkdocs_name}"
    markdown_group = "unittest" if is_unittest else f"pytest/test_cases/{result.test_id}"
    warnings = "\n".join(
        f"- {item.get('severity', 'Important')}: {item.get('message', '')}" for item in analysis.warnings
    ) or "- None"
    return f"""## Test Result

**Result: {result.status}**

### Test envs

{_test_envs_table(dict(result.test_envs))}

### Test
- ID: {result.test_id}
- Category: {result.category}
- Fixture ID: {catalog_entry.get("fixture_id", "Not applicable")}
- Default Fixture Mode: {catalog_entry.get("default_fixture_mode", "Not applicable")}
- Test Path: {catalog_entry.get("test_path", "Not applicable")}
- Interface: {result.interface}
- Equipment: {result.equipment}
- Duration: {result.duration:.3f} seconds

### Measurement
{rows(dict(result.metrics))}

### Statistics
{rows(dict(result.statistics))}

### Warning Summary
{warnings}

### Analysis
{analysis.summary}

- Classification: {analysis.classification}
- Confidence: {analysis.confidence:.2f}
- Local LLM analyzer: {"Not used" if is_unittest else analysis.source}

### Evidence
- [Workflow run and artifacts]({artifact})
- MkDocs source: `{mkdocs_source}`
- Markdown result: `test_reports/markdown/{markdown_group}/{result.execution_id}_result.md`
- Commit: `{result.commit}`
- Branch: `{result.branch}`
- Runner: {result.runner}
- Execution ID: `{result.execution_id}`
"""


def post_comment(issue: int, body: str, repository: str | None = None, token: str | None = None) -> None:
    repo = repository or os.getenv("GITHUB_REPOSITORY")
    auth = token or os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")
    if not repo or not auth:
        raise RuntimeError("GITHUB_REPOSITORY and GH_TOKEN/GITHUB_TOKEN are required")
    request = Request(
        f"https://api.github.com/repos/{repo}/issues/{issue}/comments",
        data=json.dumps({"body": body}).encode(),
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {auth}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "ai-driven-ci-ct",
        },
        method="POST",
    )
    with urlopen(request, timeout=20) as response:
        if response.status not in {200, 201}:
            raise RuntimeError(f"GitHub returned HTTP {response.status}")


__all__ = [
    "capture_names",
    "load_reported",
    "render_group_comment",
    "page_name",
    "site_url",
    "with_absolute_links",
    "load_markdown_report",
    "markdown_report_path",
    "post_comment",
    "render_comment",
    "render_environment_comment",
]
