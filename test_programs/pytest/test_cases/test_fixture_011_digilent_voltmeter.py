import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_011_digilent import Fixture011, fixture_011


@pytest.mark.ct(
    test_id="CT-DIGILENT-007",
    category="functional",
    fixture_id="FIXTURE-011",
    fixture_mode="mock",
    description="Measure DC, AC RMS, and true RMS of a known signal with the voltmeter",
    test_prompt="",
)
def test_digilent_voltmeter(fixture_011: Fixture011, ct_result: CTResultRecorder) -> None:
    fixture_011.digilent.start_wave(frequency=1_000, amplitude=1.0, offset=0.5)
    voltage = fixture_011.digilent.capture_scope(samples=8_000).voltage(0)
    ct_result.metrics.update({"dc_v": voltage.dc, "ac_rms_v": voltage.ac_rms, "true_rms_v": voltage.true_rms})
    ct_result.statistics.update({"wiring": "W1 to 1+, GND to 1-"})
    assert voltage.dc == pytest.approx(0.5, abs=0.05)
    assert voltage.ac_rms == pytest.approx(0.7071, rel=0.05)
    assert voltage.true_rms == pytest.approx(0.866, rel=0.05)
