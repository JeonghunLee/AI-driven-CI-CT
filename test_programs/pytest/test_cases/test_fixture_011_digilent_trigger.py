import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_011_digilent import Fixture011, fixture_011


@pytest.mark.ct(
    test_id="CT-DIGILENT-009",
    category="timing",
    fixture_id="FIXTURE-011",
    fixture_mode="mock",
    description="Start the oscilloscope capture on a rising edge at 0.5 V",
    test_prompt="",
)
def test_digilent_trigger(fixture_011: Fixture011, ct_result: CTResultRecorder) -> None:
    fixture_011.digilent.start_wave(frequency=1_000, amplitude=1.0)
    samples = fixture_011.digilent.capture_scope(trigger_level=0.5).channels[0]
    middle = len(samples) // 2
    slope = samples[middle + 20] - samples[middle - 20]
    ct_result.metrics.update({"trigger_v": samples[middle], "slope_v": slope})
    ct_result.statistics.update({"wiring": "W1 to 1+, GND to 1-"})
    assert samples[middle] == pytest.approx(0.5, abs=0.05)
    assert slope > 0
