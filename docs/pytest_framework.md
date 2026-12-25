# Pytest CT Framework

<br/>

!!! abstract "Pytest CT in this project"
    The pytest area runs continuous tests (CT) that combine a **test case**, a **fixture** composition,
    DUT **interfaces**, and optional measurement or control **equipment**.
    Every pytest CT execution resolves to one of two modes: **`mock`** or **`hil`**.
    Details: [Test Interface](test-framework/test-interface.md) · [Test Equipment](test-framework/test-equipment.md) · [Fixtures](test-framework/fixtures.md)

## Scope

<br/>

| Area | Current coverage |
|---|---|
| Communication | USB, JTAG, Network, and UART transport |
| Timing | UART baudrate error and jitter |
| Available tool implementations | USB, UART, JTAG, Network; FPGA, Saleae, Digilent |
| Result capture | Status, duration, configuration, metrics, statistics, source revision, logs |
| Runner | pytest only; unittest does not use the fixture-mode contract |

## Architecture

<br/>

```mermaid
flowchart TD
    A["**pytest CT** <br/> test case"] --> B["@pytest.mark.ct <br/> marker"]
    A --> C["**fixture_NNN**"]
    B --> D["Fixture mode selection <br/> mock or hil"]
    C --> E["Test interface"]
    C --> F["Test equipment"]
    E --> G["DUT <br/> or loopback"]
    F --> G
    A --> H["ct_result <br/> recorder"]
    D --> H
    H --> I["**Result JSON** <br/> and test log"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class A entry
    class C,H result
    class I focus
```

| Layer | Location | Responsibility |
|---|---|---|
| Test case | `test_programs/pytest/test_cases/` | Scenario, assertions, CT marker, metrics/statistics |
| Fixture composition | `test_programs/pytest/fixtures/` | Tool selection, connection lifecycle, supported modes |
| DUT interface | `test_programs/pytest/test_interfaces/` | `connect`, `disconnect`, `read`, `write`, `execute` |
| Test equipment | `test_programs/pytest/test_equipments/` | Measurement or DUT control |
| Framework hooks | `test_programs/pytest/conftest.py` | Registry, validation, selection, result/log generation |

## Repository Structure

<br/>

??? example "test_programs/"

    ```text
    test_programs/
    ├── pytest/                       # CT execution mode: mock or hil
    │   ├── test_cases/
    │   │   ├── test_fixture_001_uart_timing.py
    │   │   ├── test_fixture_002_usb_loopback.py
    │   │   ├── test_fixture_003_network_loopback.py
    │   │   ├── test_fixture_004_fpga_program.py
    │   │   ├── test_fixture_007_usb_uart_bridge.py
    │   │   ├── test_fixture_008_usb_network_gateway.py
    │   │   ├── test_fixture_009_fpga_console_timing.py
    │   │   ├── test_fixture_010_system_loopback.py
    │   │   ├── test_fixture_011_digilent_monitor.py
    │   │   ├── test_fixture_011_digilent_scope.py
    │   │   ├── test_fixture_011_digilent_logic.py
    │   │   ├── test_fixture_011_digilent_pattern.py
    │   │   ├── test_fixture_011_digilent_wavegen.py
    │   │   ├── test_fixture_011_digilent_supply.py
    │   │   ├── test_fixture_011_digilent_voltmeter.py
    │   │   ├── test_fixture_011_digilent_spectrum.py
    │   │   ├── test_fixture_011_digilent_trigger.py
    │   │   ├── test_fixture_011_digilent_uart.py
    │   │   ├── test_fixture_011_digilent_impedance.py
    │   │   ├── test_fixture_011_digilent_pattern_bus.py
    │   │   ├── test_fixture_011_digilent_shapes.py
    │   │   ├── test_fixture_011_digilent_two_channels.py
    │   │   ├── test_fixture_011_digilent_network.py
    │   │   ├── test_fixture_011_digilent_spi.py
    │   │   ├── test_fixture_011_digilent_i2c.py
    │   │   ├── test_fixture_011_digilent_negative_supply.py
    │   │   └── test_fixture_012_ftdi_loopback.py
    │   ├── fixtures/
    │   │   ├── fixture_001_uart_saleae.py
    │   │   ├── fixture_002_usb_digilent.py
    │   │   ├── fixture_003_network.py
    │   │   ├── fixture_004_jtag_fpga.py
    │   │   ├── fixture_005_full_hil.py
    │   │   ├── fixture_007_uart_usb_saleae_digilent.py
    │   │   ├── fixture_008_usb_network_digilent.py
    │   │   ├── fixture_009_uart_fpga_saleae.py
    │   │   ├── fixture_010_full_system.py
    │   │   ├── fixture_011_digilent.py
    │   │   ├── fixture_012_ftdi.py
    │   │   └── compose.py
    │   ├── test_equipments/
    │   │   ├── hil_base.py
    │   │   ├── fpga/{mock,hil}/
    │   │   ├── saleae/{mock,hil}/
    │   │   ├── digilent/{mock,hil}/
    │   │   └── ftdi/{mock,hil}/
    │   ├── test_interfaces/
    │   │   ├── base.py
    │   │   ├── hil_base.py
    │   │   ├── usb/{mock,hil}/
    │   │   ├── uart/{mock,hil}/
    │   │   ├── jtag/{mock,hil}/
    │   │   └── network/{mock,hil}/
    │   ├── config/
    │   │   ├── test_equipments.toml
    │   │   └── test_interface.toml
    │   └── conftest.py
    └── unittest/
        ├── ct_framework/
        │   └── python/
        ├── python/
        ├── c_cpp/
        ├── firmware/
        └── common/
    ```

