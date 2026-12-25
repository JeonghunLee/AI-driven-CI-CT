from __future__ import annotations

import sys
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from test_envs.tools.configuration.devices import equipment_config

from ...output_permission import require_output_permission
from ..buses import FTDIBuses
from ..mpsse import Channel, MPSSESession


class HILFTDIController(FTDIBuses):
    """FT2232H through D2XX on Windows and libusb on Linux. Only the bus functions drive pins."""

    def __init__(self) -> None:
        self.connected = False
        self.usb_id = ""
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
        self.usb_id = equipment_config("ft2232")["usb_id"]  # Only devices with this ID are listed.
        self.connected = True

    def disconnect(self) -> None:
        self.channels = ()
        self._channels = {}
        self.connected = False

    def _permit(self, function: str) -> None:
        require_output_permission(function)

    def uart_loopback(self, channel: str, data: bytes, baudrate: int) -> bytes:
        """Send data on TXD and return the bytes that arrive on RXD of the same channel."""
        self._permit("FTDI UART")
        if channel not in self._channels:
            raise RuntimeError(f"FTDI channel is not connected: {channel}")
        if sys.platform != "win32":
            raise RuntimeError("The FTDI UART function supports Windows only")
        with self._open(channel) as opened:
            opened.set_uart(baudrate)
            opened.write(data)
            return opened.read(len(data))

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
