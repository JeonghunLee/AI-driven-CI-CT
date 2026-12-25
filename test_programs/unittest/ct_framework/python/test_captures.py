import shutil
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

from test_envs.tool_github.github_reporter import (
    load_markdown_report,
    load_reported,
    render_group_comment,
    with_absolute_links,
)
from test_envs.tool_github.result_site import copy_report
from test_envs.tools.capture_svg import line_chart, logic_chart
from test_envs.tools.local_llm import Analysis
from test_envs.tools.mkdocs_reporter import MarkdownReporter
from test_envs.tools.result_normalizer import ResultRecord, ResultStore, environment_name
from test_programs.pytest.conftest import CTResultRecorder

EXECUTION_ID = "20261225_180000_000001"
CAPTURE = f"{EXECUTION_ID}_sine_wave.svg"


class CaptureTests(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path("test_programs/.tmp/ct_framework") / self._testMethodName
        shutil.rmtree(self.root, ignore_errors=True)

    def _report(self) -> tuple[ResultRecord, Path]:
        recorder = CTResultRecorder()
        with recorder.sub_test("Sine wave", "<svg/>"):
            pass
        with self.assertRaises(AssertionError), recorder.sub_test("Phase"):
            raise AssertionError
        result = ResultRecord("CT-DIGILENT-005", "FAIL", "timing", 0.5, test_mode="hil", execution_id=EXECUTION_ID)
        result.test_envs = {"host_os": "windows", "test_os": "ubuntu"}
        store = ResultStore(self.root / "reports")
        result.sub_results = recorder.save_captures(store.report_dir(result), result.execution_id)
        result = store.load(store.save(result))
        MarkdownReporter(self.root / "reports", self.root / "unused").generate(
            result, Analysis("Summary", "timing", 0.9, "test")
        )
        return result, self.root / "reports"

    def test_charts_are_valid_svg(self) -> None:
        times = list(range(5_000))
        charts = (
            line_chart("A & B", "Time (ms)", "Voltage (V)", [("A", times, [0.0] * 5_000), ("B", times, times)]),
            line_chart("Response", "Frequency (Hz)", "Level (V)", [("A", [100, 1_000], [1.0, 1.0])], log_x=True),
            logic_chart("Bus", [("DIO 0", [0, 1, 1, 0]), ("DIO 1", [1, 1, 1, 1])], 1e6),
        )
        for chart in charts:
            self.assertTrue(ET.fromstring(chart).tag.endswith("svg"))

    def test_sub_results_are_saved_and_reported(self) -> None:
        result, reports = self._report()
        self.assertEqual([item["status"] for item in result.sub_results], ["PASS", "FAIL"])
        report = load_markdown_report(result, reports / "markdown")
        self.assertIn("### Sub Test Result", report)
        self.assertIn("| Host OS | Windows |", report)
        self.assertIn("| Test OS | Ubuntu (WSL) |", report)
        self.assertIn("| test_os | ubuntu (WSL) |", report)
        self.assertIn("| Phase | FAIL |", report)
        self.assertIn(f"![Sine wave](./{CAPTURE})", report)

    def test_environment_uses_the_issue_form_names(self) -> None:
        for value, name in (
            ("self_hosted_runner", "Self-hosted Runner"),
            ("github_hosted_runner", "GitHub-hosted Runner"),
            ("local", "local"),
        ):
            with patch.dict("os.environ", {"TEST_ENVIRONMENT": value}):
                self.assertEqual(environment_name(), name)

    def test_issue_comment_has_no_relative_links(self) -> None:
        result, reports = self._report()
        report = load_markdown_report(result, reports / "markdown")
        site = "https://owner.github.io/Repo/tests/pytest"
        published = with_absolute_links(report, result, "Owner/Repo", "abc123")
        self.assertIn(f"{site}/index.html", published)
        self.assertIn(f"{site}/CT-DIGILENT-005__{EXECUTION_ID}.html", published)
        self.assertIn(f"https://raw.githubusercontent.com/Owner/Repo/abc123/docs/tests/pytest/{CAPTURE}", published)
        unpublished = with_absolute_links(report, result, "Owner/Repo")
        self.assertIn(f"`{CAPTURE}` is in the workflow artifact.", unpublished)
        for comment in (published, unpublished):
            self.assertNotIn("](./", comment)

    def test_group_comment_lists_every_test(self) -> None:
        self._report()
        store = ResultStore(self.root / "reports")
        second = ResultRecord("CT-DIGILENT-004", "PASS", "timing", 0.1, execution_id="20261225_180001_000001")
        store.save(second)
        MarkdownReporter(self.root / "reports", self.root / "unused").generate(
            second, Analysis("Summary", "timing", 0.9, "test")
        )
        results = load_reported(self.root / "reports")
        self.assertEqual([item.test_id for item in results], ["CT-DIGILENT-004", "CT-DIGILENT-005"])
        comment = render_group_comment(results, "Owner/Repo", "abc123")
        self.assertIn("1 of 2 passed", comment)
        self.assertIn(f"CT-DIGILENT-005__{EXECUTION_ID}.html", comment)
        self.assertIn("<details open><summary>CT-DIGILENT-005: FAIL</summary>", comment)
        self.assertIn(f"/abc123/docs/tests/pytest/{CAPTURE}", comment)

    def test_indexes_work_without_the_result_json(self) -> None:
        result, reports = self._report()
        docs = self.root / "docs"
        page = copy_report(result, reports, docs)
        self.assertTrue((page.parent / CAPTURE).is_file())
        MarkdownReporter(self.root / "empty", docs).refresh()
        history = (page.parent / "CT-DIGILENT-005.md").read_text(encoding="utf-8")
        self.assertIn(f"[{EXECUTION_ID}]({page.name})", history)
        self.assertIn("| FAIL | 0.500 |", history)
        index = (page.parent / "index.md").read_text(encoding="utf-8")
        self.assertIn("| timing | [`CT-DIGILENT-005`](CT-DIGILENT-005.md) | hil |", index)


if __name__ == "__main__":
    unittest.main()