## Identifiers and Test Cases

<br/>

| Identifier | Rule | Example |
|---|---|---|
| TEST ID | Unique, non-empty marker value without spaces | `CT-UART-001` |
| Fixture ID | Test filename number and fixture metadata must agree | `FIXTURE-001` |
| Fixture argument | Must use the same three-digit number | `fixture_001` |
| Execution ID | Generated for every result | `YYYYMMDD_HHMMSS_ffffff` |

<br/>

### Current executable CT mapping

<br/>

| Fixture | Composition | Test case | TEST ID | Category | Default mode |
|---|---|---|---|---|---|
| `FIXTURE-001` | UART + Saleae | `test_fixture_001_uart_timing.py` | `CT-UART-001` | `timing` | `mock` |
| `FIXTURE-002` | USB + Digilent | `test_fixture_002_usb_loopback.py` | `CT-USB-001` | `communication` | `mock` |
| `FIXTURE-003` | Network | `test_fixture_003_network_loopback.py` | `CT-NETWORK-001` | `communication` | `mock` |
| `FIXTURE-004` | JTAG + FPGA | `test_fixture_004_fpga_program.py` | `CT-FPGA-001` | `functional` | `mock` |
| `FIXTURE-007` | UART + USB + Saleae + Digilent | `test_fixture_007_usb_uart_bridge.py` | `CT-BRIDGE-001` | `communication` | `mock` |
| `FIXTURE-008` | USB + Network + Digilent | `test_fixture_008_usb_network_gateway.py` | `CT-GATEWAY-001` | `communication` | `mock` |
| `FIXTURE-009` | UART + FPGA + Saleae | `test_fixture_009_fpga_console_timing.py` | `CT-SOFTCORE-001` | `timing` | `mock` |
| `FIXTURE-010` | UART + USB + Network + JTAG + FPGA + Saleae + Digilent | `test_fixture_010_system_loopback.py` | `CT-SYSTEM-001` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_monitor.py` | `CT-DIGILENT-001` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_scope.py` | `CT-DIGILENT-002` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_logic.py` | `CT-DIGILENT-003` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_pattern.py` | `CT-DIGILENT-004` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_wavegen.py` | `CT-DIGILENT-005` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_supply.py` | `CT-DIGILENT-006` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_voltmeter.py` | `CT-DIGILENT-007` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_spectrum.py` | `CT-DIGILENT-008` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_trigger.py` | `CT-DIGILENT-009` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_uart.py` | `CT-DIGILENT-010` | `communication` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_impedance.py` | `CT-DIGILENT-011` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_pattern_bus.py` | `CT-DIGILENT-012` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_shapes.py` | `CT-DIGILENT-013` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_two_channels.py` | `CT-DIGILENT-014` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_network.py` | `CT-DIGILENT-015` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_spi.py` | `CT-DIGILENT-016` | `communication` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_i2c.py` | `CT-DIGILENT-017` | `communication` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_negative_supply.py` | `CT-DIGILENT-018` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_info.py` | `CT-DIGILENT-019` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_static_io.py` | `CT-DIGILENT-020` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_pwm.py` | `CT-DIGILENT-021` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_phase.py` | `CT-DIGILENT-022` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_fast_pattern.py` | `CT-DIGILENT-023` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_slow_pattern.py` | `CT-DIGILENT-024` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_logic_rates.py` | `CT-DIGILENT-025` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_logic_trigger.py` | `CT-DIGILENT-026` | `functional` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_scope_rates.py` | `CT-DIGILENT-027` | `timing` | `mock` |
| `FIXTURE-011` | Digilent | `test_fixture_011_digilent_scope_ranges.py` | `CT-DIGILENT-028` | `functional` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_loopback.py` | `CT-FTDI-001` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_engine.py` | `CT-FTDI-002` | `functional` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_sizes.py` | `CT-FTDI-003` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_patterns.py` | `CT-FTDI-004` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_bits.py` | `CT-FTDI-005` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_clock.py` | `CT-FTDI-006` | `timing` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_clock_range.py` | `CT-FTDI-007` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_throughput.py` | `CT-FTDI-008` | `timing` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_latency.py` | `CT-FTDI-009` | `timing` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_both_channels.py` | `CT-FTDI-010` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_reopen.py` | `CT-FTDI-011` | `functional` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_gpio.py` | `CT-FTDI-012` | `functional` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_spi.py` | `CT-FTDI-013` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_i2c.py` | `CT-FTDI-014` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_jtag.py` | `CT-FTDI-015` | `communication` | `mock` |
| `FIXTURE-012` | FTDI | `test_fixture_012_ftdi_uart.py` | `CT-FTDI-016` | `communication` | `mock` |

