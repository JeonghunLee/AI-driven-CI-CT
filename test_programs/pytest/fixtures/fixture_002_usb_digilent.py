from dataclasses import dataclass
from collections.abc import Iterator

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.test_equipments.digilent.mock import MockDigilentController
from test_programs.pytest.test_interfaces.usb.mock import MockUSBInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-002",
    "interfaces": ["USB"],
    "equipments": ["Digilent"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": True},
    },
}


@dataclass(frozen=True)
class Fixture002:
    usb: MockUSBInterface
    digilent: MockDigilentController
    mode: str


@pytest.fixture
def fixture_002(request: pytest.FixtureRequest) -> Iterator[Fixture002]:
    mode = effective_fixture_mode(request)
    if mode == "hil":
        pytest.fail(
            "FIXTURE-002 HIL implementation is required in fixture_002_usb_digilent.py",
            pytrace=False,
        )
    usb = MockUSBInterface(**interface_config("usb"))
    digilent = MockDigilentController(usb)
    usb.connect()
    digilent.connect()
    try:
        yield Fixture002(usb=usb, digilent=digilent, mode=mode)
    finally:
        digilent.disconnect()
        usb.disconnect()
