import io
import shutil
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from test_envs.tool_github.github_reporter import load_markdown_report
from test_envs.tool_github.latency import _get, add_to_reports, from_api
from test_envs.tools.local_llm import Analysis
from test_envs.tools.mkdocs_reporter import MarkdownReporter
from test_envs.tools.result_normalizer import ResultRecord, ResultStore


def at(seconds: int) -> str:
    return (datetime(2026, 12, 25, 9, tzinfo=timezone.utc) + timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%SZ")


def step(name: str, start: int, end: int) -> dict[str, str]:
    return {"name": name, "started_at": at(start), "completed_at": at(end)}


def latency(wait: int, install: int, others: int = 0, label: str = "self-hosted"):
    run = {"id": 1, "event": "issues", "status": "in_progress", "run_started_at": at(0), "updated_at": at(0)}
    begin = 10 + wait
    test = begin + 5 + install
    job = {
        "name": "Execute requested test or environment check",
        "labels": [label],
        "created_at": at(10),
        "started_at": at(begin),
        "completed_at": at(test + 10),
        "steps": [step("Create project environment", begin + 5, test), step("Run requested test", test, test + 4)],
    }
    active = [{**run, "id": index + 2, "run_started_at": at(-60), "updated_at": at(30)} for index in range(others)]
    old = {**run, "id": 99, "status": "completed", "run_started_at": at(-600), "updated_at": at(-300)}
    return from_api(run, [job], [run, old, *active])


class LatencyTests(unittest.TestCase):
    def test_reason_names_the_longest_stage(self) -> None:
        self.assertIn("2 other request(s)", latency(2400, 5, others=2).reason())
        self.assertIn("offline", latency(2400, 5).reason())
        self.assertIn("no free runner", latency(2400, 5, label="ubuntu-latest").reason())
        self.assertIn("installed the Python environment (1 min 30 s)", latency(5, 90).reason())
        self.assertEqual(latency(5, 3).reason(), "No delay.")

    def test_temporary_api_error_is_repeated(self) -> None:
        answers = [HTTPError("url", 404, "Not Found", None, None), io.BytesIO(b'{"id": 1}')]
        environment = {"GITHUB_REPOSITORY": "owner/repo", "GH_TOKEN": "token"}
        with (
            patch.dict("os.environ", environment),
            patch("test_envs.tool_github.latency.urlopen", side_effect=answers),
            patch("test_envs.tool_github.latency.time.sleep"),
        ):
            self.assertEqual(_get("runs/1"), {"id": 1})

    def test_section_shows_each_stage(self) -> None:
        section = latency(2400, 90, others=1).render()
        self.assertIn("| **Request received** | **2026-12-25 18:00:00 (UTC+09:00)** |", section)
        self.assertIn("| Waiting for the runner | 18:00:10 | 40 min 0 s |", section)
        self.assertIn("| Test run | 18:41:45 | 4 s |", section)

    def test_section_is_above_the_test_summary_once(self) -> None:
        root = Path("test_programs/.tmp/ct_framework/latency")
        shutil.rmtree(root, ignore_errors=True)
        result = ResultRecord("CT-FTDI-001", "PASS", "timing", 0.1, execution_id="20261225_180000_000001")
        ResultStore(root).save(result)
        MarkdownReporter(root, root / "unused").generate(result, Analysis("Summary", "timing", 0.9, "test"))
        section = latency(5, 3).render()
        add_to_reports(root, section)
        add_to_reports(root, section)
        report = load_markdown_report(result, root / "markdown")
        self.assertEqual(report.count("## Request Latency"), 1)
        self.assertLess(report.index("## Request Latency"), report.index("## Test Summary"))


if __name__ == "__main__":
    unittest.main()
