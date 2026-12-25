# Fixtures

<br/>

!!! abstract "Fixtures"
    A fixture combines several parts into **one ready-to-use test set**: the communication interfaces, the instruments, and the mode.
    The test asks for one fixture and receives every part already created, wired together, and connected.
    [Test Interface](test-interface.md) · [Test Equipment](test-equipment.md)

```mermaid
flowchart LR
    IF["**Interface** <br/> UART, USB, Network <br/> Talks to the DUT"] --> FIX
    EQ["**Equipment** <br/> Saleae, Digilent <br/> Measures the signal"] --> FIX
    MODE["**Mode** <br/> mock or hil"] --> FIX
    FIX["**Fixture** <br/> One test set"] --> TEST["Test case <br/> Uses the set"]
    TEST --> REC["Result <br/> metrics, statistics"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class IF,EQ,MODE entry
    class TEST,REC result
    class FIX focus
```

## What a fixture combines

<br/>

| Part | Answers | Number in one fixture | Example |
| --- | --- | --- | --- |
| Interface | How does the test talk to the DUT? | None, one, or several | `uart` |
| Equipment | What measures or controls the DUT? | None, one, or several | `saleae` |
| Mode | Simulated or real parts? | One | `mock` |

The test receives all parts in one object, so it needs only one argument:

```python
def test_uart_timing(fixture_001: Fixture001, ct_result: CTResultRecorder) -> None:
    uart = fixture_001.uart        # interface
    saleae = fixture_001.saleae    # equipment
    uart.write(b"CI/CT timing probe")
    measurement = saleae.measure_uart()
```

!!! info "Why not create the parts in the test?"
    The test keeps only the scenario and the checks.
    Setup, wiring, and cleanup stay in one place, and other tests can reuse the same set.

## How the parts are combined

<br/>

`FIXTURE-001` combines a UART interface and a Saleae analyzer. The analyzer receives the UART object, so it measures the same traffic that the test sends.

```mermaid
flowchart LR
    subgraph Set["fixture_001"]
        UART["uart <br/> MockUARTInterface"] -->|passed to| SAL["saleae <br/> MockSaleaeController"]
    end
    TEST["**CT-UART-001**"] -->|write, read| UART
    TEST -->|measure_uart| SAL
    UART --> MET["Loopback check"]
    SAL --> STAT["**Baud rate, jitter**"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TEST entry
    class UART,SAL,MET result
    class STAT focus
    style Set fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
```

The fixture runs these steps around the test:

| Step | Code in `fixture_001` | Purpose |
| --- | --- | --- |
| Select | `effective_fixture_mode(request)` | Decide `mock` or `hil` |
| Create | `uart = MockUARTInterface()` | Create the interface |
| **Combine** | `saleae = MockSaleaeController(uart)` | Give the interface to the instrument |
| Connect | `uart.connect()`, then `saleae.connect()` | Interface first, instrument second |
| Hand over | `yield Fixture001(uart=uart, saleae=saleae, mode=mode)` | The test runs here |
| Clean up | `saleae.disconnect()`, then `uart.disconnect()` | Reverse order, even when the test fails |

??? example "Source: fixture_001_uart_saleae.py"

    ```python
    from dataclasses import dataclass
    from collections.abc import Iterator

    import pytest

    from test_programs.pytest.conftest import effective_fixture_mode
    from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
    from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface

    FIXTURE_META = {
        "fixture_id": "FIXTURE-001",
        "interfaces": ["UART"],
        "equipments": ["Saleae"],
        "modes": {
            "mock": {"enabled": True},
            "hil": {"enabled": True},
        },
    }


    @dataclass(frozen=True)
    class Fixture001:
        uart: MockUARTInterface
        saleae: MockSaleaeController
        mode: str


    @pytest.fixture
    def fixture_001(request: pytest.FixtureRequest) -> Iterator[Fixture001]:
        mode = effective_fixture_mode(request)
        if mode == "hil":
            pytest.fail(
                "FIXTURE-001 HIL implementation is required in fixture_001_uart_saleae.py",
                pytrace=False,
            )
        uart = MockUARTInterface()
        saleae = MockSaleaeController(uart)
        uart.connect()
        saleae.connect()
        try:
            yield Fixture001(uart=uart, saleae=saleae, mode=mode)
        finally:
            saleae.disconnect()
            uart.disconnect()
    ```

## Test and fixture mapping

<br/>

`test_fixture_001_uart_timing.py` declares `fixture_id="FIXTURE-001"` in its CT marker and accepts `fixture_001` as a function argument.

!!! warning "Numbers must agree"
    During collection, `test_programs/pytest/conftest.py` verifies that the fixture number agrees across the filename, marker, and argument name.

| Fixture | Combined parts | Objects in the set | Test | What the set checks |
| --- | --- | --- | --- | --- |
| `FIXTURE-001` | UART + Saleae | `uart`, `saleae`, `mode` | `CT-UART-001` | Loopback data, baud rate error, jitter |
| `FIXTURE-002` | USB + Digilent | `usb`, `digilent`, `mode` | `CT-USB-001` | 256-byte loopback, packet count, bus voltage |
| `FIXTURE-003` | Network only | `network`, `mode` | `CT-NETWORK-001` | Packet loopback, latency |