!!! note "Extension fixtures"
    `FIXTURE-005` is a registered HIL gate scaffold without a CT test case. `FIXTURE-006` is reserved for the planned Wireshark fixture.

<br/>

## CT Marker Contract

<br/>

```python
@pytest.mark.ct(
    test_id="CT-UART-001",
    category="timing",
    fixture_id="FIXTURE-001",
    fixture_mode="mock",
    test_prompt="",
)
```

| Field | Required | Owner | Purpose |
|---|---:|---|---|
| `test_id` | Yes | Test case | Unique TEST ID and `--test-id` selection |
| `category` | Yes | Test case | Result classification |
| `fixture_id` | Yes | Test case | Fixture metadata mapping |
| `fixture_mode` | Yes | Test case | Default `mock` or `hil` mode |
| `test_prompt` | No | Test case | Local LLM prompt override; an empty value uses the configured default |
| `wiring` | No | Test case | Wires that the `hil` mode needs; a group such as `CT-FTDI-*` leaves the test out |
| `description` | No | Test case | Result description; the function name is the fallback |

!!! warning "Collection validation"
    Collection checks every CT item before execution. An invalid contract raises a pytest collection/usage error.

    - Required marker fields exist.
    - `test_id` is a non-empty string and is not duplicated.
    - A file named `test_fixture_<NNN>_*.py` declares `fixture_id="FIXTURE-<NNN>"`.
    - The test function requests `fixture_<NNN>`.
    - The fixture ID exists in the registry.
    - `fixture_mode` is `mock` or `hil`, and that mode is enabled in `FIXTURE_META`.

<br/>

## Generated Test Catalog

<br/>

!!! info "Registration source"
    `test_programs.pytest.test_cases` Python files are the registration source.
    The catalog generator reads their `@pytest.mark.ct` decorators with Python AST; it does not import or execute the test modules.

```powershell
.\.venv\Scripts\python.exe -m test_envs.tools.test_catalog
```

<br/>

| Catalog item | Value |
|---|---|
| Generated file | `test_programs/pytest/test_cases/test_catalog.json` |
| Fields | `test_id`, `category`, `fixture_id`, `default_fixture_mode`, `test_prompt`, `test_path` |
| Validation | Required literal fields, supported default mode, and unique TEST ID |
| Synchronized consumers | VS Code Task picker, Pytest Issue Form, and GitHub `workflow_dispatch` picker |
| Runtime consumers | MCP, GitHub request parser, and GitHub reporter |

