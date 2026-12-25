import unittest

from test_programs.pytest.test_equipments.ftdi.hil.hil_ftdi import mpsse_loopback
from test_programs.pytest.test_equipments.ftdi.hil.hil_ftdi_linux import LinuxChannel


class FakeDevice:
    """Answer like an FT2232H: split the data into 512-byte packets with two status bytes."""

    def __init__(self, mpsse: bool = True) -> None:
        self.mpsse = mpsse
        self.pending = b""
        self.controls: list[tuple[int, int, int]] = []

    def ctrl_transfer(self, kind, request, value, index, data, timeout) -> None:
        self.controls.append((request, value, index))

    def write(self, endpoint: int, data: bytes, timeout: int) -> int:
        if data == b"\xaa" and self.mpsse:
            self.pending += b"\xfa\xaa"
        elif data[0] == 0x39:
            self.pending += data[3:-1]
        return len(data)

    def read(self, endpoint: int, size: int, timeout: int) -> bytes:
        packet, self.pending = self.pending[: size - 2], self.pending[size - 2 :]
        return b"\x32\x60" + packet


class FTDILoopbackTests(unittest.TestCase):
    def test_status_bytes_are_removed_from_every_packet(self) -> None:
        device = FakeDevice()
        data = bytes(range(256)) * 4
        self.assertEqual(mpsse_loopback(LinuxChannel(device, 1), data), data)
        # Reset, then MPSSE mode with an all-input mask on channel B.
        self.assertEqual(device.controls, [(0x0B, 0x0000, 2), (0x0B, 0x0200, 2)])

    def test_missing_mpsse_answer_is_an_error(self) -> None:
        with self.assertRaisesRegex(RuntimeError, "did not answer"):
            mpsse_loopback(LinuxChannel(FakeDevice(mpsse=False), 0), b"data")
