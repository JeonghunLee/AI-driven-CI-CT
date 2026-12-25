from __future__ import annotations

import math

from ..waveform_math import LogicCapture, ScopeCapture


class MockWaveFormsController:
    """Simulated Analog Discovery 2 with the wiring that the output tests need."""

    def __init__(self) -> None:
        self.connected = False
        self.device_name = "Analog Discovery 2 (Mock)"
        self._wave: tuple[float, float] | None = None
        self._pattern: tuple[int, float] | None = None
        self._supply = 0.0

    def connect(self) -> None:
        self.connected = True

    def disconnect(self) -> None:
        self.stop_outputs()
        self.connected = False

    def _require_connection(self) -> None:
        if not self.connected:
            raise RuntimeError("Analog Discovery 2 is not connected")

    def monitor(self) -> dict[str, float]:
        self._require_connection()
        return {"usb_voltage": 5.0, "usb_current": 0.3, "temperature": 35.0}

    def capture_scope(self, samples: int = 8192, sample_rate: float = 1e6) -> ScopeCapture:
        self._require_connection()
        noise = [0.002 if index % 2 else -0.002 for index in range(samples)]
        frequency, amplitude = self._wave or (0.0, 0.0)
        first = tuple(
            amplitude * math.sin(2 * math.pi * frequency * index / sample_rate) + value
            for index, value in enumerate(noise)
        )
        return ScopeCapture(sample_rate, (first, tuple(self._supply + value for value in noise)))

    def capture_logic(self, samples: int = 4096, sample_rate: float = 1e6) -> LogicCapture:
        self._require_connection()
        if self._pattern is None:
            return LogicCapture(sample_rate, (0,) * samples)
        pin, frequency = self._pattern
        half = sample_rate / frequency / 2
        return LogicCapture(sample_rate, tuple(int(index / half) % 2 << pin for index in range(samples)))

    def start_wave(self, frequency: float, amplitude: float) -> None:
        self._require_connection()
        self._wave = (frequency, amplitude)

    def start_pattern(self, pin: int, frequency: float) -> None:
        self._require_connection()
        self._pattern = (pin, frequency)

    def start_supply(self, voltage: float) -> None:
        self._require_connection()
        self._supply = voltage

    def stop_outputs(self) -> None:
        self._wave = None
        self._pattern = None
        self._supply = 0.0
