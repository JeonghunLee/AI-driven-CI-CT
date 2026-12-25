from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.digilent.mock import MockDigilentController
from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface
from test_programs.pytest.test_interfaces.usb.mock import MockUSBInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-007",
    "interfaces": ["UART", "USB"],
    "equipments": ["Saleae", "Digilent"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": False},
    },
}


@dataclass(frozen=True)
class Fixture007:
    uart: MockUARTInterface
    usb: MockUSBInterface
    saleae: MockSaleaeController
    digilent: MockDigilentController
    mode: str


@pytest.fixture
def fixture_007(request: pytest.FixtureRequest) -> Iterator[Fixture007]:
    mode = effective_fixture_mode(request)
    uart = MockUARTInterface(**interface_config("uart"))
    usb = MockUSBInterface(**interface_config("usb"))
    saleae = MockSaleaeController(uart)
    digilent = MockDigilentController(usb)
    with connected(uart, usb, saleae, digilent):
        yield Fixture007(uart=uart, usb=usb, saleae=saleae, digilent=digilent, mode=mode)
