import unittest
from unittest.mock import Mock, patch

from test_programs.pytest.test_equipments.digilent.hil import HILWaveFormsController


class OutputPermissionTests(unittest.TestCase):
    def test_outputs_need_permission_before_any_device_call(self) -> None:
        for name, arguments in (
            ("start_wave", (1000, 1.0)), ("start_patterns", ({0: 1000},)), ("start_supply", (3.3,)),
            ("uart_loopback", (b"data", 9600, 1, 2)), ("measure_impedance", (1000, 1000)),
            ("start_wave_pair", (1000, 1.0, 90)), ("start_supply", (-3.3,)),
            ("spi_loopback", (b"data", 1e6, 3, 4, 1, 2)), ("i2c_scan", (1e5, 5, 6)),
        ):
            controller = HILWaveFormsController()
            controller._library = Mock()
            with self.subTest(name), patch.dict("os.environ", {"EQUIPMENT_OUTPUT_ALLOW": ""}):
                with self.assertRaisesRegex(PermissionError, "EQUIPMENT_OUTPUT_ALLOW=true"):
                    getattr(controller, name)(*arguments)
            self.assertEqual(controller._library.mock_calls, [])
