import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_011_digilent import Fixture011, fixture_011


@pytest.mark.ct(
    test_id="CT-DIGILENT-015",
    category="functional",
    fixture_id="FIXTURE-011",
    fixture_mode="mock",
    description="Sweep W1 from 100 Hz to 100 kHz and check a flat response with the network analyzer",
    test_prompt="",
)
def test_digilent_network(fixture_011: Fixture011, ct_result: CTResultRecorder) -> None:
    ct_result.statistics.update({"wiring": "W1 to 1+ and 2+, GND to 1- and 2-"})
    for frequency in (100, 1_000, 10_000, 100_000):
        fixture_011.digilent.start_wave(frequency=frequency, amplitude=1.0)
        capture = fixture_011.digilent.capture_scope(samples=8_000, sample_rate=frequency * 500)
        level = capture.level(0, frequency)
        ct_result.metrics[f"level_{frequency}hz_v"] = level
        assert level == pytest.approx(1.0, rel=0.1)
        gain = capture.level(1, frequency) / level
        ct_result.metrics[f"gain_{frequency}hz"] = gain
        assert gain == pytest.approx(1.0, abs=0.05)
