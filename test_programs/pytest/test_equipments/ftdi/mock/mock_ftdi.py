from __future__ import annotations


class MockFTDIController:
    def __init__(self) -> None:
        self.connected = False
        self.channels: tuple[str, ...] = ()

    def connect(self) -> None:
        self.channels = ("Mock A", "Mock B")
        self.connected = True

    def disconnect(self) -> None:
        self.channels = ()
        self.connected = False

    def loopback(self, channel: str, data: bytes) -> bytes:
        if channel not in self.channels:
            raise RuntimeError(f"FTDI channel is not connected: {channel}")
        return bytes(data)
