import pytest

from test_programs.pytest.conftest import CTResultRecorder
from test_programs.pytest.fixtures.fixture_012_ftdi import Fixture012, fixture_012


@pytest.mark.ct(
    test_id="CT-FTDI-012",
    category="functional",
    fixture_id="FIXTURE-012",
    fixture_mode="mock",
    description="Drive the 16 GPIO pins of each channel and read them back",
    test_prompt="",
)
def test_ftdi_gpio(fixture_012: Fixture012, ct_result: CTResultRecorder) -> None:
    ftdi = fixture_012.ftdi
    values = [1 << pin for pin in range(16)] + [0x0000, 0xFFFF, 0x5555, 0xAAAA]
    for channel in ftdi.channels:
        with ct_result.sub_test(channel), ftdi.gpio(channel) as gpio:
            for value in values:
                gpio.write(value)
                levels = gpio.read()
                assert levels == value, f"0x{levels:04X} instead of 0x{value:04X}"
    ct_result.metrics.update({"pins_per_channel": 16, "values": len(values)})
