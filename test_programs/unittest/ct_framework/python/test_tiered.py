import json
from pathlib import Path
import shutil
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest

from test_envs.test_pipeline import tiered
from test_programs.pytest.test_equipments.bench import BenchProfile, HardwareBench, capture_metrics, limit_failures


@pytest.fixture
def run_directory():
    directory = Path("test_programs/.tmp/ct_framework") / uuid4().hex
    directory.mkdir(parents=True)
    try:
        yield directory.resolve()
    finally:
        shutil.rmtree(directory)


def _profile(directory):
    firmware = directory / "firmware.bin"
    firmware.write_bytes(b"test firmware")
    return {
        "firmware": str(firmware),
        "qemu": {"command": ["qemu", "{firmware}"], "ready_line": "CT_READY"},
        "hil": {
            "lock_path": str(directory / "bench.lock"),
            "flash": ["flash-tool", "{firmware}"],
            "bench": {
                "dwf": {"device_index": 0, "reset_pin": 3, "reset_active_high": False, "input_mask": 1},
                "limits": {"dwf.input_bits": [1, 1]},
            },
        },
    }


def test_qemu_failure_blocks_flash_and_bench_lock(run_directory):
    profile = _profile(run_directory)
    stages = []
    with patch.object(tiered, "run_pytest", side_effect=lambda name, *_: tiered.Stage(name, "PASS")), \
         patch.object(tiered, "qemu_boot", return_value=tiered.Stage("qemu", "FAIL")), \
         patch.object(tiered, "run_command") as child:
        result = {}
        tiered.run_stages(profile, run_directory, stages, result, use_hil=True)
        child.assert_not_called()
    assert [stage.name for stage in stages] == ["unit", "mock", "qemu"]
    assert not Path(profile["hil"]["lock_path"]).exists()
    assert tiered.write_report(run_directory, result, stages, use_hil=True) == 1
    assert json.loads((run_directory / "result.json").read_text())["hil"] == "BLOCKED"


def test_hil_timeout_recovers_under_lock_with_same_firmware(run_directory):
    profile = _profile(run_directory)
    stages = []
    qemu = tiered.Stage("qemu", "PASS")

    def run_pytest(name, *_):
        return tiered.Stage(name, "ERROR" if name == "hil" else "PASS")

    def run_command(name, argv, *_):
        with pytest.raises(TimeoutError), tiered.bench_lock(Path(profile["hil"]["lock_path"]), 0.01):
            pytest.fail("Recovery or flash ran without exclusive bench ownership")
        if name == "flash":
            assert argv[1] == qemu_boot.call_args.args[0][1]
        return tiered.Stage(name, "PASS")

    with patch.object(tiered, "run_pytest", side_effect=run_pytest), \
         patch.object(tiered, "qemu_boot", return_value=qemu) as qemu_boot, \
         patch.object(tiered, "run_command", side_effect=run_command):
        result = {}
        tiered.run_stages(profile, run_directory, stages, result, use_hil=True)
    assert [stage.name for stage in stages] == ["unit", "mock", "qemu", "flash", "hil", "recovery"]
    assert tiered.write_report(run_directory, result, stages, use_hil=True) == 1


@pytest.mark.parametrize("stream, output, expected", [
    ("stdout", "CT_READY", "PASS"),
    ("stdout", "CT_READY_AND_EXTRA", "FAIL"),
    ("stderr", "CT_READY", "FAIL"),
])
def test_qemu_requires_exact_console_line(run_directory, stream, output, expected):
    argv = [sys.executable, "-c", f"import sys; print({output!r}, file=sys.{stream})"]
    assert tiered.qemu_boot(argv, "CT_READY", 5, run_directory).status == expected


def test_bench_requires_recovery_and_rejects_missing_measurements(run_directory):
    settings = _profile(run_directory)["hil"]["bench"]
    profile = BenchProfile.from_dict(settings)
    assert not limit_failures({"dwf.input_bits": 1}, profile.limits)
    assert limit_failures({}, profile.limits)
    assert limit_failures({"dwf.input_bits": float("nan")}, profile.limits)
    del settings["dwf"]["reset_pin"]
    with pytest.raises(ValueError, match="recovery"):
        BenchProfile.from_dict(settings)


def test_visa_releases_power_after_failed_scope_query(run_directory, monkeypatch):
    events = []

    def query(command):
        if command == "*OPC?":
            return "1\n"
        raise OSError("Scope disconnected")

    def open_resource(resource, **_):
        return SimpleNamespace(query=query, write=events.append, close=lambda: events.append(resource))

    manager = SimpleNamespace(open_resource=open_resource, close=lambda: events.append("close manager"))
    monkeypatch.setitem(sys.modules, "pyvisa", SimpleNamespace(ResourceManager=lambda _: manager))
    profile = BenchProfile.from_dict({
        "power": {"resource": "power", "on": "ON", "off": "OFF"},
        "visa": {"frequency": {"resource": "scope", "query": "MEAS:FREQ?"}},
        "limits": {"visa.frequency": [1, 2]},
    })
    with pytest.raises(OSError, match="Scope disconnected"):
        HardwareBench(profile).measure(run_directory)
    assert events == ["OFF", "ON", "OFF", "scope", "power", "close manager"]


def test_saleae_uses_sample_timing_and_keeps_decoded_csv(run_directory, monkeypatch):
    errors = ModuleType("saleae.automation.errors")
    errors.WaitTimeoutError = TimeoutError
    monkeypatch.setitem(sys.modules, errors.__name__, errors)

    def export_raw_data_csv(directory, **_):
        output = Path(directory)
        (output / "digital.csv").write_text("Time [s],Ch0\n0,0\n1,1\n2,0\n3,1\n4,X\n", encoding="utf-8")
        (output / "analog.csv").write_text("Time [s],Channel 0\n0,-1\n1,2\n", encoding="utf-8")

    def export_data_table(path, _):
        Path(path).write_text("Data\n0xA1\n", encoding="utf-8")

    capture = SimpleNamespace(
        wait=lambda **_: None,
        export_raw_data_csv=export_raw_data_csv,
        add_analyzer=lambda name, **_: name,
        export_data_table=export_data_table,
    )
    result = capture_metrics(capture, {"channels": [0], "analog_channels": [0],
                                       "analyzer": {"name": "Async Serial"}}, run_directory)
    assert result == {"saleae.edges.0": 3, "saleae.mean_period_seconds.0": 2.0,
                      "saleae.analog_min.0": -1.0, "saleae.analog_max.0": 2.0, "saleae.decoded_rows": 1}
