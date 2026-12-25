import shutil
import unittest
from pathlib import Path
from types import SimpleNamespace

from test_envs.tools.mkdocs_reporter.result_tabs import add_branch_column, render_tabs
from test_envs.tools.mkdocs_reporter.site_limits import RECENT_EXECUTION_LIMIT, on_files

LOCAL = "| Result | PASS |\n| Fixture mode | mock |\n| test_environment | local |\n| test_request | local_vscode |\n"
REMOTE = "| Result | FAIL |\n| Fixture mode | hil |\n| test_name | jhlee-hw-01 |\n| test_environment | self_hosted_runner |\n| test_request | github_issue |\n"


def _file(uri: str, content: str) -> SimpleNamespace:
    return SimpleNamespace(
        src_uri=uri, content_string=content, inclusion=SimpleNamespace(is_included=lambda: True)
    )


def _pages(month: str, content: str, count: int) -> list[SimpleNamespace]:
    return [
        _file(f"tests/pytest/CT-FTDI-001__2026{month}01_0000{index:02}_000001.md", content) for index in range(count)
    ]


class ResultTabTests(unittest.TestCase):
    def test_each_branch_has_a_tab_with_its_own_results(self) -> None:
        local, remote = _pages("08", LOCAL, 1), _pages("12", REMOTE, 1)
        group = _file("tests/groups/CT-FTDI__20261201_000000_000001.md", "| Passed | 15 of 15 |\n| Fixture mode | hil |\n| test_environment | self_hosted_runner |\n")
        branches = {"ct-result_0001": set(), "ct-result_0000": {remote[0].src_uri, group.src_uri}}
        text = render_tabs([*local, *remote, group], branches)
        newest, _, rest = text.partition('=== "ct-result_0000"')
        first, _, main = rest.partition('=== "main"')
        self.assertIn('=== "ct-result_0001"', newest)
        self.assertIn("Open this page on the website", newest)
        self.assertIn("| **FAIL** | hil | **Remote** | Self-hosted Runner `jhlee-hw-01` |", first)
        self.assertIn("[`CT-FTDI-*`](../tests/groups/CT-FTDI__20261201_000000_000001.md) | **15 of 15** | hil | **Remote** |", first)
        self.assertIn("| 2026-08-01 00:00 | [`CT-FTDI-001`]", main)
        self.assertIn("| **PASS** | mock | Local | - |", main)
        self.assertNotIn("Remote**", main)

    def test_tables_show_the_branch_of_each_result(self) -> None:
        docs = Path("test_programs/.tmp/ct_framework/branch_column")
        shutil.rmtree(docs, ignore_errors=True)
        (docs / "tests/pytest").mkdir(parents=True)
        local, remote = "CT-A-001__20260801_000000_000001", "CT-A-001__20261201_000000_000001"
        for stem in (local, remote):
            (docs / f"tests/pytest/{stem}.md").write_text("# Result", encoding="utf-8")
        markdown = (
            f"| Execution ID | Test |\n|---|---:|\n| [a]({remote}.md) | A |\n| [b](./{local}.md) | A |\n\n"
            "| Test ID |\n|---|\n| [A](CT-A-001.md) |\n\n| Item |\n|---|\n| Other |\n"
        )
        text = add_branch_column(markdown, "pytest", docs, {"ct-result_0000": {f"tests/pytest/{remote}.md"}})
        self.assertIn("| Execution ID | Test | DB Branch |\n|---|---:|---|\n", text)
        self.assertIn(f"| [a]({remote}.md) | A | ct-result_0000 |", text)
        self.assertIn(f"| [b](./{local}.md) | A | main |", text)
        self.assertIn("| [A](CT-A-001.md) | ct-result_0000, main |", text)
        self.assertIn("| Item |\n|---|\n| Other |\n", text)

    def test_github_results_do_not_push_the_local_results_off_the_site(self) -> None:
        files = [*_pages("08", LOCAL, RECENT_EXECUTION_LIMIT + 5), *_pages("12", REMOTE, RECENT_EXECUTION_LIMIT + 5)]
        kept = on_files(files, config=None)
        self.assertEqual(sum(file.content_string == LOCAL for file in kept), RECENT_EXECUTION_LIMIT)
        self.assertEqual(sum(file.content_string == REMOTE for file in kept), RECENT_EXECUTION_LIMIT + 5)


if __name__ == "__main__":
    unittest.main()
