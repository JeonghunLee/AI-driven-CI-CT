from __future__ import annotations

import ctypes
import sys
import time

_FT2232H = 0x04036010
_OPENED = 1
_OPEN_BY_DESCRIPTION = 2
_BIT_MODE_RESET = 0
_BIT_MODE_MPSSE = 2


class HILFTDIController:
    """FT2232H through the FTDI D2XX driver. Every pin stays an input."""

    def __init__(self) -> None:
        self.connected = False
        self.channels: tuple[str, ...] = ()

    def connect(self) -> None:
        if sys.platform != "win32":
            raise RuntimeError("The FTDI check supports Windows only")
        try:
            self._library = ctypes.WinDLL("ftd2xx.dll")
        except OSError as error:
            raise RuntimeError("Install the FTDI D2XX driver: ftd2xx.dll was not found") from error
        count = ctypes.c_uint32()
        self._check("FT_CreateDeviceInfoList", ctypes.byref(count))
        channels = []
        busy = 0
        for index in range(count.value):
            flags, kind, device, location = (ctypes.c_uint32() for _ in range(4))
            serial, description = ctypes.create_string_buffer(16), ctypes.create_string_buffer(64)
            handle = ctypes.c_void_p()
            self._check(
                "FT_GetDeviceInfoDetail", index, ctypes.byref(flags), ctypes.byref(kind), ctypes.byref(device),
                ctypes.byref(location), serial, description, ctypes.byref(handle),
            )
            # Other instruments, such as Analog Discovery 2, also contain an FTDI chip.
            if device.value == _FT2232H:
                channels.append(description.value.decode())
            elif flags.value & _OPENED:
                busy += 1
        if not channels:
            reason = f"{busy} FTDI channel(s) are in use by another program" if busy else "connect the adapter"
            raise RuntimeError(f"No free FT2232H was found: {reason}")
        self.channels = tuple(channels)
        self.connected = True

    def disconnect(self) -> None:
        self.channels = ()
        self.connected = False

    def _check(self, name: str, *arguments: object) -> None:
        status = getattr(self._library, name)(*arguments)
        if status:
            raise RuntimeError(f"{name} failed with D2XX status {status}")

    def _write(self, handle: ctypes.c_void_p, data: bytes) -> None:
        written = ctypes.c_uint32()
        self._check("FT_Write", handle, data, len(data), ctypes.byref(written))
        if written.value != len(data):
            raise RuntimeError(f"FTDI accepted {written.value} of {len(data)} bytes")

    def _read(self, handle: ctypes.c_void_p, size: int) -> bytes:
        buffer = ctypes.create_string_buffer(size)
        received = ctypes.c_uint32()
        self._check("FT_Read", handle, buffer, size, ctypes.byref(received))
        return buffer.raw[: received.value]

    def loopback(self, channel: str, data: bytes) -> bytes:
        """Send data through the MPSSE engine with the loopback inside the chip."""
        if channel not in self.channels:
            raise RuntimeError(f"FTDI channel is not connected: {channel}")
        if not 1 <= len(data) <= 1024:
            raise ValueError("The loopback size must be between 1 and 1024 bytes")
        handle = ctypes.c_void_p()
        self._check("FT_OpenEx", channel.encode(), _OPEN_BY_DESCRIPTION, ctypes.byref(handle))
        try:
            self._check("FT_SetTimeouts", handle, 1000, 1000)
            self._check("FT_SetBitMode", handle, ctypes.c_ubyte(0), ctypes.c_ubyte(_BIT_MODE_RESET))
            self._check("FT_SetBitMode", handle, ctypes.c_ubyte(0), ctypes.c_ubyte(_BIT_MODE_MPSSE))
            time.sleep(0.05)
            self._check("FT_Purge", handle, 3)
            self._write(handle, b"\xaa")  # An invalid command: a working MPSSE answers FA AA.
            answer = self._read(handle, 2)
            if answer != b"\xfa\xaa":
                raise RuntimeError(f"The MPSSE engine did not answer: {answer.hex() or 'no data'}")
            # All pins input, internal loopback on, then shift the data and flush the answer.
            self._write(handle, b"\x80\x00\x00\x82\x00\x00\x84\x86\x05\x00")
            self._write(handle, b"\x39" + (len(data) - 1).to_bytes(2, "little") + data + b"\x87")
            received = self._read(handle, len(data))
            self._write(handle, b"\x85")
            return received
        finally:
            self._library.FT_SetBitMode(handle, ctypes.c_ubyte(0), ctypes.c_ubyte(_BIT_MODE_RESET))
            self._library.FT_Close(handle)
