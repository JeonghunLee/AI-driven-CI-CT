# Fixtures

<br/>

!!! abstract "Fixtures"
    Fixtures combine the communication **interfaces** and **instruments** required by a test.
    They pass connected objects to the test and release the resources when the test finishes.
    The test exchanges data through those objects, checks the results, and records its evidence.
    [Test Interface](test-interface.md) · [Test Equipment](test-equipment.md)

```mermaid
flowchart LR
    TEST["**test_fixture_001_uart_timing.py** <br/> fixture_id=FIXTURE-001"] -->|requests| FIX["**fixture_001** <br/> FIXTURE_META"]
    FIX -->|connect| IF["UART interface"]
    FIX -->|connect| EQ["Saleae equipment"]
    IF --> RUN["Test runs <br/> and records evidence"]
    EQ --> RUN
    RUN -->|finally| CLEAN["**disconnect** <br/> resources"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TEST entry
    class IF,EQ result
    class CLEAN focus
```

## Test and fixture mapping

<br/>

`test_fixture_001_uart_timing.py` declares `fixture_id="FIXTURE-001"` in its CT marker and accepts `fixture_001` as a function argument.


!!! warning "Numbers must agree"
    During collection, `test_programs/pytest/conftest.py` verifies that the fixture number agrees across the filename, marker, and argument name.

| Fixture | Interface and equipment | Test |
| --- | --- | --- |
| `FIXTURE-001` | UART + Saleae | `CT-UART-001` |
| `FIXTURE-002` | USB + Digilent | `CT-USB-001` |
| `FIXTURE-003` | Network | `CT-NETWORK-001` |

These three tests default to `mock`.

!!! note "Extension fixtures"
    `FIXTURE-004` supplies mock JTAG and FPGA components. `FIXTURE-005` checks HIL enablement.
    Both extension fixtures are currently unassigned to CT cases.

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
