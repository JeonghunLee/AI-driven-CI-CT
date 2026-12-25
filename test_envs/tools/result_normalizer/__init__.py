from __future__ import annotations

import json
import os
import platform
import subprocess
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping

from test_envs.tools.configuration import configured_now

VALID_STATUSES = {"PASS", "FAIL", "ERROR", "SKIP"}


def _test_os() -> str:
    if configured := os.getenv("TEST_OS"):
        return configured
    runner_os = os.getenv("RUNNER_OS", "").lower()
    if runner_os == "windows" or sys.platform == "win32":
        return "windows"
    if runner_os == "linux" or sys.platform.startswith("linux"):
        try:
            if platform.freedesktop_os_release().get("ID", "").lower() == "ubuntu":
                return "ubuntu"
        except OSError:
            pass
        return "linux"
    if runner_os == "macos" or sys.platform == "darwin":
        return "macos"
    return sys.platform


def _host_os() -> str:
    if configured := os.getenv("TEST_HOST_OS"):
        return configured
    return "windows" if os.getenv("WSL_DISTRO_NAME") else _test_os()


def _test_environment() -> str:
    if configured := os.getenv("TEST_ENVIRONMENT"):
        return configured
    if os.getenv("GITHUB_ACTIONS", "false").lower() == "true":
        runner_environment = os.getenv("RUNNER_ENVIRONMENT", "github-hosted").lower()
        return "self_hosted_runner" if runner_environment == "self-hosted" else "github_hosted_runner"
    return "local"


def environment_name() -> str:
    """Return the environment as the Issue Forms name it."""
    environment = _test_environment()
    names = {"self_hosted_runner": "Self-hosted Runner", "github_hosted_runner": "GitHub-hosted Runner"}
    return names.get(environment, environment)


def is_wsl(test_envs: Mapping[str, Any]) -> bool:
    return test_envs.get("host_os") == "windows" and test_envs.get("test_os") in {"ubuntu", "linux"}


def reported_test_envs(test_envs: Mapping[str, Any]) -> dict[str, str]:
    """Return the environment rows of a report; WSL is named because its host is Windows."""
    keys = ("host_os", "test_os", "test_name", "test_environment", "test_request")
    rows = {key: str(test_envs.get(key, "unknown")) for key in keys}
    if is_wsl(test_envs):
        rows["test_os"] += " (WSL)"
    return rows


def _test_request() -> str:
    if configured := os.getenv("TEST_REQUEST"):
        return configured
    if os.getenv("GITHUB_ACTIONS", "false").lower() == "true":
        return "github_issue"
    return "local_vscode"


def _test_envs() -> dict[str, str]:
    environment = _test_environment()
    default_name = os.getenv("RUNNER_NAME") if environment != "local" else "local_01"
    return {
        "host_os": _host_os(),
        "test_os": _test_os(),
        "test_name": os.getenv("TEST_NAME", default_name or "local_01"),
        "test_environment": environment,
        "test_request": _test_request(),
        "description": "test_environment information",
    }


def _execution_id() -> str:
    return configured_now().strftime("%Y%m%d_%H%M%S_%f")


