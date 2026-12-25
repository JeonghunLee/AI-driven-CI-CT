import os
import unittest
from unittest.mock import patch

from test_programs.pytest.test_equipments.ftdi.buses import I2C, JTAG
from test_programs.pytest.test_equipments.ftdi.hil import HILFTDIController
from test_programs.pytest.test_equipments.ftdi.mock.mock_ftdi import MockMPSSEChannel
from test_programs.pytest.test_equipments.ftdi.mpsse import MPSSESession


class I2CMemory(MockMPSSEChannel):
    """An I2C device at 0x50 on the simulated pins. It answers a read with 0xA5, 0x3C."""

    def __init__(self) -> None:
        super().__init__()
        self.scl = self.sda = 1
        self.bits: list[int] = []
        self.active = self.reading = self.pull = False
        self.received = bytearray()
        self.send = [0xA5, 0x3C]

    def write(self, data: bytes) -> None:
        # Split pin commands so that the device sees every line change.
        if data[:1] != b"\x80" or len(data) < 90:
            super().write(data)
            return
        position = 0
        while position < len(data):
            size = 3 if data[position] == 0x80 else 1
            super().write(data[position : position + size])
            if size == 3:
                self.follow(1 - (data[position + 2] & 1), 1 - (data[position + 2] >> 1 & 1))
            position += size

    def follow(self, scl: int, sda: int) -> None:
        if self.scl and scl and sda != self.sda:
            self.active, self.bits, self.reading, self.pull = not sda, [], False, False
            self.received.clear() if self.active else None
        elif self.active and scl and not self.scl:
            self.bits.append(sda)
        elif self.active and self.scl and not scl:
            self.fall()
        self.scl, self.sda = scl, sda
        if self.pull:
            self._pins[0] &= ~2

    def fall(self) -> None:
        count = len(self.bits)
        self.pull = False
        if count == 8 and not self.reading:
            self.received.append(int("".join(map(str, self.bits)), 2))
            self.pull = self.received[0] >> 1 == 0x50
            self.active = self.pull
        elif count == 9:
            self.bits.clear()
            self.reading = self.received[0] == 0xA1
            count = 0
        if self.reading and count < 8:
            self.index = getattr(self, "index", -1) + (count == 0)
            self.pull = not self.send[self.index % 2] >> (7 - count) & 1


_NEXT = {  # TAP state: (next state for TMS 0, next state for TMS 1)
    "reset": ("idle", "reset"), "idle": ("idle", "select_dr"), "select_dr": ("capture", "select_ir"),
    "capture": ("shift", "exit1"), "shift": ("shift", "exit1"), "exit1": ("pause", "update"),
    "pause": ("pause", "exit2"), "exit2": ("shift", "update"), "update": ("idle", "select_dr"),
    "select_ir": ("reset", "reset"),
}


class JTAGDevice(MockMPSSEChannel):
    """A TAP with a 32-bit IDCODE register."""

    IDCODE = 0x13631093

    def __init__(self) -> None:
        super().__init__()
        self.state, self.register = "reset", 0

    def clock(self, tms: int, tdi: int) -> int:
        output = self.register & 1
        if self.state == "capture":
            self.register = self.IDCODE
            output = 1
        elif self.state == "shift":
            self.register = self.register >> 1 | tdi << 31
        self.state = _NEXT[self.state][tms]
        return output

    def write(self, data: bytes) -> None:
        position = 0
        while position < len(data):
            command = data[position]
            if command == 0x39:
                size = int.from_bytes(data[position + 1 : position + 3], "little") + 1
                for value in data[position + 3 : position + 3 + size]:
                    self._answer.append(sum(self.clock(0, value >> bit & 1) << bit for bit in range(8)))
                position += 3 + size
            elif command in {0x3B, 0x4B, 0x6B}:
                count, value = data[position + 1] + 1, data[position + 2]
                bits = [
                    self.clock(0, value >> bit & 1) if command == 0x3B else self.clock(value >> bit & 1, value >> 7)
                    for bit in range(count)
                ]
                if command != 0x4B:
                    self._answer.append(sum(level << (8 - count + bit) for bit, level in enumerate(bits)))
                position += 3
            else:
                size = {0x80: 3, 0x82: 3, 0x86: 3}.get(command, 1)
                super().write(data[position : position + size])
                position += size


class FTDIBusTests(unittest.TestCase):
    def test_i2c_finds_and_reads_a_device(self) -> None:
        device = I2CMemory()
        i2c = I2C(MPSSESession(device))
        self.assertEqual(i2c.scan(), [0x50])
        self.assertTrue(i2c.write(0x50, b"\x12\x34"))
        self.assertEqual(bytes(device.received), b"\xa0\x12\x34")
        self.assertEqual(i2c.read(0x50, 2), b"\xa5\x3c")
        with self.assertRaisesRegex(RuntimeError, "0x51"):
            i2c.read(0x51, 1)

    def test_jtag_reads_the_idcode_and_returns_to_idle(self) -> None:
        device = JTAGDevice()
        jtag = JTAG(MPSSESession(device))
        self.assertEqual(jtag.read_idcode(), JTAGDevice.IDCODE)
        self.assertEqual(device.state, "idle")

    def test_bus_functions_need_the_output_permission(self) -> None:
        ftdi = HILFTDIController()
        with patch.dict(os.environ, {"EQUIPMENT_OUTPUT_ALLOW": "false"}):
            for function in (ftdi.gpio, ftdi.i2c, ftdi.jtag):
                with self.assertRaises(PermissionError), function("A"):
                    pass
            with self.assertRaises(PermissionError), ftdi.spi("A", 1_000_000):
                pass
            with self.assertRaises(PermissionError):
                ftdi.uart_loopback("A", b"data", 9_600)


if __name__ == "__main__":
    unittest.main()