!!! tip "Commit the generated pickers"
    The generated static VS Code and GitHub YAML selections must be committed together with a new test case.
    Runtime consumers reload the catalog and automatically regenerate it when it is missing or older than a Python test case.

## Fixture Registry and Metadata

<br/>

`fixture_registry()` imports every `fixture_*.py` module in the fixtures package and reads its `FIXTURE_META` mapping.
Registry validation therefore applies even to fixture scaffolds that do not yet have test cases.

```python
FIXTURE_META = {
    "fixture_id": "FIXTURE-001",
    "interfaces": ["UART"],
    "equipments": ["Saleae"],
    "modes": {
        "mock": {"enabled": True},
        "hil": {"enabled": True},
    },
}
```

| Field | Validation |
|---|---|
| `fixture_id` | Unique, non-empty `str` |
| `interfaces` | `list[str]`; an empty list is allowed |
| `equipments` | `list[str]`; an empty list is allowed |
| `modes` | Mapping containing both `mock` and `hil` |
| `modes.<mode>.enabled` | `bool` |

### Registered fixture catalog

<br/>

| Fixture | Interfaces | Equipment | Mock declared | HIL declared | Current integration state |
|---|---|---|---:|---:|---|
| `FIXTURE-001` | UART | Saleae | Yes | Yes | Mock executable; HIL fixture explicitly fails |
| `FIXTURE-002` | USB | Digilent | Yes | Yes | Mock executable; HIL fixture explicitly fails |
| `FIXTURE-003` | Network | None | Yes | Yes | Mock executable; HIL fixture explicitly fails |
| `FIXTURE-004` | JTAG | FPGA | Yes | No | Mock executable |
| `FIXTURE-005` | None | None | No | Yes | `CICT_HIL=1` gate scaffold; no CT test case |
| `FIXTURE-007` | UART, USB | Saleae, Digilent | Yes | No | Mock executable |
| `FIXTURE-008` | USB, Network | Digilent | Yes | No | Mock executable |
| `FIXTURE-009` | UART | FPGA, Saleae | Yes | No | Mock executable |
| `FIXTURE-010` | UART, USB, Network, JTAG | FPGA, Saleae, Digilent | Yes | No | Mock executable |
| `FIXTURE-011` | None | Digilent | Yes | Yes | Mock and HIL executable |
| `FIXTURE-012` | None | FTDI | Yes | Yes | Mock and HIL executable |

!!! warning "`enabled: true` is not a hardware connection"
    `enabled: true` declares that a mode may be selected. It does not prove that the fixture has been wired to physical hardware.
    `FIXTURE-011` and `FIXTURE-012` check real equipment. No CT test case measures a real target yet.

<br/>

## Fixture-Based Test Case Composition

<br/>

A CT Test Case does not create hardware or communication objects directly. It requests one numbered fixture, and that fixture composes the required interfaces and equipment for the selected test topology.

<br/>

```mermaid
flowchart LR
    TC["**Test Case**"] --> MARK["@pytest.mark.ct <br/> TEST ID · Fixture ID <br/> default mock or hil"]
    TC --> FIX["**fixture_NNN** <br/> connect → yield → disconnect"]
    FIX --> IF["Interface <br/> DUT communication <br/> and data transfer"]
    FIX --> EQ["Equipment <br/> measurement, capture, <br/> or target control"]
    TC --> REC["**ct_result**"]
    IF -.-> MET["metrics <br/> interface and protocol"]
    EQ -.-> STAT["statistics <br/> equipment observations"]
    MET --> REC
    STAT --> REC

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TC entry
    class MET,STAT result
    class REC focus
```

<br/>

| Layer | Responsibility | Examples |
|---|---|---|
| Test Case | Defines stimulus, assertions, TEST ID, category, and result values | UART timing, USB loopback, Network packet loopback |
| Fixture | Defines the reusable test topology and resource lifecycle | UART + Saleae, USB + Digilent |
| Interface | Communicates with the DUT or protocol endpoint | UART, USB, JTAG, Network |
| Equipment | Measures, captures, programs, or controls the test environment | Saleae, Digilent, FPGA |
| Result recorder | Separates interface metrics from equipment statistics | `ct_result.metrics`, `ct_result.statistics` |

<br/>

### Current Fixture and Test Case Behavior

<br/>

