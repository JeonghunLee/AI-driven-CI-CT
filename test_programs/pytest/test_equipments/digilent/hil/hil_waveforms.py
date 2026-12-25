from __future__ import annotations

import ctypes
import sys
import time

from ...output_permission import require_output_permission
from ..waveform_math import LogicCapture, ScopeCapture

_DONE = 2
_SINE = 1


def _load_library() -> ctypes.CDLL:
    try:
        if sys.platform == "win32":
            return ctypes.WinDLL("dwf.dll")
        return ctypes.CDLL("libdwf.so")
    except OSError as error:
        raise RuntimeError("Install Digilent WaveForms: the WaveForms SDK library was not found") from error


class HILWaveFormsController:
    """Analog Discovery 2 through the WaveForms SDK."""

    def __init__(self, device_name: str = "Analog Discovery 2") -> None:
        self.device_name = device_name
        self.connected = False
        self._handle = ctypes.c_int(0)

    def _call(self, name: str, *arguments: object) -> None:
        if not getattr(self._library, name)(*arguments):
            message = ctypes.create_string_buffer(512)
            self._library.FDwfGetLastErrorMsg(message)
            raise RuntimeError(f"{name}: {message.value.decode(errors='replace').strip() or 'failed'}")

    def connect(self) -> None:
        self._library = _load_library()
        count = ctypes.c_int()
        self._call("FDwfEnum", 0, ctypes.byref(count))
        for index in range(count.value):
            name = ctypes.create_string_buffer(32)
            self._call("FDwfEnumDeviceName", index, name)
            if name.value.decode() == self.device_name:
                self._call("FDwfDeviceOpen", index, ctypes.byref(self._handle))
                self.connected = True
                return
        raise RuntimeError(f"{self.device_name} was not found")

    def disconnect(self) -> None:
        if not self.connected:
            return
        try:
            self.stop_outputs()
        finally:
            self._library.FDwfDeviceClose(self._handle)
            self.connected = False

    def monitor(self) -> dict[str, float]:
        self._call("FDwfAnalogIOStatus", self._handle)
        count = ctypes.c_int()
        self._call("FDwfAnalogIOChannelCount", self._handle, ctypes.byref(count))
        for channel in range(count.value):
            name, label = ctypes.create_string_buffer(32), ctypes.create_string_buffer(16)
            self._call("FDwfAnalogIOChannelName", self._handle, channel, name, label)
            if name.value != b"USB Monitor":
                continue
            values = []
            for node in range(3):
                value = ctypes.c_double()
                self._call("FDwfAnalogIOChannelNodeStatus", self._handle, channel, node, ctypes.byref(value))
                values.append(value.value)
            return dict(zip(("usb_voltage", "usb_current", "temperature"), values, strict=True))
        raise RuntimeError("The device has no USB monitor")

    def _wait(self, status_function: str) -> None:
        state = ctypes.c_ubyte()
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            self._call(status_function, self._handle, 1, ctypes.byref(state))
            if state.value == _DONE:
                return
            time.sleep(0.005)
        raise TimeoutError(f"{status_function}: the acquisition did not finish")

    def capture_scope(self, samples: int = 8192, sample_rate: float = 1e6) -> ScopeCapture:
        self._call("FDwfAnalogInReset", self._handle)
        self._call("FDwfAnalogInFrequencySet", self._handle, ctypes.c_double(sample_rate))
        self._call("FDwfAnalogInBufferSizeSet", self._handle, samples)
        for channel in (0, 1):
            self._call("FDwfAnalogInChannelEnableSet", self._handle, channel, 1)
            self._call("FDwfAnalogInChannelRangeSet", self._handle, channel, ctypes.c_double(10))
        time.sleep(0.5)  # The input offset needs time to settle after a range change.
        self._call("FDwfAnalogInConfigure", self._handle, 1, 1)
        self._wait("FDwfAnalogInStatus")
        channels = []
        for channel in (0, 1):
            buffer = (ctypes.c_double * samples)()
            self._call("FDwfAnalogInStatusData", self._handle, channel, buffer, samples)
            channels.append(tuple(buffer))
        return ScopeCapture(sample_rate, tuple(channels))

    def capture_logic(self, samples: int = 4096, sample_rate: float = 1e6) -> LogicCapture:
        clock = ctypes.c_double()
        self._call("FDwfDigitalInReset", self._handle)
        self._call("FDwfDigitalInInternalClockInfo", self._handle, ctypes.byref(clock))
        divider = max(1, round(clock.value / sample_rate))
        self._call("FDwfDigitalInDividerSet", self._handle, divider)
        self._call("FDwfDigitalInSampleFormatSet", self._handle, 16)
        self._call("FDwfDigitalInBufferSizeSet", self._handle, samples)
        self._call("FDwfDigitalInTriggerPositionSet", self._handle, samples)
        self._call("FDwfDigitalInConfigure", self._handle, 1, 1)
        self._wait("FDwfDigitalInStatus")
        buffer = (ctypes.c_uint16 * samples)()
        self._call("FDwfDigitalInStatusData", self._handle, buffer, ctypes.sizeof(buffer))
        return LogicCapture(clock.value / divider, tuple(buffer))

    def start_wave(self, frequency: float, amplitude: float) -> None:
        require_output_permission("Waveform generator W1")
        self._call("FDwfAnalogOutNodeEnableSet", self._handle, 0, 0, 1)
        self._call("FDwfAnalogOutNodeFunctionSet", self._handle, 0, 0, ctypes.c_ubyte(_SINE))
        self._call("FDwfAnalogOutNodeFrequencySet", self._handle, 0, 0, ctypes.c_double(frequency))
        self._call("FDwfAnalogOutNodeAmplitudeSet", self._handle, 0, 0, ctypes.c_double(amplitude))
        self._call("FDwfAnalogOutConfigure", self._handle, 0, 1)

    def start_pattern(self, pin: int, frequency: float) -> None:
        require_output_permission(f"Pattern generator DIO {pin}")
        clock = ctypes.c_double()
        self._call("FDwfDigitalOutInternalClockInfo", self._handle, ctypes.byref(clock))
        half = 50
        self._call("FDwfDigitalOutEnableSet", self._handle, pin, 1)
        self._call("FDwfDigitalOutDividerSet", self._handle, pin, round(clock.value / frequency / half / 2))
        self._call("FDwfDigitalOutCounterSet", self._handle, pin, half, half)
        self._call("FDwfDigitalOutConfigure", self._handle, 1)

    def start_supply(self, voltage: float) -> None:
        require_output_permission("Power supply V+")
        if not 0.5 <= voltage <= 5.0:
            raise ValueError("V+ must be between 0.5 V and 5 V")
        self._call("FDwfAnalogIOChannelNodeSet", self._handle, 0, 1, ctypes.c_double(voltage))
        self._call("FDwfAnalogIOChannelNodeSet", self._handle, 0, 0, ctypes.c_double(1))
        self._call("FDwfAnalogIOEnableSet", self._handle, 1)

    def stop_outputs(self) -> None:
        for name in ("FDwfAnalogIOReset", "FDwfDigitalOutReset"):
            self._call(name, self._handle)
        self._call("FDwfAnalogOutReset", self._handle, -1)
