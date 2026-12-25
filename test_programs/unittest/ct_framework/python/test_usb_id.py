import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from test_envs.tools.configuration import devices, usb_devices
from test_programs.pytest.test_interfaces.network import MockNetworkInterface
from test_programs.pytest.test_interfaces.uart import MockUARTInterface
from test_programs.pytest.test_interfaces.usb import MockUSBInterface

ROOT = Path("test_programs/.tmp/ct_framework/usb_id")


class UsbIdTests(unittest.TestCase):
    def setUp(self) -> None:
        shutil.rmtree(ROOT, ignore_errors=True)
        ROOT.mkdir(parents=True)

    def test_equipment_configuration(self) -> None:
        self.assertEqual(
            devices.equipment_config("digilent"), {"name": "Analog Discovery 2", "usb_id": "0403:6014"}
        )
        self.assertEqual(devices.equipment_usb_numbers("ft2232"), (0x0403, 0x6010))

    def test_interface_configuration_fits_the_interfaces(self) -> None:
        self.assertEqual(MockUARTInterface(**devices.interface_config("uart")).baudrate, 921_600)
        self.assertEqual(MockUSBInterface(**devices.interface_config("usb")).max_packet_size, 64)
        self.assertEqual(MockNetworkInterface(**devices.interface_config("network")).port, 9000)

    def test_wrong_configuration_is_rejected(self) -> None:
        path = ROOT / "test_equipments.toml"
        path.write_text('[ft2232]\nname = "FT2232H"\nusb_id = "6010"\n', encoding="utf-8")
        with patch.object(devices, "EQUIPMENTS_PATH", path):
            with self.assertRaisesRegex(RuntimeError, "such as 0403:6010"):
                devices.equipment_config("ft2232")
            with self.assertRaisesRegex(RuntimeError, "digilent"):
                devices.equipment_config("digilent")

    def test_linux_device_is_found_by_its_serial_number(self) -> None:
        device = ROOT / "1-2"
        device.mkdir()
        for name, value in (("serial", "ABC123"), ("idVendor", "0403"), ("idProduct", "6014")):
            (device / name).write_text(f"{value}\n", encoding="utf-8")
        with patch.object(usb_devices, "_LINUX_DEVICES", ROOT), patch.object(usb_devices.sys, "platform", "linux"):
            self.assertEqual(usb_devices.usb_id_of("abc123"), "0403:6014")
            self.assertEqual(usb_devices.usb_id_of("other"), "")
            self.assertEqual(devices.equipment_status()["digilent"]["connected"], 1)
            self.assertEqual(devices.equipment_status()["ft2232"]["connected"], 0)


class EquipmentBoardTests(unittest.TestCase):
    def test_board_and_its_input_only_pins(self) -> None:
        entry = {"name": "FT2232H", "usb_id": "0403:6010", "board": "ESP-Prog", "input_only_pins": {"ADBUS2": "TDO"}}
        with patch("test_envs.tools.configuration.devices._section", return_value=entry):
            self.assertEqual(devices.equipment_board("ft2232"), ("ESP-Prog", {"ADBUS2": "TDO"}))
            self.assertEqual(devices.equipment_label("ft2232"), "FT2232H (ESP-Prog)")

    def test_general_board_uses_every_pin(self) -> None:
        entry = {"name": "FT2232H", "usb_id": "0403:6010"}
        with patch("test_envs.tools.configuration.devices._section", return_value=entry):
            self.assertEqual(devices.equipment_board("ft2232"), ("", {}))
            self.assertEqual(devices.equipment_label("ft2232"), "FT2232H")

    def test_pin_names_are_checked(self) -> None:
        with patch(
            "test_envs.tools.configuration.devices._section", return_value={"input_only_pins": {"ADBUS9": "wrong"}}
        ), self.assertRaisesRegex(RuntimeError, "ADBUS9"):
            devices.equipment_board("ft2232")


if __name__ == "__main__":
    unittest.main()