These three tests default to `mock`.

!!! note "Extension fixtures"
    `FIXTURE-004` supplies mock JTAG and FPGA components. `FIXTURE-005` checks HIL enablement.
    Both extension fixtures are currently unassigned to CT cases.
    `FIXTURE-004` does not combine its parts yet: `jtag` and `fpga` are two separate fixtures.

## Combine more parts

<br/>

**One fixture may hold several interfaces and several instruments.** `interfaces` and `equipments` in `FIXTURE_META` are lists, and the result records every name in them.

| Combination | `interfaces` | `equipments` | Status |
| --- | --- | --- | --- |
| One interface | `["Network"]` | `[]` | `FIXTURE-003` |
| One interface, one instrument | `["UART"]` | `["Saleae"]` | `FIXTURE-001` |
| One interface, several instruments | `["UART"]` | `["Saleae", "Digilent"]` | Allowed, not used yet |
| Several interfaces, one instrument | `["UART", "USB"]` | `["Saleae"]` | Allowed, not used yet |
| **Several interfaces, several instruments** | `["UART", "USB"]` | `["Saleae", "Digilent"]` | Allowed, example below |

!!! warning "The mode applies to the whole fixture"
    All parts run in `mock` or all parts run in `hil`. One fixture cannot mix the two.

The example checks two links of one DUT in the same test: UART with Saleae, and USB with Digilent.

```mermaid
flowchart LR
    subgraph Set["fixture_010"]
        UART["uart"] --> SAL["saleae"]
        USB["usb"] --> DIG["digilent"]
    end
    TEST["**One test case**"] --> UART
    TEST --> USB
    SAL --> REC["**One result**"]
    DIG --> REC

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TEST entry
    class UART,USB,SAL,DIG result
    class REC focus
    style Set fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
```

!!! note "Example only"
    `FIXTURE-010` is not in the repository. Use the next free number for a real fixture.

```python
from collections.abc import Iterator
from contextlib import ExitStack
from dataclasses import dataclass

import pytest

from test_programs.pytest.conftest import effective_fixture_mode
from test_programs.pytest.test_equipments.digilent.mock import MockDigilentController
from test_programs.pytest.test_equipments.saleae.mock import MockSaleaeController
from test_programs.pytest.test_interfaces.uart.mock import MockUARTInterface
from test_programs.pytest.test_interfaces.usb.mock import MockUSBInterface

FIXTURE_META = {
    "fixture_id": "FIXTURE-010",
    "interfaces": ["UART", "USB"],
    "equipments": ["Saleae", "Digilent"],
    "modes": {"mock": {"enabled": True}, "hil": {"enabled": False}},
}


@dataclass(frozen=True)
class Fixture010:
    uart: MockUARTInterface
    usb: MockUSBInterface
    saleae: MockSaleaeController
    digilent: MockDigilentController
    mode: str


@pytest.fixture
def fixture_010(request: pytest.FixtureRequest) -> Iterator[Fixture010]:
    mode = effective_fixture_mode(request)
    uart, usb = MockUARTInterface(), MockUSBInterface()
    saleae, digilent = MockSaleaeController(uart), MockDigilentController(usb)
    with ExitStack() as stack:
        for part in (uart, usb, saleae, digilent):
            part.connect()
            stack.callback(part.disconnect)
        yield Fixture010(uart=uart, usb=usb, saleae=saleae, digilent=digilent, mode=mode)
```

| Rule | Reason |
| --- | --- |
| List every part in `FIXTURE_META` | The result JSON and the report take the interface and equipment names from it |
| Connect interfaces before instruments | The instrument measures the traffic of the interface |
| Register each cleanup right after `connect()` | If a later part fails to connect, `ExitStack` still releases the earlier parts in reverse order |
| Create a new fixture for a new combination | Tests that use the existing set do not change |

## Mode selection

<br/>

`FIXTURE_META` in `test_programs/pytest/fixtures/fixture_*.py` declares the fixture ID, interfaces, instruments, and supported modes.

| `--fixture-mode` | Effect |
| --- | --- |
| `marker` | Uses the test's declared default |
| `mock` | Overrides the default with the mock implementation |
| `hil` | Overrides the default with the hardware implementation |

!!! warning "HIL is not wired yet"
    The `hil` branches of the three registered CT cases raise an error until the individual hardware connections are implemented.
    Run physical bench tests through `--hil` in the tiered pipeline.
    [Mock / QEMU / HIL](../architecture/mock-qemu-hil.md)

```bash
python -m pytest test_programs/pytest/test_cases --test-id CT-UART-001 --fixture-mode=mock -m ct
```

See [Pytest](../pytest_framework.md) for marker rules and the [Extension Guide](../developer-guide/extension-guide.md) to add a fixture or test.
