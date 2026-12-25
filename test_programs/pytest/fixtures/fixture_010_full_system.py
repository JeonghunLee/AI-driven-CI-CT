from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.digilent.mock import MockDigilentController
from test_programs.pytest.test_equipments.fpga.mock import MockFPGAController
from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
from test_programs.pytest.test_interfaces.jtag.mock import MockJTAGInterface
from test_programs.pytest.test_interfaces.network.mock import MockNetworkInterface
from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface
from test_programs.pytest.test_interfaces.usb.mock import MockUSBInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-010",
    "interfaces": ["UART", "USB", "Network", "JTAG"],
    "equipments": ["FPGA", "Saleae", "Digilent"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": False},
    },
}


@dataclass(frozen=True)
class Fixture010:
    uart: MockUARTInterface
    usb: MockUSBInterface
    network: MockNetworkInterface
    jtag: MockJTAGInterface
    fpga: MockFPGAController
    saleae: MockSaleaeController
    digilent: MockDigilentController
    mode: str


@pytest.fixture
def fixture_010(request: pytest.FixtureRequest) -> Iterator[Fixture010]:
    mode = effective_fixture_mode(request)
    uart = MockUARTInterface(**interface_config("uart"))
    usb = MockUSBInterface(**interface_config("usb"))
    network = MockNetworkInterface(**interface_config("network"))
    jtag = MockJTAGInterface()
    fpga = MockFPGAController()
    saleae = MockSaleaeController(uart)
    digilent = MockDigilentController(usb)
    with connected(uart, usb, network, jtag, fpga, saleae, digilent):
        yield Fixture010(
            uart=uart,
            usb=usb,
            network=network,
            jtag=jtag,
            fpga=fpga,
            saleae=saleae,
            digilent=digilent,
            mode=mode,
        )
