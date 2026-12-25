"""Show how long a GitHub request waited, and why, above the Test Summary."""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from test_envs.tool_github.github_reporter import load_reported, markdown_report_path
from test_envs.tools.configuration import configured_now

LATENCY_FILE = "request_latency.md"
_TEST_JOB = "Execute requested test"
_TEST_STEP = "Run requested test"
_INSTALL_STEP = "Create project environment"
_SUMMARY = "\n## Test Summary\n"


def _time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _local(value: datetime) -> datetime:
    return value.astimezone(configured_now().tzinfo)


def _clock(value: datetime) -> str:
    return _local(value).strftime("%H:%M:%S")


def _date_time(value: datetime) -> str:
    offset = _local(value).strftime("%z")
    return f"{_local(value):%Y-%m-%d %H:%M:%S} (UTC{offset[:3]}:{offset[3:]})"


def _duration(value: timedelta) -> str:
    seconds = max(0, round(value.total_seconds()))
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours} h {minutes} min"
    return f"{minutes} min {seconds} s" if minutes else f"{seconds} s"


@dataclass(frozen=True)
class Latency:
    requested: datetime
    queued: datetime
    started: datetime
    test_started: datetime
    test_ended: datetime
    ended: datetime
    install: timedelta
    self_hosted: bool
    other_requests: int

    @property
    def stages(self) -> dict[str, timedelta]:
        return {
            "Request check": self.queued - self.requested,
            "Waiting for the runner": self.started - self.queued,
            "Setup": self.test_started - self.started,
            "Test run": self.test_ended - self.test_started,
            "Analysis and report": self.ended - self.test_ended,
        }

    def reason(self) -> str:
        if self.ended - self.requested < timedelta(minutes=1):
            return "No delay."
        stage = max(self.stages, key=lambda name: self.stages[name])
        if stage == "Waiting for the runner":
            if not self.self_hosted:
                return "GitHub had no free runner."
            if self.other_requests:
                return (
                    f"The self-hosted runner runs one request at a time, and {self.other_requests} "
                    "other request(s) were active or waiting."
                )
            return "The self-hosted runner was offline or still starting."
        if stage == "Setup":
            if self.install > timedelta(seconds=20):
                return f"The runner installed the Python environment ({_duration(self.install)})."
            return "The runner prepared the source and Python."
        if stage == "Analysis and report":
            return "The Local LLM analysis took the most time."
        if stage == "Test run":
            return "The test itself took the most time."
        return "GitHub took the most time to check the request."

    def render(self) -> str:
        starts = (self.requested, self.queued, self.started, self.test_started, self.test_ended)
        rows = [
            (name, _clock(start), _duration(value))
            for start, (name, value) in zip(starts, self.stages.items(), strict=True)
        ]
        rows.append(("**Total latency**", "", f"**{_duration(self.ended - self.requested)}**"))
        table = "\n".join(f"| {name} | {start} | {value} |" for name, start, value in rows)
        return (
            "## Request Latency\n\n<br/>\n\n"
            "| Item | Value |\n|---|---|\n"
            f"| **Request received** | **{_date_time(self.requested)}** |\n"
            f"| Completed | {_date_time(self.ended)} |\n"
            f"| Reason | {self.reason()} |\n\n"
            f"| Stage | Start | Duration |\n|---|---|---|\n{table}\n\n<br/>\n"
        )


def from_api(run: dict[str, Any], jobs: list[dict[str, Any]], runs: list[dict[str, Any]]) -> Latency:
    job = next(item for item in jobs if item["name"].startswith(_TEST_JOB))
    steps = {step["name"]: step for step in job["steps"] if step.get("started_at") and step.get("completed_at")}
    test = steps[_TEST_STEP]
    install = steps.get(_INSTALL_STEP, test)
    requested, started = _time(run["run_started_at"]), _time(job["started_at"])
    others = [
        item
        for item in runs
        if item["id"] != run["id"]
        and item["event"] != "push"
        and _time(item["run_started_at"]) < started
        and (item["status"] != "completed" or _time(item["updated_at"]) > requested)
    ]
    return Latency(
        requested=requested,
        queued=_time(job["created_at"]),
        started=started,
        test_started=_time(test["started_at"]),
        test_ended=_time(test["completed_at"]),
        ended=_time(job["completed_at"]),
        install=_time(install["completed_at"]) - _time(install["started_at"]) if install is not test else timedelta(),
        self_hosted="self-hosted" in job["labels"],
        other_requests=len(others),
    )


def add_to_reports(reports_root: Path, section: str) -> None:
    """Insert the section above the Test Summary of every report, and keep it for the group comment."""
    (reports_root / LATENCY_FILE).write_text(section, encoding="utf-8")
    for result in load_reported(reports_root):
        path = markdown_report_path(result, reports_root / "markdown")
        report = path.read_text(encoding="utf-8")
        if section not in report:
            path.write_text(report.replace(_SUMMARY, f"\n{section}{_SUMMARY}", 1), encoding="utf-8")


def _get(path: str) -> dict[str, Any]:
    request = Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/actions/{path}",
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"},
    )
    for wait in (2, 5, 10, 0):
        try:
            with urlopen(request, timeout=20) as response:
                return json.load(response)
        except OSError:
            # GitHub sometimes answers 404 for a run that is still active.
            if not wait:
                raise
            time.sleep(wait)
    raise AssertionError("unreachable")


def main() -> None:
    parser = argparse.ArgumentParser(description="Add the request latency to the reports of one workflow run")
    parser.add_argument("--reports-root", type=Path, required=True)
    parser.add_argument("--run-id", default=os.getenv("GITHUB_RUN_ID"))
    args = parser.parse_args()
    run = _get(f"runs/{args.run_id}")
    jobs = _get(f"runs/{args.run_id}/jobs?per_page=100")["jobs"]
    runs = _get(f"workflows/{run['workflow_id']}/runs?per_page=100")["workflow_runs"]
    section = from_api(run, jobs, runs).render()
    add_to_reports(args.reports_root, section)
    print(section)


if __name__ == "__main__":
    main()
