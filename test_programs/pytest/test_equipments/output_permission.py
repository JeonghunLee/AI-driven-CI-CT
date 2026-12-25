"""Permission for equipment functions that drive a pin or a supply."""

import os


def require_output_permission(function: str) -> None:
    if os.getenv("EQUIPMENT_OUTPUT_ALLOW", "").strip().lower() != "true":
        raise PermissionError(f"{function} drives the equipment pins. Check the wiring, then set EQUIPMENT_OUTPUT_ALLOW=true")