| Fixture | Test Case status | Interface action | Equipment action | Recorded result |
|---|---|---|---|---|
| `FIXTURE-001` | Executable as `CT-UART-001` | UART writes and reads a timing probe | Saleae measures UART timing | Baudrate error and jitter metrics; Saleae statistics |
| `FIXTURE-002` | Executable as `CT-USB-001` | USB performs a 256-byte loopback | Digilent measures the USB transfer | Bytes, packets, endpoint, voltage, and integrity data |
| `FIXTURE-003` | Executable as `CT-NETWORK-001` | Network performs a packet loopback | No equipment is currently composed | Bytes, packet count, latency, host, and port |
| `FIXTURE-004` | Executable as `CT-FPGA-001` | JTAG writes and reads a pattern | FPGA records the programmed image | JTAG bytes, integrity, and image name |
| `FIXTURE-005` | HIL gate; no CT Test Case | No interface | No equipment | Skips unless `CICT_HIL=1` |
| `FIXTURE-007` | Executable as `CT-BRIDGE-001` | USB data is forwarded to UART | Saleae measures UART; Digilent measures USB | `uart_*` timing and `usb_*` transfer metrics |
| `FIXTURE-008` | Executable as `CT-GATEWAY-001` | Eight USB messages are forwarded to the network | Digilent measures the last USB transfer | Messages, bytes, latency, and bus voltage |
| `FIXTURE-009` | Executable as `CT-SOFTCORE-001` | UART carries the soft-core console | FPGA records the image; Saleae measures UART | Baudrate error, jitter, and image name |
| `FIXTURE-010` | Executable as `CT-SYSTEM-001` | UART, USB, Network, and JTAG loopback | FPGA, Saleae, and Digilent | Link count, UART timing, voltage, and latency |
| `FIXTURE-011` | Executable as `CT-DIGILENT-001` to `028` | No interface | One Digilent function per test | Voltage, frequency, distortion, UART data, and impedance |
| `FIXTURE-012` | Executable as `CT-FTDI-001` to `016` | No interface | FTDI loopback and bus functions | Integrity, clock, throughput, latency, and bus data |

<br/>

!!! info "Numbered contract"
    `test_fixture_001_*.py` must declare `FIXTURE-001` and request `fixture_001`.
    Collection stops before execution if the number, marker metadata, fixture argument, or registry entry does not agree.

<br/>

### Equipment Extension

<br/>

FPGA, Saleae, Digilent, and FTDI are equipment adapters. Each equipment type owns separate `mock/` and `hil/` implementations so a fixture can keep the same Test Case contract while changing the runtime backend.

<br/>

```text
test_equipments/
├── fpga/{mock,hil}/
├── saleae/{mock,hil}/
├── digilent/{mock,hil}/
├── ftdi/{mock,hil}/
└── wireshark/{mock,hil}/            # Planned extension
```

<br/>

