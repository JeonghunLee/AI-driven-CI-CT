"""Run the unit, Mock HAL, QEMU and hardware stages of continuous testing."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
from time import monotonic, sleep
from typing import Iterator
from uuid import uuid4
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Stage:
    name: str
    status: str
    detail: str = ""
    log: str = ""


def seconds(settings: dict, key: str, default: float) -> float:
    value = settings.get(key, default)
    if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
        raise ValueError(f"{key} must be a positive number of seconds")
    return value


def command(value: object, name: str, firmware: Path | None = None) -> list[str]:
    if not isinstance(value, list) or not value or not all(isinstance(arg, str) and arg for arg in value):
        raise ValueError(f"{name} must be a nonempty array of command arguments")
    if firmware is None:
        return value
    if not any("{firmware}" in arg for arg in value[1:]):
        raise ValueError(f"{name} must take the staged image through {{firmware}}")
    return [arg.replace("{firmware}", str(firmware)) for arg in value]


def load_profile(path: Path) -> dict:
    with path.open(encoding="utf-8-sig") as source:
        profile = json.load(source)
    if not isinstance(profile, dict):
        raise ValueError("The test profile must be a JSON object")
    return profile


@contextmanager
def process(argv: list[str], log: Path, env: dict[str, str] | None = None,
            stderr: Path | None = None) -> Iterator[subprocess.Popen]:
    # A POSIX process group also contains children created by build and flash tools.
    with ExitStack() as stack:
        output = stack.enter_context(log.open("wb"))
        errors = stack.enter_context(stderr.open("wb")) if stderr else subprocess.STDOUT
        child = stack.enter_context(subprocess.Popen(
            argv, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=output,
            stderr=errors, start_new_session=os.name != "nt",
        ))
        try:
            yield child
        finally:
            if child.poll() is None:
                if os.name == "nt":
                    try:
                        subprocess.run(
                            ["taskkill", "/PID", str(child.pid), "/T", "/F"],
                            stdout=errors if stderr else output, stderr=subprocess.STDOUT,
                            timeout=5, check=False,
                        )
                    except (OSError, subprocess.TimeoutExpired):
                        pass
                    if child.poll() is None:
                        child.kill()
                else:
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                child.wait()


def run_command(name: str, argv: list[str], timeout: float, directory: Path,
                env: dict[str, str] | None = None) -> Stage:
    log = directory / f"{name}.log"
    try:
        with process(argv, log, env) as child:
            code = child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        return Stage(name, "ERROR", f"Timed out after {timeout} s", log.name)
    except OSError as error:
        return Stage(name, "ERROR", str(error), log.name)
    return Stage(name, "PASS" if code == 0 else "FAIL", f"Exit code {code}", log.name)


def run_pytest(name: str, args: list[str], timeout: float, directory: Path,
               env: dict[str, str] | None = None) -> Stage:
    xml = directory / f"{name}.xml"
    stage = run_command(name, [sys.executable, "-m", "pytest", "-p", "no:cacheprovider",
                               f"--junitxml={xml}", *args], timeout, directory, env)
    if stage.status != "PASS":
        return stage
    try:
        cases = ET.parse(xml).findall(".//testcase")
    except (OSError, ET.ParseError):
        return Stage(name, "ERROR", "JUnit report missing or invalid", stage.log)
    passed = sum(not any(case.find(tag) is not None for tag in ("skipped", "failure", "error"))
                 for case in cases)
    if not passed or (name == "hil" and passed != len(cases)):
        return Stage(name, "FAIL", "Required tests did not pass", stage.log)
    return Stage(name, "PASS", f"{passed} of {len(cases)} tests passed", stage.log)


def qemu_boot(argv: list[str], marker: str, timeout: float, directory: Path) -> Stage:
    log = directory / "qemu.log"
    expected = marker.encode("utf-8")
    try:
        with process(argv, log, stderr=directory / "qemu-stderr.log") as child, log.open("rb") as console:
            deadline = monotonic() + timeout
            pending = b""
            while monotonic() < deadline:
                code = child.poll()
                lines = (pending + console.read(65536)).split(b"\n")
                pending = lines.pop()
                if code is not None and code != 0:
                    return Stage("qemu", "FAIL", f"QEMU exited with code {code}", log.name)
                if any(line.rstrip(b"\r") == expected for line in lines):
                    return Stage("qemu", "PASS", "Guest reported readiness", log.name)
                if code == 0 and console.tell() == log.stat().st_size:
                    return Stage("qemu", "FAIL", "QEMU exited before reporting readiness", log.name)
                if len(pending) > max(len(expected) + 1, 65536):
                    pending = b"\x00"
                sleep(0.02)
    except OSError as error:
        return Stage("qemu", "ERROR", str(error), log.name)
    return Stage("qemu", "ERROR", f"Readiness timed out after {timeout} s", log.name)


@contextmanager
def bench_lock(path: Path, timeout: float) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as handle:
        deadline = monotonic() + timeout
        while True:
            try:
                handle.seek(0)
                if os.name == "nt":
                    import msvcrt

                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl

                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except (BlockingIOError, PermissionError) as error:
                if monotonic() >= deadline:
                    raise TimeoutError(f"Bench lock unavailable after {timeout} s: {path}") from error
                sleep(0.1)
        yield  # Closing the persistent lock file releases the OS lock, even after a crash.


def digest(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def run_stages(profile: dict, directory: Path, stages: list[Stage], result: dict,
               use_hil: bool) -> None:
    timeout = seconds(profile, "pytest_timeout", 180)
    image = profile.get("firmware")
    build = profile.get("build")
    qemu = profile.get("qemu")
    hil = profile.get("hil")
    if build is not None or image is not None or qemu is not None or use_hil:
        if not isinstance(image, str) or not image or not isinstance(qemu, dict):
            raise ValueError("A firmware file and qemu settings are required for firmware verification")
        source = ROOT / image
        image_dir = directory / "firmware"
        image_dir.mkdir()
        firmware = image_dir / source.name
        qemu_argv = command(qemu.get("command"), "qemu.command", firmware)
        ready = qemu.get("ready_line")
        if not isinstance(ready, str) or not ready.strip() or "\n" in ready or "\r" in ready:
            raise ValueError("qemu.ready_line must be a nonempty console line")
        qemu_timeout = seconds(qemu, "timeout", 30)
        if build is not None:
            stages.append(run_command("build", command(build, "build", firmware),
                                      seconds(profile, "build_timeout", 300), directory))
            if stages[-1].status != "PASS":
                return
        else:
            shutil.copyfile(source, firmware)
        if not firmware.stat().st_size:
            raise ValueError("The staged firmware image is empty")
        result["firmware_sha256"] = digest(firmware)

    env = dict(os.environ, PYTHONUTF8="1")
    env.pop("PYTEST_ADDOPTS", None)
    stages.append(run_pytest("unit", ["test_programs/unittest"], timeout, directory, env))
    stages.append(run_pytest("mock", ["test_programs/pytest/test_cases", "--fixture-mode=mock"],
                             timeout, directory, env))
    if any(stage.status != "PASS" for stage in stages):
        return
    if qemu is not None:
        stages.append(qemu_boot(qemu_argv, ready, qemu_timeout, directory))
        if stages[-1].status != "PASS":
            return
        if digest(firmware) != result["firmware_sha256"]:
            raise ValueError("Staged firmware changed during Tier 1")
    if not use_hil:
        return

    from test_programs.pytest.test_equipments.bench import BenchProfile

    if not isinstance(hil, dict):
        raise ValueError("HIL profile is required with --hil")
    bench = BenchProfile.from_dict(hil.get("bench"))
    flash = command(hil.get("flash"), "hil.flash", firmware)
    flash_timeout = seconds(hil, "flash_timeout", 120)
    test_timeout = seconds(hil, "test_timeout", 90)
    recovery_timeout = seconds(hil, "recovery_timeout", 30)
    lock_path = Path(hil.get("lock_path", Path(tempfile.gettempdir()) / "ai-driven-ci-ct-hil.lock"))
    bench_path = directory / "bench.json"
    env.update(CICT_BENCH_PROFILE=str(bench_path), CICT_BENCH_OUTPUT=str(directory))
    with ExitStack() as stack:
        stack.enter_context(bench_lock(lock_path, seconds(hil, "lock_timeout", 120)))
        stack.callback(bench_path.unlink, missing_ok=True)
        bench_path.write_text(json.dumps(asdict(bench)), encoding="utf-8")
        if digest(firmware) != result["firmware_sha256"]:
            raise ValueError("Staged firmware changed before flashing")
        completed = False
        try:
            stages.append(run_command("flash", flash, flash_timeout, directory, env))
            if stages[-1].status == "PASS":
                if digest(firmware) != result["firmware_sha256"]:
                    stages.append(Stage("hil", "ERROR", "Flash command modified the verified image"))
                else:
                    stages.append(run_pytest("hil", ["test_programs/pytest/hil_bench.py"],
                                             test_timeout, directory, env))
            completed = stages[-1].status == "PASS"
        finally:
            if not completed and not (directory / "measurements.json").is_file():
                recovery = [sys.executable, "-m", "test_programs.pytest.test_equipments.bench", str(bench_path)]
                stages.append(run_command("recovery", recovery, recovery_timeout, directory, env))


def write_report(directory: Path, result: dict, stages: list[Stage], use_hil: bool) -> int:
    statuses = {stage.status for stage in stages}
    result["status"] = "ERROR" if "ERROR" in statuses else "FAIL" if "FAIL" in statuses else "PASS"
    result["stages"] = [asdict(stage) for stage in stages]
    result["hil"] = next((stage.status for stage in stages if stage.name == "hil"),
                         "BLOCKED" if use_hil else "NOT_REQUESTED")
    (directory / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    lines = ["# Continuous Testing", "", f"**{result['status']}**", "", f"HIL `{result['hil']}`", ""]
    if "firmware_sha256" in result:
        lines.extend([f"Firmware SHA-256 `{result['firmware_sha256']}`", ""])
    for stage in stages:
        log = f" ([log]({stage.log}))" if stage.log else ""
        lines.append(f"- `{stage.name}` **{stage.status}** {stage.detail}{log}")
    (directory / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return int(result["status"] != "PASS")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, help="Local firmware and bench JSON profile")
    parser.add_argument("--hil", action="store_true", help="Flash and run the hardware bench after Tier 1")
    parser.add_argument("--analyze", action="store_true", help="Request separate Ollama analysis on failure")
    args = parser.parse_args()
    if args.hil and (args.config is None or os.getenv("PYTEST_HIL_ALLOW", "").lower() != "true"):
        parser.error("--hil requires --config and PYTEST_HIL_ALLOW=true")
    reports = ROOT / "test_reports" / "tiered"
    reports.mkdir(parents=True, exist_ok=True)
    directory = reports / f"ct-{uuid4().hex}"
    directory.mkdir(mode=0o777 if os.name == "nt" else 0o700)
    stages: list[Stage] = []
    result: dict = {}
    try:
        profile = load_profile(args.config) if args.config else {}
        run_stages(profile, directory, stages, result, args.hil)
    except (OSError, ValueError, TypeError) as error:
        stages.append(Stage("pipeline", "ERROR", str(error)))
    except KeyboardInterrupt:
        stages.append(Stage("pipeline", "ERROR", "Interrupted"))
        write_report(directory, result, stages, args.hil)
        return 130
    code = write_report(directory, result, stages, args.hil)
    print(directory / "report.md", flush=True)
    if code and args.analyze:
        analysis = run_command("analysis", [sys.executable, "-m",
                               "test_envs.test_pipeline.tiered_analysis", str(directory)], 60, directory)
        print(f"Ollama analysis {analysis.status} ({directory / analysis.log})")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
