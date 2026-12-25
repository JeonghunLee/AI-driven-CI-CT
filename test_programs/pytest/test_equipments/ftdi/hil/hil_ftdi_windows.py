"""FT2232H access through the FTDI D2XX driver for Windows."""

from __future__ import annotations

import ctypes
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from test_envs.tools.configuration.devices import equipment_usb_numbers

_OPENED = 1
_OPEN_BY_DESCRIPTION = 2
_PURGE_ALL = 3


def _library() -> Any:
    try:
        return ctypes.WinDLL("ftd2xx.dll")
    except OSError as error:
        raise RuntimeError("Install the FTDI D2XX driver: ftd2xx.dll was not found") from error


def _check(library: Any, name: str, *arguments: object) -> None:
    status = getattr(library, name)(*arguments)
    if status:
        raise RuntimeError(f"{name} failed with D2XX status {status}")


class WindowsChannel:
    def __init__(self, library: Any, handle: ctypes.c_void_p) -> None:
        self._library = library
        self._handle = handle

    def set_bit_mode(self, mode: int) -> None:
        # The zero mask keeps all pins as inputs.
        _check(self._library, "FT_SetBitMode", self._handle, ctypes.c_ubyte(0), ctypes.c_ubyte(mode))

    def set_uart(self, baudrate: int) -> None:
        """Use the channel as a UART with 8 data bits, no parity, and 1 stop bit."""
        self.set_bit_mode(0)
        _check(self._library, "FT_SetBaudRate", self._handle, ctypes.c_uint32(baudrate))
        _check(
            self._library, "FT_SetDataCharacteristics", self._handle,
            ctypes.c_ubyte(8), ctypes.c_ubyte(0), ctypes.c_ubyte(0),
        )
        _check(
            self._library, "FT_SetFlowControl", self._handle, ctypes.c_uint16(0), ctypes.c_ubyte(0), ctypes.c_ubyte(0)
        )
        _check(self._library, "FT_Purge", self._handle, _PURGE_ALL)

    def write(self, data: bytes) -> None:
        written = ctypes.c_uint32()
        _check(self._library, "FT_Write", self._handle, data, len(data), ctypes.byref(written))
        if written.value != len(data):
            raise RuntimeError(f"FTDI accepted {written.value} of {len(data)} bytes")

    def read(self, size: int) -> bytes:
        buffer = ctypes.create_string_buffer(size)
        received = ctypes.c_uint32()
        _check(self._library, "FT_Read", self._handle, buffer, size, ctypes.byref(received))
        return buffer.raw[: received.value]


def list_channels() -> dict[str, None]:
    library = _library()
    vendor, product = equipment_usb_numbers("ft2232")
    count = ctypes.c_uint32()
    _check(library, "FT_CreateDeviceInfoList", ctypes.byref(count))
    channels: dict[str, None] = {}
    busy = 0
    for index in range(count.value):
        flags, kind, device, location = (ctypes.c_uint32() for _ in range(4))
        serial, description = ctypes.create_string_buffer(16), ctypes.create_string_buffer(64)
        handle = ctypes.c_void_p()
        _check(
            library, "FT_GetDeviceInfoDetail", index, ctypes.byref(flags), ctypes.byref(kind),
            ctypes.byref(device), ctypes.byref(location), serial, description, ctypes.byref(handle),
        )
        # Other instruments, such as Analog Discovery 2, also contain an FTDI chip.
        if device.value == vendor << 16 | product:
            channels[description.value.decode()] = None
        elif flags.value & _OPENED:
            busy += 1
    if not channels and busy:
        raise RuntimeError(f"No free FT2232H was found: {busy} FTDI channel(s) are in use by another program")
    return channels


@contextmanager
def open_channel(name: str) -> Iterator[WindowsChannel]:
    library = _library()
    handle = ctypes.c_void_p()
    _check(library, "FT_OpenEx", name.encode(), _OPEN_BY_DESCRIPTION, ctypes.byref(handle))
    try:
        _check(library, "FT_SetTimeouts", handle, 1000, 1000)
        _check(library, "FT_Purge", handle, _PURGE_ALL)
        yield WindowsChannel(library, handle)
    finally:
        library.FT_SetBitMode(handle, ctypes.c_ubyte(0), ctypes.c_ubyte(0))
        library.FT_Close(handle)
