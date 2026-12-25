import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from test_programs.pytest.test_equipments import usb_id

ROOT = Path("test_programs/.tmp/ct_framework/usb_id")


class UsbIdTests(unittest.TestCase):
    def setUp(self) -> None:
        shutil.rmtree(ROOT, ignore_errors=True)
        ROOT.mkdir(parents=True)

    def test_equipment_configuration(self) -> None:
        self.assertEqual(usb_id.configured("digilent"), {"name": "Analog Discovery 2", "usb_id": "0403:6014"})
        self.assertEqual(usb_id.configured_numbers("ftdi"), (0x0403, 0x6010))

    def test_wrong_configuration_is_rejected(self) -> None:
        path = ROOT / "equipment.toml"
        path.write_text('[ftdi]\nname = "FT2232H"\nusb_id = "6010"\n', encoding="utf-8")
        with patch.object(usb_id, "EQUIPMENT_CONFIG", path):
            with self.assertRaisesRegex(RuntimeError, "must look like"):
                usb_id.configured("ftdi")
            with self.assertRaisesRegex(RuntimeError, "digilent"):
                usb_id.configured("digilent")

    def test_linux_device_is_found_by_its_serial_number(self) -> None:
        device = ROOT / "1-2"
        device.mkdir()
        for name, value in (("serial", "ABC123"), ("idVendor", "0403"), ("idProduct", "6014")):
            (device / name).write_text(f"{value}\n", encoding="utf-8")
        with patch.object(usb_id, "_LINUX_DEVICES", ROOT), patch.object(usb_id.sys, "platform", "linux"):
            self.assertEqual(usb_id.usb_id_of("abc123"), "0403:6014")
            self.assertEqual(usb_id.usb_id_of("other"), "")


if __name__ == "__main__":
    unittest.main()