def _git_value(environment_names: tuple[str, ...], command: list[str], fallback: str) -> str:
    for name in environment_names:
        if value := os.getenv(name):
            return value
    try:
        result = subprocess.run(
            command,
            cwd=Path(__file__).resolve().parents[3],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return result.stdout.strip() or fallback
    except (OSError, subprocess.TimeoutExpired):
        return fallback


def _commit() -> str:
    return _git_value(("GITHUB_SHA", "CI_COMMIT_SHA"), ["git", "rev-parse", "HEAD"], "unknown")


def _branch() -> str:
    return _git_value(
        ("GITHUB_HEAD_REF", "GITHUB_REF_NAME", "CI_COMMIT_REF_NAME"),
        ["git", "branch", "--show-current"],
        "unknown",
    )


@dataclass
class ResultRecord:
    test_id: str
    status: str
    category: str
    duration: float
    description: str = "Automated test execution"
    environment: str = "local"
    test_envs: Mapping[str, str] = field(default_factory=_test_envs)
    configuration: Mapping[str, Any] = field(default_factory=dict)
    fixture_id: str = ""
    test_mode: str = "mock"
    interface: str = "None"
    interfaces: tuple[str, ...] = ()
    interface_mode: str = "none"
    equipment: str = "None"
    equipments: tuple[str, ...] = ()
    equipment_mode: str = "none"
    modes: Mapping[str, Any] = field(default_factory=dict)
    usb_ids: Mapping[str, str] = field(default_factory=dict)
    commit: str = field(default_factory=_commit)
    branch: str = field(default_factory=_branch)
    runner: str = "local"
    execution_id: str = field(default_factory=_execution_id)
    timestamp: str = field(default_factory=lambda: configured_now().isoformat())
    metrics: Mapping[str, Any] = field(default_factory=dict)
    statistics: Mapping[str, Any] = field(default_factory=dict)
    logs: Mapping[str, str] = field(default_factory=lambda: {"main": "test.log"})
    test_functions: tuple[Mapping[str, Any], ...] = ()
    sub_results: tuple[Mapping[str, Any], ...] = ()

    def __post_init__(self) -> None:
        self.status = self.status.upper()
        if self.status not in VALID_STATUSES:
            raise ValueError(f"unsupported status: {self.status}")
        if not self.test_id or any(char.isspace() for char in self.test_id):
            raise ValueError("test_id must be a non-empty identifier without spaces")
        if self.duration < 0:
            raise ValueError("duration cannot be negative")
        self.interfaces = tuple(self.interfaces) or (() if self.interface == "None" else (self.interface,))
        self.equipments = tuple(self.equipments) or (() if self.equipment == "None" else (self.equipment,))
        self.interface = ", ".join(self.interfaces) or "None"
        self.equipment = ", ".join(self.equipments) or "None"
        self.test_functions = tuple(dict(item) for item in self.test_functions)
        for name in ("test_mode", "interface_mode", "equipment_mode"):
            value = getattr(self, name)
            if value not in {"mock", "hil", "none"}:
                raise ValueError(f"{name} must be mock, hil, or none: {value}")

    def to_dict(self) -> dict[str, Any]:
        if self.category.lower() == "unit":
            functions = [dict(item) for item in self.test_functions]
            summary = {
                "total": len(functions),
                "passed": sum(item.get("status") == "PASS" for item in functions),
                "failed": sum(item.get("status") == "FAIL" for item in functions),
                "errors": sum(item.get("status") == "ERROR" for item in functions),
                "skipped": sum(item.get("status") == "SKIP" for item in functions),
            }
            return {
                "test_envs": dict(self.test_envs),
                "execution": {
                    "execution_id": self.execution_id,
                    "timestamp": self.timestamp,
                    "status": self.status,
                    "duration": self.duration,
                    "environment": self.environment,
                    "runner": self.runner,
                    "commit": self.commit,
                    "branch": self.branch,
                    "logs": dict(self.logs),
                },
                "summary": summary,
                "test_functions": functions,
            }
        return {
            "test_envs": dict(self.test_envs),
            "test_case": {
                "test_id": self.test_id,
                "status": self.status,
                "category": self.category,
                "duration": self.duration,
                "description": self.description,
                "environment": self.environment,
            },
            "test_configs": dict(self.configuration),
            "fixture_configs": {
                "fixture_id": self.fixture_id,
                "test_mode": self.test_mode,
                "interface_mode": self.interface_mode,
                "equipment_mode": self.equipment_mode,
                "interfaces": list(self.interfaces),
                "equipments": list(self.equipments),
                "modes": dict(self.modes),
                "usb_ids": dict(self.usb_ids),
            },
            "test_src": {
                "commit": self.commit,
                "branch": self.branch,
            },
            "test_result": {
                "execution_id": self.execution_id,
                "timestamp": self.timestamp,
                "metrics": dict(self.metrics),
                "statistics": dict(self.statistics),
                "sub_results": [dict(item) for item in self.sub_results],
                "logs": dict(self.logs),
            },
        }

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ResultRecord":
        if "execution" in value and "test_functions" in value:
            execution = dict(value["execution"])
            test_envs = dict(value.get("test_envs", {}))
            functions = tuple(value.get("test_functions", ()))
            value = {
                "test_id": "unittest",
                "status": execution.get("status", "ERROR"),
                "category": "unit",
                "duration": execution.get("duration", 0.0),
                "description": "unittest execution",
                "environment": execution.get("environment", "local"),
                "test_envs": test_envs or _test_envs(),
                "runner": execution.get("runner", "local"),
                "commit": execution.get("commit", "unknown"),
                "branch": execution.get("branch", "unknown"),
                "execution_id": execution.get("execution_id", ""),
                "timestamp": execution.get("timestamp", ""),
                "logs": execution.get("logs", {}),
                "test_functions": functions,
                "metrics": dict(value.get("summary", {})),
            }
        elif "test_case" in value:
            test_case = dict(value["test_case"])
            test_configs = dict(value.get("test_configs", {}))
            fixture_configs = dict(
                value.get("fixture_configs", value.get("fixure_configs", value.get("fixure configs", {})))
            )
            test_src = dict(value.get("test_src", {}))
            test_result = dict(value.get("test_result", {}))
            value = {
                **test_case,
                "test_envs": dict(value.get("test_envs", {})) or _test_envs(),
                "configuration": test_configs,
                **fixture_configs,
                **test_src,
                **test_result,
            }
        known = {item.name for item in cls.__dataclass_fields__.values()}
        payload = {key: val for key, val in value.items() if key in known}
        payload.setdefault("commit", "unknown")
        payload.setdefault("branch", "unknown")
        return cls(**payload)


class ResultStore:
    def __init__(self, root: str | Path = "test_reports") -> None:
        self.root = Path(root)

    def save(self, record: ResultRecord) -> Path:
        report_dir = self.report_dir(record)
        report_dir.mkdir(parents=True, exist_ok=True)
        log_suffix = "result" if record.category.lower() == "unit" else "test"
        record.logs = {"main": f"{record.execution_id}_{log_suffix}.log"}
        log_path = report_dir / record.logs["main"]
        if not log_path.exists():
            log_path.write_text("", encoding="utf-8")

        payload = record.to_dict()
        result_path = report_dir / f"{record.execution_id}_result.json"
        result_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        os.environ["CICT_RESULT_PATH"] = str(result_path)
        return result_path

    def latest(self) -> Path:
        candidates = self.result_paths()
        if not candidates:
            raise FileNotFoundError("No normalized result exists under test_reports")
        return max(candidates, key=lambda path: path.name)

    def result_paths(self, test_id: str | None = None) -> list[Path]:
        name = test_id or "*"
        pytest_paths = list(
            (self.root / "results" / "pytest" / "test_cases").glob(f"{name}/*_result.json")
        )
        unit_root = self.root / "results" / "unittest"
        unit_paths = list(unit_root.glob("*_result.json")) if test_id in {None, "unittest"} else []
        legacy_unit_paths = list(unit_root.glob(f"{name}/*_result.json"))
        paths = pytest_paths + unit_paths + legacy_unit_paths
        return list(dict.fromkeys(paths))

    def report_dir(self, record: ResultRecord) -> Path:
        if record.category.lower() == "unit":
            return self.root / "results" / "unittest"
        return self.root / "results" / "pytest" / "test_cases" / record.test_id

    def load(self, path: str | Path | None = None) -> ResultRecord:
        source = Path(path) if path else self.latest()
        record = ResultRecord.from_dict(json.loads(source.read_text(encoding="utf-8")))
        log_suffix = "result" if record.category.lower() == "unit" else "test"
        expected = f"{record.execution_id}_{log_suffix}.log"
        configured = Path(record.logs.get("main", expected)).name
        record.logs = {"main": configured if (source.parent / configured).exists() else expected}
        return record


def from_junit(path: str | Path, test_id: str = "UNIT-TEST") -> ResultRecord:
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    totals = {
        key: sum(int(suite.attrib.get(key, 0)) for suite in suites)
        for key in ("tests", "failures", "errors", "skipped")
    }
    duration = sum(float(suite.attrib.get("time", 0.0)) for suite in suites)
    status = "FAIL" if totals["failures"] or totals["errors"] else "PASS"
    functions: list[dict[str, Any]] = []
    for testcase in root.findall(".//testcase"):
        failure = testcase.find("failure")
        error = testcase.find("error")
        skipped = testcase.find("skipped")
        status = "ERROR" if error is not None else "FAIL" if failure is not None else "SKIP" if skipped is not None else "PASS"
        detail_element = error if error is not None else failure if failure is not None else skipped
        name = testcase.attrib.get("name", "unknown")
        class_name = testcase.attrib.get("classname", "")
        functions.append(
            {
                "path": testcase.attrib.get("file", class_name or "unknown"),
                "function": f"{class_name}.{name}" if class_name else name,
                "pass": status == "PASS",
                "status": status,
                "duration": float(testcase.attrib.get("time", 0.0)),
                "failure": (detail_element.text or "").strip() if detail_element is not None else "",
            }
        )
    return ResultRecord(
        test_id="unittest",
        status=status,
        category="unit",
        duration=duration,
        description="Unit test suite",
        environment=environment_name(),
        runner=os.getenv("RUNNER_NAME", "local"),
        metrics=totals,
        test_functions=tuple(functions),
    )


__all__ = ["ResultRecord", "ResultStore", "VALID_STATUSES", "from_junit"]
