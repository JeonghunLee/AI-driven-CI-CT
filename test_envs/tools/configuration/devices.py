"""Settings in `test_equipments.toml` and `test_interface.toml`."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Any

from test_envs.tools.configuration import CONFIG_DIR
from test_envs.tools.configuration.usb_devices import connected_devices

EQUIPMENTS_PATH = CONFIG_DIR / "test_equipments.toml"
INTERFACE_PATH = CONFIG_DIR / "test_interface.toml"


def _load(path: Path) -> dict[str, Any]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as error:
        raise RuntimeError(f"Invalid configuration: {path.name}: {error}") from error


def _section(path: Path, name: str) -> dict[str, Any]:
    try:
        return dict(_load(path)[name])
    except KeyError as error:
        raise RuntimeError(f"Invalid configuration: {path.name}: [{name}] is missing") from error


def interface_config(name: str) -> dict[str, Any]:
    """Return the settings of one interface."""
    return _section(INTERFACE_PATH, name)


def equipment_config(name: str) -> dict[str, str]:
    """Return the name and the USB ID of one equipment."""
    entry = _section(EQUIPMENTS_PATH, name)
    usb_id = str(entry.get("usb_id", "")).lower()
    if not entry.get("name") or not re.fullmatch(r"[0-9a-f]{4}:[0-9a-f]{4}", usb_id):
        raise RuntimeError(f"{EQUIPMENTS_PATH.name}: [{name}] needs a name and a usb_id such as 0403:6010")
    return {"name": str(entry["name"]), "usb_id": usb_id}


def equipment_usb_numbers(name: str) -> tuple[int, int]:
    """Return the vendor and the product number of one equipment."""
    vendor, product = equipment_config(name)["usb_id"].split(":")
    return int(vendor, 16), int(product, 16)


def equipment_status() -> dict[str, dict[str, Any]]:
    """Return every equipment in the file and how many of it are connected now."""
    found = [usb_id for usb_id, _ in connected_devices()]
    configured = {name: equipment_config(name) for name in _load(EQUIPMENTS_PATH)}
    return {name: {**entry, "connected": found.count(entry["usb_id"])} for name, entry in configured.items()}


if __name__ == "__main__":
    for name, entry in equipment_status().items():
        print(f"{name}: {entry['name']} ({entry['usb_id']}), connected: {entry['connected']}")
