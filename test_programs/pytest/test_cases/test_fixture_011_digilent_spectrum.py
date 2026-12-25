import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_011_digilent import Fixture011, fixture_011


@pytest.mark.ct(
    test_id="CT-DIGILENT-008",
    category="functional",
    fixture_id="FIXTURE-011",
    fixture_mode="mock",
    description="Check the level and distortion of a sine wave with the spectrum analyzer",
    test_prompt="",
)
def test_digilent_spectrum(fixture_011: Fixture011, ct_result: CTResultRecorder) -> None:
    fixture_011.digilent.start_wave(frequency=1_000, amplitude=1.0)
    capture = fixture_011.digilent.capture_scope()
    level = capture.level(0, 1_000)
    ct_result.metrics["level_v"] = level
    ct_result.statistics.update({"wiring": "W1 to 1+, GND to 1-"})
    assert level == pytest.approx(1.0, rel=0.1)
    distortion = capture.distortion(0, 1_000)
    ct_result.metrics["distortion"] = distortion
    assert distortion < 0.02
