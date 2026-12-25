from collections.abc import Iterator
from dataclasses import dataclass

import pytest

from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.fixtures.compose import connected
from test_programs.pytest.test_equipments.digilent.hil import HILWaveFormsController
from test_programs.pytest.test_equipments.digilent.mock import MockWaveFormsController

FIXTURE_META = {
    "fixture_id": "FIXTURE-011",
    "interfaces": [],
    "equipments": ["Digilent"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": True},
    },
}


@dataclass(frozen=True)
class Fixture011:
    digilent: MockWaveFormsController | HILWaveFormsController
    mode: str


@pytest.fixture
def fixture_011(request: pytest.FixtureRequest) -> Iterator[Fixture011]:
    mode = effective_fixture_mode(request)
    digilent = HILWaveFormsController() if mode == "hil" else MockWaveFormsController()
    with connected(digilent):
        yield Fixture011(digilent=digilent, mode=mode)
