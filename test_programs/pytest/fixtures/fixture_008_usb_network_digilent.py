from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_envs.tools.configuration.devices import interface_config
from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.digilent.mock import MockDigilentController
from test_programs.pytest.test_interfaces.network.mock import MockNetworkInterface
from test_programs.pytest.test_interfaces.usb.mock import MockUSBInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-008",
    "interfaces": ["USB", "Network"],
    "equipments": ["Digilent"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": False},
    },
}


@dataclass(frozen=True)
class Fixture008:
    usb: MockUSBInterface
    network: MockNetworkInterface
    digilent: MockDigilentController
    mode: str


@pytest.fixture
def fixture_008(request: pytest.FixtureRequest) -> Iterator[Fixture008]:
    mode = effective_fixture_mode(request)
    usb = MockUSBInterface(**interface_config("usb"))
    network = MockNetworkInterface(**interface_config("network"))
    digilent = MockDigilentController(usb)
    with connected(usb, network, digilent):
        yield Fixture008(usb=usb, network=network, digilent=digilent, mode=mode)
