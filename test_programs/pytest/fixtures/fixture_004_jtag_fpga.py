from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.fpga.mock import MockFPGAController
from test_programs.pytest.test_interfaces.jtag.mock import MockJTAGInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-004",
    "interfaces": ["JTAG"],
    "equipments": ["FPGA"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": False},
    },
}


@dataclass(frozen=True)
class Fixture004:
    jtag: MockJTAGInterface
    fpga: MockFPGAController
    mode: str


@pytest.fixture
def fixture_004(request: pytest.FixtureRequest) -> Iterator[Fixture004]:
    mode = effective_fixture_mode(request)
    jtag = MockJTAGInterface()
    fpga = MockFPGAController()
    with connected(jtag, fpga):
        yield Fixture004(jtag=jtag, fpga=fpga, mode=mode)
