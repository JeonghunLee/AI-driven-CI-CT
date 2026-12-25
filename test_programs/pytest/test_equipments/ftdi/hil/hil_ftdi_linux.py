"""FT2232H access through libusb for Linux, where the D2XX driver is not used."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import usb.core
import usb.util

from test_envs.tools.configuration.devices import equipment_usb_numbers

_VENDOR_OUT = 0x40
_RESET, _SET_LATENCY, _SET_BIT_MODE = 0x00, 0x09, 0x0B
_PACKET = 512
_STATUS_BYTES = 2


class LinuxChannel:
    """One MPSSE channel. Endpoints follow the FT2232H USB descriptor."""

    def __init__(self, device: Any, interface: int) -> None:
        self._device = device
        self._interface = interface
        self._out = 0x02 + 2 * interface
        self._in = 0x81 + 2 * interface

    def _control(self, request: int, value: int) -> None:
        self._device.ctrl_transfer(_VENDOR_OUT, request, value, self._interface + 1, None, 1000)

    def set_bit_mode(self, mode: int) -> None:
        self._control(_SET_BIT_MODE, mode << 8)  # The low byte is the output mask: all pins stay inputs.

    def prepare(self) -> None:
        for purge in (0, 1, 2):
            self._control(_RESET, purge)
        self._control(_SET_LATENCY, 2)

    def write(self, data: bytes) -> None:
        if self._device.write(self._out, data, 1000) != len(data):
            raise RuntimeError("FTDI did not accept all bytes")

    def read(self, size: int) -> bytes:
        received = bytearray()
        deadline = time.monotonic() + 1
        while len(received) < size and time.monotonic() < deadline:
            # Every USB packet starts with two modem status bytes.
            packet = bytes(self._device.read(self._in, _PACKET, 1000))
            received += packet[_STATUS_BYTES:]
        return bytes(received)


def list_channels() -> dict[str, tuple[Any, int]]:
    vendor, product = equipment_usb_numbers("ft2232")
    devices = list(usb.core.find(find_all=True, idVendor=vendor, idProduct=product))
    return {
        f"FT2232H {device.bus}-{device.address} {name}": (device, interface)
        for device in devices
        for interface, name in enumerate("AB")
    }


@contextmanager
def open_channel(device: Any, interface: int) -> Iterator[LinuxChannel]:
    detached = device.is_kernel_driver_active(interface)
    if detached:
        device.detach_kernel_driver(interface)
    try:
        usb.util.claim_interface(device, interface)
        channel = LinuxChannel(device, interface)
        channel.prepare()
        try:
            yield channel
        finally:
            channel.set_bit_mode(0)
            usb.util.release_interface(device, interface)
    finally:
        if detached:
            device.attach_kernel_driver(interface)
