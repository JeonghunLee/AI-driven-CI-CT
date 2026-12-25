from dataclasses import dataclass
from collections.abc import Iterator

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-001",
    "interfaces": ["UART"],
    "equipments": ["Saleae"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": True},
    },
}


@dataclass(frozen=True)
class Fixture001:
    uart: MockUARTInterface
    saleae: MockSaleaeController
    mode: str


@pytest.fixture
def fixture_001(request: pytest.FixtureRequest) -> Iterator[Fixture001]:
    mode = effective_fixture_mode(request)
    if mode == "hil":
        pytest.fail(
            "FIXTURE-001 HIL implementation is required in fixture_001_uart_saleae.py",
            pytrace=False,
        )
    uart = MockUARTInterface(**interface_config("uart"))
    saleae = MockSaleaeController(uart)
    uart.connect()
    saleae.connect()
    try:
        yield Fixture001(uart=uart, saleae=saleae, mode=mode)
    finally:
        saleae.disconnect()
        uart.disconnect()
