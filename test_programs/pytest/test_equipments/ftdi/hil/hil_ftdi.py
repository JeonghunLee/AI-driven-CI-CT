from __future__ import annotations

import sys
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Protocol

_BIT_MODE_RESET = 0
_BIT_MODE_MPSSE = 2


class Channel(Protocol):
    def set_bit_mode(self, mode: int) -> None: ...

    def write(self, data: bytes) -> None: ...

    def read(self, size: int) -> bytes: ...


def mpsse_loopback(channel: Channel, data: bytes) -> bytes:
    """Send data through the MPSSE engine with the loopback inside the chip."""
    channel.set_bit_mode(_BIT_MODE_RESET)
    channel.set_bit_mode(_BIT_MODE_MPSSE)
    time.sleep(0.05)
    channel.write(b"\xaa")  # An invalid command: a working MPSSE answers FA AA.
    answer = channel.read(2)
    if answer != b"\xfa\xaa":
        raise RuntimeError(f"The MPSSE engine did not answer: {answer.hex() or 'no data'}")
    # All pins input, internal loopback on, then shift the data and flush the answer.
    channel.write(b"\x80\x00\x00\x82\x00\x00\x84\x86\x05\x00")
    channel.write(b"\x39" + (len(data) - 1).to_bytes(2, "little") + data + b"\x87")
    received = channel.read(len(data))
    channel.write(b"\x85")
    return received


class HILFTDIController:
    """FT2232H through D2XX on Windows and libusb on Linux. Every pin stays an input."""

    def __init__(self) -> None:
        self.connected = False
        self.channels: tuple[str, ...] = ()
        self._channels: dict[str, Any] = {}

    def connect(self) -> None:
        if sys.platform == "win32":
            from .hil_ftdi_windows import list_channels
        elif sys.platform == "linux":
            from .hil_ftdi_linux import list_channels
        else:
            raise RuntimeError("The FTDI check supports Windows and Linux only")
        self._channels = list_channels()
        if not self._channels:
            raise RuntimeError("No FT2232H was found: connect the adapter")
        self.channels = tuple(self._channels)
        self.connected = True

    def disconnect(self) -> None:
        self.channels = ()
        self._channels = {}
        self.connected = False

    @contextmanager
    def _open(self, name: str) -> Iterator[Channel]:
        if sys.platform == "win32":
            from .hil_ftdi_windows import open_channel

            with open_channel(name) as channel:
                yield channel
        else:
            from .hil_ftdi_linux import open_channel

            device, interface = self._channels[name]
            with open_channel(device, interface) as channel:
                yield channel

    def loopback(self, channel: str, data: bytes) -> bytes:
        if channel not in self._channels:
            raise RuntimeError(f"FTDI channel is not connected: {channel}")
        if not 1 <= len(data) <= 1024:
            raise ValueError("The loopback size must be between 1 and 1024 bytes")
        with self._open(channel) as opened:
            return mpsse_loopback(opened, data)
