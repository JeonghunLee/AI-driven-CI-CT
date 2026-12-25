"""Find the USB ID of connected equipment without opening it."""

from __future__ import annotations

import ctypes
import re
import sys
from pathlib import Path

_LINUX_DEVICES = Path("/sys/bus/usb/devices")
_FILTER = 0x101  # Devices of one enumerator that are present now.


def _windows_devices() -> list[tuple[str, str]]:
    library = ctypes.WinDLL("cfgmgr32.dll")
    size = ctypes.c_ulong()
    if library.CM_Get_Device_ID_List_SizeW(ctypes.byref(size), "USB", _FILTER):
        return []
    buffer = ctypes.create_unicode_buffer(size.value)
    if library.CM_Get_Device_ID_ListW("USB", buffer, size, _FILTER):
        return []
    pattern = r"USB\\VID_([0-9A-F]{4})&PID_([0-9A-F]{4})\\([^\\]+)"
    found = (re.fullmatch(pattern, name, re.IGNORECASE) for name in buffer[:].split("\0"))
    return [(f"{match[1]}:{match[2]}".lower(), match[3]) for match in found if match]


def _linux_devices() -> list[tuple[str, str]]:
    devices = []
    for path in _LINUX_DEVICES.glob("*/serial"):
        vendor, product = ((path.parent / name).read_text().strip() for name in ("idVendor", "idProduct"))
        devices.append((f"{vendor}:{product}", path.read_text().strip()))
    return devices


def usb_id_of(serial: str) -> str:
    """Return `vendor:product` of the USB device with this serial number, or an empty text."""
    devices = _windows_devices() if sys.platform == "win32" else _linux_devices()
    return next((usb_id for usb_id, value in devices if value.upper() == serial.upper()), "")
