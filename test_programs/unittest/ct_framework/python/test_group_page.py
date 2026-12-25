import shutil
import unittest
from pathlib import Path

from test_envs.tool_github.group_page import group_page_name, render_group_page, write_group_index
from test_envs.tools.result_normalizer import ResultRecord

LATENCY = "## Request Latency\n\n| **Total latency** |  | **1 min 42 s** |\n"


def results(*statuses: str) -> list[ResultRecord]:
    return [
        ResultRecord(
            f"CT-FTDI-{number:03}", status, "timing", 0.1, test_mode="hil",
            execution_id=f"20261225_19331{number}_000001", timestamp="2026-12-25T19:33:17+09:00",
            sub_results=({"name": "Clock", "status": status, "capture": f"{number}_clock.svg"},),
        )
        for number, status in enumerate(statuses, start=1)
    ]


class GroupPageTests(unittest.TestCase):
    def test_page_shows_all_results_and_captures(self) -> None:
        page = render_group_page(results("PASS", "FAIL"), "owner/repo", "51", LATENCY)
        self.assertIn("# CT-FTDI-*: 1 of 2 passed", page)
        self.assertIn("[#51](https://github.com/owner/repo/issues/51)", page)
        self.assertIn("| Total latency | 1 min 42 s |", page)
        self.assertIn("(../pytest/CT-FTDI-002__20261225_193312_000001.md)", page)
        self.assertIn('??? success "CT-FTDI-001: PASS"', page)
        self.assertIn('???+ failure "CT-FTDI-002: FAIL"', page)
        self.assertLess(page.index("## Request Latency"), page.index("## Test Summary"))

    def test_index_lists_the_newest_page_first(self) -> None:
        docs = Path("test_programs/.tmp/ct_framework/group_page")
        shutil.rmtree(docs, ignore_errors=True)
        old, new = results("PASS", "PASS"), results("PASS", "FAIL")
        new[0].execution_id = "20261226_100000_000001"
        for group in (old, new):
            path = docs / "tests" / group_page_name(group)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render_group_page(group, "owner/repo", "51", LATENCY), encoding="utf-8")
        index = write_group_index(docs).read_text(encoding="utf-8")
        self.assertLess(index.index("**1 of 2**"), index.index("**2 of 2**"))
        self.assertIn("[`CT-FTDI-*`](./CT-FTDI__20261226_100000_000001.md)", index)

    def test_links_only_test_pages_that_exist(self) -> None:
        docs = Path("test_programs/.tmp/ct_framework/group_links")
        shutil.rmtree(docs, ignore_errors=True)
        group = results("PASS", "PASS")
        path = docs / "tests" / group_page_name(group)
        path.parent.mkdir(parents=True)
        path.write_text(render_group_page(group, "owner/repo", "51").replace(".md) |", ".html) |"), encoding="utf-8")
        (docs / "tests/pytest").mkdir()
        (docs / "tests/pytest/CT-FTDI-001__20261225_193311_000001.md").write_text("# Test", encoding="utf-8")
        write_group_index(docs)
        page = path.read_text(encoding="utf-8")
        self.assertIn("| [CT-FTDI-001](../pytest/CT-FTDI-001__20261225_193311_000001.md) |", page)
        self.assertIn("| CT-FTDI-002 |", page)


if __name__ == "__main__":
    unittest.main()
