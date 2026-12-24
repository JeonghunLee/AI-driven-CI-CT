# Test Interface

<br/>

!!! abstract "Test Interface"
    A test interface exchanges commands and data with the **device under test (DUT)**.
    The fixture supplies the transport so the test can follow the same communication contract across `mock` and `hil`.

```mermaid
flowchart LR
    TEST["**Test case**"] --> FIX["fixture_NNN"]
    FIX --> IF["**Test Interface** <br/> UART · USB · Network · JTAG"]
    IF <-->|write / read| DUT["DUT <br/> or mock loopback"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TEST entry
    class DUT result
    class IF focus
```

## Common contract

<br/>

`TestInterface` in `test_programs/pytest/test_interfaces/base.py` defines the connection and I/O methods.

| Method | Behavior |
| --- | --- |
| `connect()` / `disconnect()` | Open or close a communication session. |
| `write(data)` | Send bytes and return the number written. |
| `read(size=-1)` | Read response bytes. |
| `execute(command)` | Encode a command as bytes, send it, and read the response once. |

!!! tip "Connection lifecycle"
    A `with` block can manage an individual connection.
    When a test needs multiple interfaces and instruments, the fixture manages their setup and cleanup.
    [Fixtures](fixtures.md)

## Available interfaces

<br/>

| Interface | Mock behavior | Example |
| --- | --- | --- |
| UART | Records transmissions and provides loopback responses. | Timing probe in `CT-UART-001` |
| USB | Records transfers using the endpoint and packet size. | USB loopback in `CT-USB-001` |
| Network | Exchanges packets with address, port, and latency data in memory. | Packet loopback in `CT-NETWORK-001` |
| JTAG | Tracks connection state and transferred data in memory. | Extension fixture paired with an FPGA |

Each interface keeps `mock/` and `hil/` implementations under `test_programs/pytest/test_interfaces/<interface>/`.

!!! warning "HIL transport"
    `HILTransportInterface` delegates connection, reads, and writes to the supplied handlers.
    Reading or writing before the transport connects raises an error.
    Physical adapters require handlers that match the test environment.
    [Mock / QEMU / HIL](../architecture/mock-qemu-hil.md)
