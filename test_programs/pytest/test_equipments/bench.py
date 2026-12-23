"""Board-independent bench operations for the tiered pytest scenario."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
import csv
import ctypes
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from time import sleep
from typing import Protocol


def _mapping(value: object, name: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def _text(settings: dict, key: str) -> str:
    value = settings.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value


def _number(value: object, name: str, low: float = 0) -> float:
    if type(value) not in (int, float) or not math.isfinite(value) or value < low:
        raise ValueError(f"Invalid {name}: {value!r}")
    return value


def _integer(value: object, name: str, low: int = 0, high: int = 0xFFFFFFFF) -> int:
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Invalid {name}: {value!r}")
    return value


def _visa_settings(settings: dict) -> None:
    _text(settings, "resource")
    _integer(settings.get("timeout_ms", 3000), "VISA timeout_ms", 1)
    setup = settings.get("setup", [])
    if not isinstance(setup, list) or not all(isinstance(item, str) and item.strip() for item in setup):
        raise ValueError("VISA setup must be an array of SCPI writes")


@dataclass(frozen=True)
class BenchProfile:
    limits: dict[str, list[float]]
    visa: dict[str, dict]
    power: dict | None
    dwf: dict | None
    saleae: dict | None

    @classmethod
    def from_dict(cls, raw: object) -> BenchProfile:
        profile = _mapping(raw, "hil.bench")
        limits = _mapping(profile.get("limits"), "limits")
        visa = _mapping(profile.get("visa", {}), "visa")
        metrics = set()
        for name, value in visa.items():
            instrument = _mapping(value, f"visa.{name}")
            _visa_settings(instrument)
            _text(instrument, "query")
            metrics.add(f"visa.{name}")
        power = profile.get("power")
        if power is not None:
            power = _mapping(power, "power")
            _visa_settings(power)
            _text(power, "on")
            _text(power, "off")
            _number(power.get("settle_seconds", 0), "power settle_seconds")
            _number(power.get("off_seconds", 1), "power off_seconds", 0.001)
        dwf = profile.get("dwf")
        if dwf is not None:
            dwf = _mapping(dwf, "dwf")
            _integer(dwf.get("device_index"), "DWF device_index", high=0x7FFFFFFF)
            pattern = dwf.get("pattern", [])
            if not isinstance(pattern, list):
                raise ValueError("DWF pattern must be an array")
            output_mask = _integer(dwf.get("output_mask", 0), "DWF output_mask")
            for step in pattern:
                step = _mapping(step, "DWF pattern step")
                value = _integer(step.get("value"), "DWF pattern value")
                if not output_mask or value & ~output_mask:
                    raise ValueError("DWF pattern uses pins outside output_mask")
                _number(step.get("hold_seconds", 0), "DWF hold_seconds")
            if "input_mask" in dwf:
                _integer(dwf["input_mask"], "DWF input_mask", 1)
                metrics.add("dwf.input_bits")
            if "reset_pin" in dwf:
                pin = _integer(dwf["reset_pin"], "DWF reset_pin", high=31)
                if output_mask & (1 << pin) or type(dwf.get("reset_active_high")) is not bool:
                    raise ValueError("Configure reset polarity and reserve the DWF reset pin")
                _number(dwf.get("reset_seconds", 0.1), "DWF reset_seconds", 0.001)
        saleae = profile.get("saleae")
        if saleae is not None:
            saleae = _mapping(saleae, "saleae")
            _text(saleae, "device_id")
            channels = saleae.get("channels")
            if not isinstance(channels, list) or not channels:
                raise ValueError("Saleae digital channels are required")
            for channel in channels:
                _integer(channel, "Saleae digital channel", high=31)
                metrics.add(f"saleae.edges.{channel}")
                metrics.add(f"saleae.mean_period_seconds.{channel}")
            if len(set(channels)) != len(channels):
                raise ValueError("Saleae digital channels must be unique")
            _integer(saleae.get("sample_rate"), "Saleae sample_rate", 1)
            _integer(saleae.get("port", 10430), "Saleae port", 1, 65535)
            _number(saleae.get("duration_seconds"), "Saleae duration_seconds", 0.001)
            _number(saleae.get("timeout_seconds", 15), "Saleae timeout_seconds", 0.001)
            analog_channels = saleae.get("analog_channels", [])
            if not isinstance(analog_channels, list):
                raise ValueError("Saleae analog_channels must be an array")
            if analog_channels:
                _integer(saleae.get("analog_sample_rate"), "Saleae analog sample rate", 1)
            for channel in analog_channels:
                _integer(channel, "Saleae analog channel", high=31)
                metrics.update({f"saleae.analog_min.{channel}", f"saleae.analog_max.{channel}"})
            if "analyzer" in saleae:
                analyzer = _mapping(saleae["analyzer"], "Saleae analyzer")
                _text(analyzer, "name")
                _mapping(analyzer.get("settings", {}), "Saleae analyzer settings")
                metrics.add("saleae.decoded_rows")
        if power is None and (dwf is None or "reset_pin" not in dwf):
            raise ValueError("Configure power cycling or a DWF reset pin for HIL recovery")
        if not limits or limits.keys() - metrics:
            raise ValueError(f"Configure limits for measured signals from {sorted(metrics)}")
        for name, bounds in limits.items():
            if not isinstance(bounds, list) or len(bounds) != 2:
                raise ValueError(f"Limit {name} needs an inclusive [min, max]")
            lower, upper = (_number(bound, name, -math.inf) for bound in bounds)
            if lower > upper:
                raise ValueError(f"Limit {name} has min greater than max")
        return cls(limits, visa, power, dwf, saleae)


class Bench(Protocol):
    def measure(self, output: Path) -> dict[str, float]: ...


def limit_failures(measurements: dict[str, float], limits: dict[str, list[float]]) -> list[str]:
    failures = []
    for name, (lower, upper) in limits.items():
        value = measurements.get(name)
        if value is None or not lower <= value <= upper:
            failures.append(f"{name}: {value!r} outside [{lower}, {upper}]")
    return failures


@contextmanager
def visa_resources() -> Iterator:
    import pyvisa

    with ExitStack() as sessions, ExitStack() as resources:
        managers = {}

        def open_resource(settings: dict):
            backend = settings.get("backend", "")
            if backend not in managers:
                managers[backend] = pyvisa.ResourceManager(backend)
                sessions.callback(managers[backend].close)
            manager = managers[backend]
            options = {key: settings[key] for key in ("read_termination", "write_termination") if key in settings}
            timeout = settings.get("timeout_ms", 3000)
            resource = manager.open_resource(settings["resource"], open_timeout=timeout,
                                             timeout=timeout, **options)
            resources.callback(resource.close)
            if settings.get("clear", False):
                resource.clear()
            return resource

        yield open_resource


def scpi_write(resource, instructions: list[str]) -> None:
    for instruction in instructions:
        resource.write(instruction)
    if resource.query("*OPC?").strip() != "1":
        raise RuntimeError("SCPI operation did not complete")


@contextmanager
def powered(power, settings: dict) -> Iterator[None]:
    try:
        scpi_write(power, [settings["off"], *settings.get("setup", []), settings["on"]])
        sleep(settings.get("settle_seconds", 0))
        yield
    finally:
        scpi_write(power, [settings["off"]])


class Digilent:
    def __init__(self, settings: dict):
        self.settings = settings
        self.handle = ctypes.c_int()
        library = settings.get("library", {"win32": "dwf.dll", "darwin":
                               "/Library/Frameworks/dwf.framework/dwf"}.get(sys.platform, "libdwf.so"))
        self.sdk = ctypes.CDLL(library)

    def _call(self, function: str, types: list, *args) -> None:
        call = getattr(self.sdk, function)
        call.argtypes = types
        call.restype = ctypes.c_int
        if not call(*args):
            raise OSError(f"WaveForms SDK call failed: {function}")

    def _dio(self, function: str, types: list, *args) -> None:
        self._call(f"FDwfDigitalIO{function}", [ctypes.c_int, *types], self.handle, *args)

    def __enter__(self) -> Digilent:
        count = ctypes.c_int()
        self._call("FDwfEnum", [ctypes.c_int, ctypes.POINTER(ctypes.c_int)], 0, ctypes.byref(count))
        if self.settings["device_index"] >= count.value:
            raise OSError("Configured WaveForms device is unavailable")
        self._call("FDwfDeviceOpen", [ctypes.c_int, ctypes.POINTER(ctypes.c_int)],
                   self.settings["device_index"], ctypes.byref(self.handle))
        if not self.handle.value:
            raise OSError("WaveForms SDK did not open the configured device")
        return self

    def __exit__(self, *_exc) -> None:
        try:
            self._dio("OutputEnableSet", [ctypes.c_uint], 0)
            self._dio("Configure", [])
        finally:
            close = self.sdk.FDwfDeviceClose
            close.argtypes = [ctypes.c_int]
            close.restype = None
            close(self.handle)

    def drive(self, mask: int, value: int) -> None:
        supported = ctypes.c_uint()
        self._dio("OutputEnableInfo", [ctypes.POINTER(ctypes.c_uint)], ctypes.byref(supported))
        if mask & ~supported.value:
            raise ValueError("DWF mask includes unsupported output pins")
        self._dio("OutputSet", [ctypes.c_uint], value)
        self._dio("OutputEnableSet", [ctypes.c_uint], mask)
        self._dio("Configure", [])

    def read(self, mask: int) -> int:
        supported = ctypes.c_uint()
        self._dio("InputInfo", [ctypes.POINTER(ctypes.c_uint)], ctypes.byref(supported))
        if mask & ~supported.value:
            raise ValueError("DWF mask includes unsupported input pins")
        self._dio("Status", [])
        bits = ctypes.c_uint()
        self._dio("InputStatus", [ctypes.POINTER(ctypes.c_uint)], ctypes.byref(bits))
        return bits.value & mask


@contextmanager
def saleae_capture(settings: dict) -> Iterator:
    from saleae import automation

    with automation.Manager.connect(address=settings.get("address", "127.0.0.1"),
                                    port=settings.get("port", 10430),
                                    connect_timeout_seconds=settings.get("timeout_seconds", 15)) as manager:
        connected = {device.device_id for device in manager.get_devices(include_simulation_devices=False)}
        if settings["device_id"] not in connected:
            raise RuntimeError("Configured physical Saleae device is unavailable")
        device = automation.LogicDeviceConfiguration(enabled_digital_channels=settings["channels"],
                                                     digital_sample_rate=settings["sample_rate"],
                                                     enabled_analog_channels=settings.get("analog_channels", []),
                                                     analog_sample_rate=settings.get("analog_sample_rate"),
                                                     digital_threshold_volts=settings.get("threshold_volts"))
        configuration = automation.CaptureConfiguration(
            capture_mode=automation.TimedCaptureMode(duration_seconds=settings["duration_seconds"])
        )
        with manager.start_capture(device_id=settings["device_id"], device_configuration=device,
                                   capture_configuration=configuration) as capture:
            yield capture


def saleae_columns(fieldnames: list[str] | None, channels: list[int]) -> dict[int, str]:
    names = set(fieldnames or [])
    columns = {}
    for channel in channels:
        column = next((name for name in (f"Channel {channel}", f"Ch{channel}") if name in names), None)
        if column is None:
            raise ValueError(f"Saleae export is missing channel {channel}")
        columns[channel] = column
    return columns


def capture_metrics(capture, settings: dict, output: Path) -> dict[str, float]:
    from saleae.automation.errors import WaitTimeoutError

    try:
        capture.wait(timeout_seconds=settings.get("timeout_seconds", 15))
    except WaitTimeoutError:
        capture.stop()
        raise
    analog_channels = settings.get("analog_channels", [])
    capture.export_raw_data_csv(str(output), digital_channels=settings["channels"], analog_channels=analog_channels)
    first_rise = {}
    last_rise = {}
    with (output / "digital.csv").open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, skipinitialspace=True)
        columns = saleae_columns(reader.fieldnames, settings["channels"])
        if "Time [s]" not in reader.fieldnames:
            raise ValueError("Saleae export is missing timestamps")
        edges = dict.fromkeys(columns, 0)
        rising_count = dict.fromkeys(columns, 0)
        previous = next(reader, None)
        if not previous or any(previous[column] not in {"0", "1"} for column in columns.values()):
            raise ValueError("Saleae export is missing initial digital states")
        previous_timestamp = float(previous["Time [s]"])
        if not math.isfinite(previous_timestamp):
            raise ValueError("Saleae export has an invalid starting timestamp")
        for row in reader:
            timestamp = float(row["Time [s]"])
            if not math.isfinite(timestamp) or not timestamp >= previous_timestamp:
                raise ValueError("Saleae export has invalid timestamps")
            if all(row[column] == "X" for column in columns.values()) and next(reader, None) is None:
                break  # Logic 2 may terminate the capture with an all-channel end marker.
            for channel, column in columns.items():
                if row[column] not in {"0", "1"}:
                    raise ValueError(f"Invalid digital sample in {channel}")
                if row[column] != previous[column]:
                    edges[channel] += 1
                    if row[column] == "1":
                        rising_count[channel] += 1
                        first_rise.setdefault(channel, timestamp)
                        last_rise[channel] = timestamp
            previous = row
            previous_timestamp = timestamp
    metrics = {f"saleae.edges.{channel}": count for channel, count in edges.items()}
    for channel, count in rising_count.items():
        if count > 1:
            metrics[f"saleae.mean_period_seconds.{channel}"] = (last_rise[channel] - first_rise[channel]) / (count - 1)
    if analog_channels:
        ranges = {}
        with (output / "analog.csv").open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, skipinitialspace=True)
            analog_columns_by_id = saleae_columns(reader.fieldnames, analog_channels)
            for row in reader:
                for channel, column in analog_columns_by_id.items():
                    sample = row[column]
                    if sample:
                        value = float(sample)
                        if not math.isfinite(value):
                            raise ValueError(f"Invalid analog sample in {channel}")
                        low, high = ranges.get(channel, (value, value))
                        ranges[channel] = min(low, value), max(high, value)
        for channel, (low, high) in ranges.items():
            metrics[f"saleae.analog_min.{channel}"] = low
            metrics[f"saleae.analog_max.{channel}"] = high
    if analyzer := settings.get("analyzer"):
        decoded = output / "decoded.csv"
        handle = capture.add_analyzer(analyzer["name"], settings=analyzer.get("settings", {}))
        capture.export_data_table(str(decoded), [handle])
        with decoded.open(encoding="utf-8-sig", newline="") as source:
            metrics["saleae.decoded_rows"] = sum(1 for _ in csv.DictReader(source))
    return metrics


class HardwareBench:
    def __init__(self, profile: BenchProfile):
        self.profile = profile

    def measure(self, output: Path) -> dict[str, float]:
        profile = self.profile
        metrics: dict[str, float] = {}
        with ExitStack() as stack:
            open_visa = stack.enter_context(visa_resources()) if profile.power or profile.visa else None
            if profile.power is not None:
                stack.enter_context(powered(open_visa(profile.power), profile.power))
            instruments = {}
            for name, settings in profile.visa.items():
                instrument = open_visa(settings)
                scpi_write(instrument, settings.get("setup", []))
                instruments[name] = instrument
            digilent = stack.enter_context(Digilent(profile.dwf)) if profile.dwf is not None else None
            capture = stack.enter_context(saleae_capture(profile.saleae)) if profile.saleae is not None else None
            if digilent is not None:
                for step in profile.dwf.get("pattern", []):
                    digilent.drive(profile.dwf["output_mask"], step["value"])
                    sleep(step.get("hold_seconds", 0))
                if "input_mask" in profile.dwf:
                    metrics["dwf.input_bits"] = digilent.read(profile.dwf["input_mask"])
            if capture is not None:
                metrics.update(capture_metrics(capture, profile.saleae, output))
            for name, instrument in instruments.items():
                metrics[f"visa.{name}"] = float(instrument.query(profile.visa[name]["query"]).strip())
        return metrics

    def recover(self) -> None:
        if self.profile.power is not None:
            settings = self.profile.power
            with visa_resources() as open_resource:
                power = open_resource(settings)
                scpi_write(power, [settings["off"]])
                sleep(settings.get("off_seconds", 1))
                try:
                    scpi_write(power, [*settings.get("setup", []), settings["on"]])
                    sleep(settings.get("settle_seconds", 0))
                finally:
                    scpi_write(power, [settings["off"]])
        else:
            settings = self.profile.dwf
            with Digilent(settings) as digilent:
                mask = 1 << settings["reset_pin"]
                digilent.drive(mask, mask if settings["reset_active_high"] else 0)
                sleep(settings.get("reset_seconds", 0.1))


def load_bench(path: Path) -> BenchProfile:
    return BenchProfile.from_dict(json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    HardwareBench(load_bench(Path(sys.argv[1]))).recover()
