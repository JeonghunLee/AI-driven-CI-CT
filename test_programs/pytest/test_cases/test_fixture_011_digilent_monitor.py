import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_011_digilent import Fixture011, fixture_011


@pytest.mark.ct(
    test_id="CT-DIGILENT-001",
    category="functional",
    fixture_id="FIXTURE-011",
    fixture_mode="mock",
    description="Read the USB supply and temperature of the Digilent device",
    test_prompt="",
)
def test_digilent_monitor(fixture_011: Fixture011, ct_result: CTResultRecorder) -> None:
    values = fixture_011.digilent.monitor()
    ct_result.metrics.update(values)
    ct_result.statistics.update({"device": fixture_011.digilent.device_name})
    assert 4.4 <= values["usb_voltage"] <= 5.5
    assert 0 < values["temperature"] < 80
