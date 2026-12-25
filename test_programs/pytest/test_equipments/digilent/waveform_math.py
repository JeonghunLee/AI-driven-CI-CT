"""Shared result types for the mock and hardware WaveForms controllers."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from statistics import fmean, pstdev


def _frequency(rising: list[int], sample_rate: float) -> float:
    if len(rising) < 2:
        return 0.0
    return sample_rate * (len(rising) - 1) / (rising[-1] - rising[0])


@dataclass(frozen=True)
class ScopeCapture:
    sample_rate: float
    channels: tuple[tuple[float, ...], ...]

    def mean(self, channel: int) -> float:
        return fmean(self.channels[channel])

    def noise(self, channel: int) -> float:
        return pstdev(self.channels[channel])

    def amplitude(self, channel: int) -> float:
        return (max(self.channels[channel]) - min(self.channels[channel])) / 2

    def frequency(self, channel: int) -> float:
        samples = self.channels[channel]
        middle = self.mean(channel)
        margin = self.amplitude(channel) / 4
        rising: list[int] = []
        armed = False
        for index, value in enumerate(samples):
            if value < middle - margin:
                armed = True
            elif armed and value > middle + margin:
                rising.append(index)
                armed = False
        return _frequency(rising, self.sample_rate)


@dataclass(frozen=True)
class LogicCapture:
    sample_rate: float
    words: tuple[int, ...]

    def levels(self, pin: int) -> list[int]:
        return [word >> pin & 1 for word in self.words]

    def frequency(self, pin: int) -> float:
        levels: Sequence[int] = self.levels(pin)
        rising = [index for index in range(1, len(levels)) if levels[index] > levels[index - 1]]
        return _frequency(rising, self.sample_rate)

    def duty(self, pin: int) -> float:
        return fmean(self.levels(pin))
