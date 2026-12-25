"""USB IDs of the equipment: the configured ones, and the ones of the connected devices."""

from __future__ import annotations

import ctypes
import re
import sys
import tomllib
from pathlib import Path

from test_envs.tools.configuration import CONFIG_DIR

EQUIPMENT_CONFIG = CONFIG_DIR / "equipment.toml"
_LINUX_DEVICES = Path("/sys/bus/usb/devices")
_FILTER = 0x101  # Devices of one enumerator that are present now.


def configured(equipment: str) -> dict[str, str]:
    """Return the name and the USB ID of one equipment from `equipment.toml`."""
    try:
        entry = tomllib.loads(EQUIPMENT_CONFIG.read_text(encoding="utf-8"))[equipment]
        name, usb_id = entry["name"], entry["usb_id"].lower()
    except (OSError, tomllib.TOMLDecodeError, KeyError) as error:
        raise RuntimeError(f"Invalid equipment configuration: {EQUIPMENT_CONFIG}: {equipment}: {error}") from error
    if not re.fullmatch(r"[0-9a-f]{4}:[0-9a-f]{4}", usb_id):
        raise RuntimeError(f"The USB ID of {equipment} must look like 0403:6010: {usb_id}")
    return {"name": name, "usb_id": usb_id}


def configured_numbers(equipment: str) -> tuple[int, int]:
    """Return the vendor and the product number of one equipment."""
    vendor, product = configured(equipment)["usb_id"].split(":")
    return int(vendor, 16), int(product, 16)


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