!!! tip "Planned: Wireshark as equipment"
    Wireshark should be added as Network capture equipment, not as a replacement for `NetworkInterface`.
    The Network interface continues to send and receive DUT traffic; the Wireshark equipment adapter starts capture,
    stops capture, and converts packet observations into fixture statistics.
    What Wireshark can check: [Test Equipment: Wireshark](test-framework/test-equipment.md#wireshark-planned)

<br/>

A future Wireshark CT extension can use this structure:

<br/>

```text
test_programs/pytest/
├── test_equipments/wireshark/{mock,hil}/
├── fixtures/fixture_006_network_wireshark.py
└── test_cases/test_fixture_006_network_capture.py
```

<br/>

!!! warning "Extension rules"
    - Add `Wireshark` to `FIXTURE_META.equipments` and declare both mode flags.
    - Keep capture cleanup in `finally`.
    - Record capture statistics through `ct_result.statistics`.
    - HIL availability must fail or skip explicitly and must never fall back silently to mock behavior.

<br/>

## Mock and HIL Mode Selection

<br/>

```text
pytest CT
├── mock    # Simulation or loopback implementation
└── hil     # Physical hardware implementation
```

<br/>

| Priority | Source | Values |
|---:|---|---|
| 1 | CLI override | `--fixture-mode=mock`, `--fixture-mode=hil` |
| 2 | CT marker default | `fixture_mode="mock"`, `fixture_mode="hil"` |

!!! note "`marker` and `none` are not execution modes"
    `--fixture-mode=marker` is the CLI default. It means “use the `mock` or `hil` value declared by the CT marker.”
    `effective_fixture_mode()` resolves the final mode and verifies that it is enabled by the fixture metadata.

    `none` is used only for result fields such as `equipment_mode` when a fixture has no equipment.

| Result field | Value source |
|---|---|
| `test_mode` | Effective fixture mode |
| `interface_mode` | Effective fixture mode |
| `equipment_mode` | Effective fixture mode, or `none` when the equipment list is empty |
| `interfaces` / `equipments` | `FIXTURE_META` snapshot |
| `modes` | `FIXTURE_META.modes` snapshot |
| `usb_ids` | USB ID (`vendor:product`) read from the real equipment; empty in Mock mode |

### Mock behavior

<br/>

| Tool | Current behavior |
|---|---|
| UART | Connected-state checks, byte loopback, baudrate transmission history |
| USB | Connected-state checks, byte loopback, endpoint and packet-count history |
| Network | Host/port validation, byte loopback, packet and latency history |
| JTAG | Connected-state checks and byte loopback |
| Saleae | UART sample statistics, baudrate error, jitter |
| Digilent | USB bytes, packets, packet size, bus voltage, integrity error |
| FPGA | Connected-state check and programmed-image tracking |

<br/>

### HIL adapters and gate

<br/>

`HILTransportInterface` delegates connection and I/O to injected handlers and rejects reads/writes while disconnected. `HILEquipmentController` similarly delegates equipment connect/disconnect operations. The UART, USB, JTAG, Network, Saleae, Digilent, and FPGA HIL classes currently inherit these generic adapters without device-specific logic.

!!! danger "A completed HIL fixture must"
    - Enable `modes.hil.enabled` only when HIL selection is intended.
    - Instantiate the HIL interface/equipment with real handlers.
    - Connect every configured interface and equipment before yielding.
    - Disconnect resources in a `finally` block.
    - Fail or skip explicitly if hardware or configuration is unavailable.
    - Never fall back silently to a mock implementation.

!!! note "`full_hil` gate"
    `full_hil` is an independent gate scaffold and skips unless `CICT_HIL=1`; it is not currently connected to a `fixture_005` CT test case.

## Interface Lifecycle

<br/>

All DUT transports implement this contract:

```python
connect()
disconnect()
read(size=-1)
write(data)
execute(command)
```

`TestInterface` also supports a context manager. Its default `execute()` encodes a command, writes it, and returns one read. Current composed fixtures connect tools before `yield` and disconnect them in reverse order in `finally`.

## Result Recording

<br/>

Tests receive `ct_result: CTResultRecorder` and add measurement data explicitly:

```python
ct_result.metrics.update(measurement.metrics())
ct_result.statistics.update(measurement.statistics())
```

Use `sub_test` to report one part of a test separately and to attach an SVG capture:

```python
svg = scope_svg(capture, "W1 sine wave, 1 kHz, 1 V", channels=(0,))
with ct_result.sub_test("Sine wave", svg):
    assert capture.amplitude(0) == pytest.approx(1.0, rel=0.1)
```

A failed assertion in the block marks the sub test as `FAIL` and stops the test. The capture is saved in both cases.
`test_envs.tools.capture_svg` draws the charts: `line_chart` for analog signals and `logic_chart` for digital signals.

After the test call, the fixture creates a normalized `ResultRecord`.

| Result section | Contents |
|---|---|
| `test_case` | ID, status, category, duration, description, environment |
| `test_configs` | CT marker fields except `test_id` and `description` |
| `fixture_configs` | Fixture ID, effective modes, tools, mode declarations |
| `test_src` | Git commit and branch |
| `test_result` | Execution ID, timestamp, metrics, statistics, sub results with their capture files, log name |

!!! info "Status and environment"
    Status is `PASS`, `FAIL`, or `SKIP` from the pytest call report.
    The environment is `Self-hosted Runner` or `GitHub-hosted Runner` in GitHub Actions, otherwise `local`;
    the runner name comes from `RUNNER_NAME` or defaults to `local`.

| Test log section | Contents |
|---|---|
| `[TEST]` | Test case summary |
| `[STDOUT]` / `[STDERR]` | Captured output |
| `[EQUIPMENT]` | `ct_result.statistics` |
| `[INTERFACE]` | `ct_result.metrics` |

## Commands

<br/>

??? example "pytest.ini"

    ```ini
    [pytest]
    testpaths = test_programs
    python_files = test_*.py
    addopts = -ra
    markers =
        ct: continuous/integration test
        hardware: test requiring real hardware
    ```

<br/>

Run from the repository root with the project `.venv` (PowerShell):

| Goal | Command | VS Code |
|---|---|---|
| All tests under `testpaths` | `.\.venv\Scripts\python.exe -m pytest` | Testing |
| pytest CT area only | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest -m ct -s` | Testing |
| Keep each marker's default mode | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --fixture-mode=marker` | Task `TEST CASE: ALL` → `marker` |
| Force Mock mode | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --fixture-mode=mock` | Task `TEST CASE: ALL` → `mock` |
| **Select one TEST ID** | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --test-id CT-UART-001 --fixture-mode=mock` | Task `TEST CASE: TEST ID` |

<br/>

!!! info "HIL support"
    `FIXTURE-011` (Digilent) and `FIXTURE-012` (FTDI) run in `hil` mode on the real equipment. For the other fixtures `--fixture-mode=hil` fails and never falls back to Mock.

<br/>

## VS Code

<br/>

| Item | Value |
|---|---|
| Testing path | `test_programs/pytest` |
| Debug configuration | Not currently configured in `launch.json` |
| All-test task | `TEST CASE: ALL` |
| TEST ID task | `TEST CASE: TEST ID` |
| Mode picker | `marker`, `mock`, `hil` |

<br/>

## Report

<br/>

Pytest and unittest connect to the same Markdown-first Report pipeline. Pytest adds Local LLM analysis and conditional escalation before the shared Markdown is generated.

<br/>

```mermaid
flowchart TD
    IN["**Pytest result JSON** <br/> + test log"] --> TR["test_envs.tools.test_result"]
    TR --> LLM["Local LLM analysis <br/> + escalation decision"]
    LLM --> MR["test_envs.tools.mkdocs_reporter"]
    MR --> MD["**Canonical Markdown**"]
    MD --> SITE["**MkDocs Results**"]
    MD --> PAN["Pandoc Report <br/> HTML or DOCX"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class IN entry
    class MD,PAN result
    class SITE focus
```

<br/>

| Report stage | Source or tool | Output |
|---|---|---|
| Test evidence | `test_reports/results/pytest/test_cases/<test-id>/` | `<execution-id>_result.json` and `<execution-id>_test.log` |
| Test environment metadata | Top-level `test_envs` in result JSON | OS, unique test server name, host environment, and request source; rendered in the Markdown Test Summary |
| Analysis | `test_envs.tools.local_llm` | Analysis stored in result JSON and Local LLM log |
| Report coordination | `test_envs.tools.test_result` | Processes the latest or every pending result |
| Canonical Markdown | `test_envs.tools.mkdocs_reporter` | `test_reports/markdown/pytest/test_cases/<test-id>/<execution-id>_result.md` |
| MkDocs publication | `test_envs.tools.mkdocs_reporter` | `docs/tests/pytest/<test-id>.md` and execution pages |
| Pandoc conversion | `test_envs.tools.pandoc_reporter` | `test_reports/pandocs/pytest/test_cases/<test-id>/<execution-id>_result.<format>`; DOCX uses `docx/reference/reference.docx` |

<br/>

| Goal | Command | VS Code |
|---|---|---|
| Generate pending Markdown and publish MkDocs pages | `.\.venv\Scripts\python.exe -m test_envs.tools.test_result --pending --docs` | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` |
| Convert the latest Markdown to HTML | `.\.venv\Scripts\python.exe -m test_envs.tools.pandoc_reporter --latest --format html` | `REPORT-Pandoc: Convert Latest Markdown to HTML` |
| Convert the latest Markdown to DOCX | `.\.venv\Scripts\python.exe -m test_envs.tools.pandoc_reporter --latest --format docx` | `REPORT-Pandoc: Convert Latest Markdown to DOCX` |

The VS Code entries are available in [Run and Debug-Report](vscode_environment.md#run-and-debug-report) and [Tasks-Report](vscode_environment.md#tasks-report).

!!! success "Browse published test results"
    Pytest result pages are published under [Pytest Results](tests/pytest/index.md).

<br/>
