"""Find the connected USB devices without opening them."""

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
    for path in _LINUX_DEVICES.glob("*/idVendor"):
        vendor, product = ((path.parent / name).read_text().strip() for name in ("idVendor", "idProduct"))
        serial = path.with_name("serial")
        devices.append((f"{vendor}:{product}", serial.read_text().strip() if serial.is_file() else ""))
    return devices


def connected_devices() -> list[tuple[str, str]]:
    """Return the USB ID and the serial number of each connected device."""
    return _windows_devices() if sys.platform == "win32" else _linux_devices()


def usb_id_of(serial: str) -> str:
    """Return `vendor:product` of the USB device with this serial number, or an empty text."""
    return next((usb_id for usb_id, value in connected_devices() if serial and value.upper() == serial.upper()), "")
