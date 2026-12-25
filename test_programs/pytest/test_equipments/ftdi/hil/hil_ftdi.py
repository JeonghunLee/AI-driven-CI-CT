from __future__ import annotations

import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from ..mpsse import Channel, MPSSESession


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

    @contextmanager
    def session(self, channel: str) -> Iterator[MPSSESession]:
        if channel not in self._channels:
            raise RuntimeError(f"FTDI channel is not connected: {channel}")
        with self._open(channel) as opened:
            session = MPSSESession(opened)
            yield session
            session.close()

    def loopback(self, channel: str, data: bytes) -> bytes:
        with self.session(channel) as session:
            return session.loopback(data)
