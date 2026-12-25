import contextlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_envs.tool_github import result_site
from test_envs.tools.result_normalizer import ResultRecord


def _git(*arguments: str, cwd: Path) -> str:
    return subprocess.run(["git", *arguments], cwd=cwd, check=True, text=True, capture_output=True).stdout


def _copy(result: ResultRecord, _reports: Path, docs: Path) -> None:
    page = docs / "tests/pytest" / f"{result.execution_id}.md"
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text("# Result", encoding="utf-8")


class ResultBranchTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        _git("init", "--quiet", "--bare", "origin.git", cwd=root)
        _git("clone", "--quiet", "origin.git", "work", cwd=root)
        self.work = root / "work"
        _git("config", "user.name", "test", cwd=self.work)
        _git("config", "user.email", "test@example.com", cwd=self.work)
        self.enterContext(contextlib.chdir(self.work))

    def _publish(self, execution_id: str) -> None:
        record = ResultRecord("CT-FTDI-001", "PASS", "functional", 0.1, execution_id=execution_id)
        with patch.object(result_site, "load_reported", return_value=[record]), patch.object(
            result_site, "copy_report", side_effect=_copy
        ):
            result_site.publish(Path("reports"))

    def _files(self, branch: str) -> list[str]:
        return _git("ls-tree", "-r", "--name-only", f"origin/{branch}", cwd=self.work).split()

    def test_new_results_go_to_the_newest_branch(self) -> None:
        self._publish("20261225_000000_000001")
        self.assertEqual(result_site.add_branch(), "ct-result_0001")
        self._publish("20261226_000000_000002")
        self.assertEqual(list(result_site._fetch_results()), ["ct-result_0000", "ct-result_0001"])
        self.assertEqual(self._files("ct-result_0000"), ["docs/tests/pytest/20261225_000000_000001.md"])
        self.assertEqual(self._files("ct-result_0001"), ["docs/tests/pytest/20261226_000000_000002.md"])

    def test_site_gets_the_results_of_all_branches(self) -> None:
        self._publish("20261225_000000_000001")
        result_site.add_branch()
        self._publish("20261226_000000_000002")
        result_site.add_branch()  # Still empty.
        with patch.object(result_site, "MarkdownReporter"), patch.object(result_site, "write_group_index"):
            self.assertEqual(len(result_site.add_results()), 3)
        self.assertEqual(len(list(Path("docs/tests/pytest").glob("*.md"))), 2)


if __name__ == "__main__":
    unittest.main()
