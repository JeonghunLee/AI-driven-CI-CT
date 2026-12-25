from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.fpga.mock import MockFPGAController
from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-009",
    "interfaces": ["UART"],
    "equipments": ["FPGA", "Saleae"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": False},
    },
}


@dataclass(frozen=True)
class Fixture009:
    uart: MockUARTInterface
    fpga: MockFPGAController
    saleae: MockSaleaeController
    mode: str


@pytest.fixture
def fixture_009(request: pytest.FixtureRequest) -> Iterator[Fixture009]:
    mode = effective_fixture_mode(request)
    uart = MockUARTInterface(**interface_config("uart"))
    fpga = MockFPGAController()
    saleae = MockSaleaeController(uart)
    with connected(uart, fpga, saleae):
        yield Fixture009(uart=uart, fpga=fpga, saleae=saleae, mode=mode)
