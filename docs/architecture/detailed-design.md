# Detailed Design

<br/>

!!! abstract "Detailed Design"
    Contracts, schemas, and rules behind each component: VS Code entry points, tests, result data, reports, analysis, and GitHub automation.
    Start with the overview in [System Architecture](system-architecture.md).
    [Test Pipeline](test-pipeline.md) · [Report Pipeline](report-pipeline.md) · [Repository Structure](../developer-guide/repository-structure.md)

## VS Code Run and Debug

<br/>

Source: `.vscode/launch.json`

| Order | Configuration | Runtime | Entry point | Purpose |
|---:|---|---|---|---|
| 1 | `SETUP 1: Select Operating System` | Task delegation | `preLaunchTask`, then `test_envs.tools.configuration config` | OS config update |
| 2 | `SETUP 2: Install Python Virtual Environment` | Task delegation | `preLaunchTask`, then `test_envs.tools.configuration config` | `.venv` creation, dependency installation |
| 3 | `SETUP 3: Install Ollama and Local LLM` | Task delegation | `preLaunchTask`, then `test_envs.tools.configuration config` | Ollama installation, selected model pull |
| 4 | `SETUP 4: Register Pytest Test Catalog` | Task delegation | `preLaunchTask`, then `test_envs.tools.configuration config` | Generate the shared TEST ID catalog and static pickers |
| 5 | `CHECK 1: Refresh Environment Check Files` | Task delegation | `preLaunchTask`, then `test_envs.tools.configuration config` | Environment checks |
| 6 | `Run : Extension Module (Not Support Now)` | `.venv` Python | `test_envs.tools.extension_runner` | Future module execution |
| 7 | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | `.venv` Python | `test_envs.tools.test_result --pending --docs` | Missing Execution ID analysis, Markdown generation |
| 8 | `REPORT-Pandoc: Convert Latest Markdown to HTML` | `.venv` Python | `test_envs.tools.pandoc_reporter --latest --format html` | HTML report |
| 9 | `REPORT-Pandoc: Convert Latest Markdown to DOCX` | `.venv` Python | `test_envs.tools.pandoc_reporter --latest --format docx` | DOCX report |

| Pending progress | Format |
|---|---|
| Running | `[current/total] RUNNING <seconds>s <TEST-ID> / <Execution-ID>` |
| Complete | `[current/total] COMPLETE <seconds>s <TEST-ID> / <Execution-ID>` |
| Error | `[current/total] ERROR <seconds>s <TEST-ID> / <Execution-ID>` |
| Interval | `1 second` |

| Launch constraint | Value |
|---|---|
| Setup entry | Task delegation |
| Check entry | Task delegation |
| Background process | None |
| Setup location | `.vscode/tasks.json` |

| Setup 1 runtime | Rule |
|---|---|
| Launch Python | `python` |
| Task Python | `python` |
| `sys.prefix == sys.base_prefix` | Continue |
| `sys.prefix != sys.base_prefix` | System Python `execv` |
| System executable | `sys._base_executable` |

| Setup 1 OS selection | Value |
|---|---|
| Input | Terminal prompt from `test_envs.tools.configuration select-os` (not a VS Code `inputs` entry) |
| Options | `1. auto`, `2. windows`, `3. linux`, `4. macos` |
| Default | `1` (`auto`) when Enter is pressed |
| Invalid choice | Argument error, configuration unchanged |
| Storage | `os` in `test_envs/configs/config_env.json` |
| Non-interactive | `python -m test_envs.tools.configuration set-os --os <auto\|windows\|linux\|macos>` |

| VS Code Python path | Value |
|---|---|
| Setup 1·2 | `python` |
| Setup 3+ | `${config:python.defaultInterpreterPath}` |
| OS-specific path | `.vscode/settings.json` only |
| Testing interpreter sync | Setup 1 → `.vscode/settings.json` |

### Python Environment Setup

```mermaid
flowchart LR
    SYS["System Python"] --> VENV["python -m venv .venv"]
    VENV --> PIP["ensurepip <br/> pip upgrade"]
    PIP --> REQ["requirements.txt <br/> installed in .venv"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class SYS entry
    class VENV,PIP result
    class REQ focus
```

### Ollama and Local LLM Setup

```mermaid
flowchart TD
    EXE["Ollama executable check"]
    EXE -->|found| HEALTH["Foreground Ollama <br/> server check"]
    EXE -->|not found| INST["Install <br/> Windows: winget <br/> macOS: Homebrew <br/> Linux: official installer"]
    INST --> HEALTH
    HEALTH -->|ready| PULL["ollama pull <br/> selected model"]
    HEALTH -->|not ready| STOP["Setup stop"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class EXE entry
    class INST,HEALTH result
    class PULL focus
```

| Server state before setup | Setup behavior | Server state after setup |
|---|---|---|
| Running | Reuse | Running; external ownership |
| Stopped | Setup stop | Stopped |
| Remote endpoint | Health check only | Unchanged |

| Platform | Installer | Requirement |
|---|---|---|
| Windows | `winget install Ollama.Ollama` | `winget` |
| Linux | `https://ollama.com/install.sh` | `sh` |
| macOS | `brew install ollama` | Homebrew |

### Extension Module Contract

```python
def main() -> int | None:
    ...
```

```text
test_envs.tools.extension_runner
    │
    ├── --module <python.module>
    ├── import module
    ├── find main()
    └── execute main()
```

## VS Code Testing

<br/>

Source: `.vscode/settings.json`

| Setting | Value |
|---|---|
| Interpreter | `${workspaceFolder}/.venv` |
| Adapter | pytest |
| pytest path 1 | `test_programs/pytest` |
| pytest path 2 | `test_programs/unittest` |
| unittest implementation | Standard `unittest.TestCase` |
| unittest execution | VS Code Testing / pytest |
| VS Code pytest cache | `-p no:cacheprovider` |

```text
VS Code Testing
└── pytest adapter
    ├── test_programs/pytest
    │   └── Integration / Functional / Hardware CT
    └── test_programs/unittest
        └── Standard unittest.TestCase
```

Constraint:

- VS Code Python extension: single active test adapter
- Selected adapter: pytest
- unittest compatibility: pytest discovery + native unittest task

## VS Code Tasks

<br/>

Source: `.vscode/tasks.json`

| Group | Task |
|---|---|
| SETUP | `SETUP 1: Select Operating System` |
| SETUP | `SETUP 2: Install Python Virtual Environment` |
| SETUP | `SETUP 3: Install Ollama and Local LLM` |
| SETUP | `SETUP 4: Register Pytest Test Catalog` |
| CHECK | `CHECK 1: Refresh Environment Check Files` |
| CHECK | `CHECK 2: Show Environment Configuration` |
| CHECK | `CHECK 3: Run Ollama Server (Foreground)` |
| TEST CASE | `CT: Run Tier 1 Host Tests` |
| TEST CASE | `TEST CASE: ALL` |
| TEST CASE | `TEST CASE: TEST ID` / marker ID picker |
| TEST AI Agent | `TEST AI Agent: Ollama MCP Workflow` |
| REPORT | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` |
| REPORT | `REPORT-Pandoc: Convert Latest Markdown to HTML` |
| REPORT | `REPORT-Pandoc: Convert Latest Markdown to DOCX` |
| MkDocs | `MkDocs: Serve 8000` |
| MkDocs | `MkDocs: Serve 8001` |
| MkDocs | `MkDocs: Serve Remote` |
| MkDocs | `MkDocs: Build` |
| MkDocs | `MkDocs: Build Strict` |
| Git | `Git: Show Local Config` |
| Git | `Git: Show Remotes` |

| Task runtime | Command |
|---|---|
| Python / Test / Report | `${config:python.defaultInterpreterPath}` |
| MkDocs | `${config:python.defaultInterpreterPath} -m mkdocs` |
| Platform-specific activation script | None |

## Test Architecture

<br/>

| Interface | Mock | CT ID | Category |
|---|---|---|---|
| UART | `MockUARTInterface` | `CT-UART-001` | timing |
| USB | `MockUSBInterface` | `CT-USB-001` | communication |
| Network | `MockNetworkInterface` | `CT-NETWORK-001` | communication |
| JTAG | `MockJTAGInterface` | `CT-FPGA-001` | functional |

| Test case registration | Value |
|---|---|
| Source | `@pytest.mark.ct` |
| Generated registry | `test_programs/pytest/test_cases/test_catalog.json` |
| Generator | `python -m test_envs.tools.test_catalog` |
| Generated fields | TEST ID, category, Fixture ID, default Fixture mode, prompt, source path |
| Static consumers | VS Code Task picker, Pytest Issue Form, GitHub workflow dispatch |
| Runtime consumers | MCP, GitHub request parser, GitHub reporter |
| Required fields | `test_id`, `category`, `fixture_id`, `fixture_mode` |
| Optional fields | `test_prompt`, `wiring` |
| Interface / Equipment owner | Fixture `FIXTURE_META` |
| Mode support owner | Fixture `FIXTURE_META.modes` |
| Mapping validation | Filename + Fixture ID + fixture argument |
| Collection validation | Required fields + unique TEST ID + filename/fixture ID + fixture mode |
| Missing field / duplicate ID | pytest collection error |

| Tool implementation | Path | IDs |
|---|---|---|
| Equipment | `test_programs/pytest/test_equipments/` | `fpga`, `saleae`, `digilent` |
| Interface | `test_programs/pytest/test_interfaces/` | `uart`, `usb`, `jtag`, `network` |

| Mode | Tool path | Result field |
|---|---|---|
| Mock | `<tool>/mock/` | `mock` |
| HIL | `<tool>/hil/` | `hil` |
| No equipment | None | `none` |

| Selection | Derived result fields |
|---|---|
| `@pytest.mark.ct:fixture_mode` | `test_mode`, `interface_mode`, `equipment_mode` |

```text
test_programs/
├── pytest/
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
│   │   ├── fpga/{mock,hil}/
│   │   ├── saleae/{mock,hil}/
│   │   ├── digilent/{mock,hil}/
│   │   └── ftdi/{mock,hil}/
│   ├── test_interfaces/
│   │   ├── usb/{mock,hil}/
│   │   ├── uart/{mock,hil}/
│   │   ├── jtag/{mock,hil}/
│   │   └── network/{mock,hil}/
│   └── conftest.py
└── unittest/
    ├──ct_framework
    │      └──python/
    ├── python/    
    ├── c_cpp/
    ├── firmware/
    └── common/
```

### Test Scope

Each folder has its own kind of tests:

| Directory | Scope |
|---|---|
| `test_programs/pytest` | Integration, functional, hardware, interface, regression |
| `test_programs/unittest/ct_framework/python` | CT framework unit tests |
| `test_programs/unittest/python` | Product Python unit-test extension |
| `test_programs/unittest/c_cpp` | C/C++ unit-test extension |
| `test_programs/unittest/firmware` | Firmware unit-test extension |
| `test_programs/unittest/common` | Shared unit-test assets |

### Fixture-to-Test Mapping

Each numbered fixture belongs to one test case:

| Order | Fixture composition | Test case | TEST ID |
|---:|---|---|---|
| 1 | `fixture_001_uart_saleae.py` | `test_fixture_001_uart_timing.py` | `CT-UART-001` |
| 2 | `fixture_002_usb_digilent.py` | `test_fixture_002_usb_loopback.py` | `CT-USB-001` |
| 3 | `fixture_003_network.py` | `test_fixture_003_network_loopback.py` | `CT-NETWORK-001` |
| 4 | `fixture_004_jtag_fpga.py` | `test_fixture_004_fpga_program.py` | `CT-FPGA-001` |
| 5 | `fixture_007_uart_usb_saleae_digilent.py` | `test_fixture_007_usb_uart_bridge.py` | `CT-BRIDGE-001` |
| 6 | `fixture_008_usb_network_digilent.py` | `test_fixture_008_usb_network_gateway.py` | `CT-GATEWAY-001` |
| 7 | `fixture_009_uart_fpga_saleae.py` | `test_fixture_009_fpga_console_timing.py` | `CT-SOFTCORE-001` |
| 8 | `fixture_010_full_system.py` | `test_fixture_010_system_loopback.py` | `CT-SYSTEM-001` |
| 9 | `fixture_011_digilent.py` | `test_fixture_011_digilent_monitor.py` | `CT-DIGILENT-001` |
| 10 | `fixture_011_digilent.py` | `test_fixture_011_digilent_scope.py` | `CT-DIGILENT-002` |
| 11 | `fixture_011_digilent.py` | `test_fixture_011_digilent_logic.py` | `CT-DIGILENT-003` |
| 12 | `fixture_011_digilent.py` | `test_fixture_011_digilent_pattern.py` | `CT-DIGILENT-004` |
| 13 | `fixture_011_digilent.py` | `test_fixture_011_digilent_wavegen.py` | `CT-DIGILENT-005` |
| 14 | `fixture_011_digilent.py` | `test_fixture_011_digilent_supply.py` | `CT-DIGILENT-006` |
| 15 | `fixture_011_digilent.py` | `test_fixture_011_digilent_voltmeter.py` | `CT-DIGILENT-007` |
| 16 | `fixture_011_digilent.py` | `test_fixture_011_digilent_spectrum.py` | `CT-DIGILENT-008` |
| 17 | `fixture_011_digilent.py` | `test_fixture_011_digilent_trigger.py` | `CT-DIGILENT-009` |
| 18 | `fixture_011_digilent.py` | `test_fixture_011_digilent_uart.py` | `CT-DIGILENT-010` |
| 19 | `fixture_011_digilent.py` | `test_fixture_011_digilent_impedance.py` | `CT-DIGILENT-011` |
| 20 | `fixture_011_digilent.py` | `test_fixture_011_digilent_pattern_bus.py` | `CT-DIGILENT-012` |
| 21 | `fixture_011_digilent.py` | `test_fixture_011_digilent_shapes.py` | `CT-DIGILENT-013` |
| 22 | `fixture_011_digilent.py` | `test_fixture_011_digilent_two_channels.py` | `CT-DIGILENT-014` |
| 23 | `fixture_011_digilent.py` | `test_fixture_011_digilent_network.py` | `CT-DIGILENT-015` |
| 24 | `fixture_011_digilent.py` | `test_fixture_011_digilent_spi.py` | `CT-DIGILENT-016` |
| 25 | `fixture_011_digilent.py` | `test_fixture_011_digilent_i2c.py` | `CT-DIGILENT-017` |
| 26 | `fixture_011_digilent.py` | `test_fixture_011_digilent_negative_supply.py` | `CT-DIGILENT-018` |
| 27 | `fixture_011_digilent.py` | `test_fixture_011_digilent_info.py` | `CT-DIGILENT-019` |
| 28 | `fixture_011_digilent.py` | `test_fixture_011_digilent_static_io.py` | `CT-DIGILENT-020` |
| 29 | `fixture_011_digilent.py` | `test_fixture_011_digilent_pwm.py` | `CT-DIGILENT-021` |
| 30 | `fixture_011_digilent.py` | `test_fixture_011_digilent_phase.py` | `CT-DIGILENT-022` |
| 31 | `fixture_011_digilent.py` | `test_fixture_011_digilent_fast_pattern.py` | `CT-DIGILENT-023` |
| 32 | `fixture_011_digilent.py` | `test_fixture_011_digilent_slow_pattern.py` | `CT-DIGILENT-024` |
| 33 | `fixture_011_digilent.py` | `test_fixture_011_digilent_logic_rates.py` | `CT-DIGILENT-025` |
| 34 | `fixture_011_digilent.py` | `test_fixture_011_digilent_logic_trigger.py` | `CT-DIGILENT-026` |
| 35 | `fixture_011_digilent.py` | `test_fixture_011_digilent_scope_rates.py` | `CT-DIGILENT-027` |
| 36 | `fixture_011_digilent.py` | `test_fixture_011_digilent_scope_ranges.py` | `CT-DIGILENT-028` |
| 37 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_loopback.py` | `CT-FTDI-001` |
| 38 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_engine.py` | `CT-FTDI-002` |
| 39 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_sizes.py` | `CT-FTDI-003` |
| 40 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_patterns.py` | `CT-FTDI-004` |
| 41 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_bits.py` | `CT-FTDI-005` |
| 42 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_clock.py` | `CT-FTDI-006` |
| 43 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_clock_range.py` | `CT-FTDI-007` |
| 44 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_throughput.py` | `CT-FTDI-008` |
| 45 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_latency.py` | `CT-FTDI-009` |
| 46 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_both_channels.py` | `CT-FTDI-010` |
| 47 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_reopen.py` | `CT-FTDI-011` |
| 48 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_gpio.py` | `CT-FTDI-012` |
| 49 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_spi.py` | `CT-FTDI-013` |
| 50 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_i2c.py` | `CT-FTDI-014` |
| 51 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_jtag.py` | `CT-FTDI-015` |
| 52 | `fixture_012_ftdi.py` | `test_fixture_012_ftdi_uart.py` | `CT-FTDI-016` |

| Fixture mode source | Priority |
|---|---:|
| CLI `--fixture-mode=mock\|hil` | 1 |
| Marker `fixture_mode` | 2 |

### Equipment and Interface Separation

A fixture combines these layers, and each one can be changed alone:

| Layer | Meaning | Examples |
|---|---|---|
| Test Equipment | Measurement/control device | FPGA, Saleae, Digilent, FTDI |
| Test Interface | DUT communication transport | USB, UART, JTAG, Network |
| Test Case | Scenario and assertions | Timing, throughput, stability |

```mermaid
flowchart LR
    CASE["pytest Test Case"] --> IFACE["Test Interface"] --> DUT["DUT"]
    CASE --> EQUIP["Test Equipment"] --> DUT

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class CASE entry
    class IFACE,EQUIP result
    class DUT focus
```

#### Interface Contract

```python
connect()
disconnect()
read()
write()
execute()
```

## Test Execution Data

<br/>

#### Identifier Definitions

These names find a test and its results:

| Identifier | Scope | Definition | Purpose | Format | Example |
|---|---|---|---|---|---|
| TEST ID | pytest only | `test_programs/pytest/test_cases` definition | Test case identification | `CT-<TARGET>-<NNN>` | `CT-NETWORK-001` |
| Execution ID | pytest, unittest | Execution result generation | Result delimiter | `YYYYMMDD_HHMMSS_ffffff` | `20260819_094832_960333` |

| Runner | Primary key | TEST ID |
|---|---|---|
| pytest | `TEST ID + Execution ID` | Required |
| unittest | `Execution ID` | Prohibited |

| Artifact | Identifier rule | Search rule |
|---|---|---|
| Result JSON | Execution ID creation source | Execution ID |
| Test log | Source Execution ID reuse | Execution ID |
| Local LLM log | Source Execution ID reuse | Execution ID |
| Markdown | Source Execution ID reuse | Execution ID |
| Pandoc | Source Execution ID reuse | Execution ID |

```text
Execution ID
├── Result JSON
├── Test log
├── Local LLM log
├── Markdown
└── Pandoc
```

```text
Execution ID
├── YYYYMMDD       # Asia/Seoul date
├── HHMMSS         # Asia/Seoul time
└── ffffff         # Microseconds
```

| Time field | Config source | Rule |
|---|---|---|
| Timezone name | `test_envs/configs/config_env.json` → `time.timezone` | `Asia/Seoul` |
| UTC offset | `test_envs/configs/config_env.json` → `time.utc_offset_hours` | SeoulTime correction |
| Date·Time | `configured_now()` | Config value required |

### Execution Artifacts

```text
Test Execution
├── <execution-id>_result.json
│   ├── test_envs
│   │   ├── host_os
│   │   ├── test_os
│   │   ├── test_name
│   │   ├── test_environment
│   │   ├── test_request
│   │   └── description
│   ├── test_case
│   ├── test_configs
│   ├── fixture_configs
│   ├── test_src
│   ├── test_result
│   └── test_analysis
├── <execution-id>_<sub-test>.svg    # Optional capture of a sub test
└── <execution-id>_test.log
    ├── Test
    ├── Stdout
    ├── Stderr
    ├── Equipment
    └── Interface
```

## Test Result Generation

<br/>

Entry point: `python -m test_envs.tools.test_result`

Input rule:

```text
pytest   : test_reports/results/pytest/test_cases/<test-id>/<execution-id>_result.json
unittest : test_reports/results/unittest/<execution-id>_result.json
           test_reports/results/unittest/<execution-id>_result.log
```

Execution rule:

- Test re-execution: prohibited
- Input: newest `<execution-id>_result.json`
- Pending input: Execution ID without Markdown or MkDocs document
- Logs: same Execution ID location
- Analysis: Local LLM or deterministic fallback
- Canonical output: execution-specific Markdown
- Duplicate latest output: none
- Optional MkDocs latest copy: `--docs`
- MkDocs execution snapshot: append-only
- Previous canonical reports: snapshot backfill
- MkDocs system index: manual
- MkDocs pytest result index: automatic regeneration
- MkDocs unittest result index: automatic regeneration
- MkDocs navigation: manual `mkdocs.yml` configuration
- Optional source review: `--source-review`

```mermaid
flowchart TD
    IN["Latest result.json <br/> Latest execution logs"] --> LLM["Local LLM analysis <br/> pytest only"]
    IN -->|unittest| MD["Canonical Markdown <br/> test_reports/markdown"]
    LLM --> MD
    MD --> PANDOC["Pandoc <br/> test_reports/pandocs"]
    MD -->|--docs| DOCS["MkDocs pages <br/> docs/tests/pytest <br/> docs/tests/unittest"]
    DOCS --> INDEX["Auto-generated index.md <br/> for pytest and unittest"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class IN entry
    class LLM,PANDOC,DOCS,INDEX result
    class MD focus
```

## Markdown Report Schema

<br/>

```text
# <Test ID> Test Result
├── Test summary
│   ├── Test envs
│   │   ├── host_os
│   │   ├── test_os
│   │   ├── test_name
│   │   ├── test_environment
│   │   └── test_request
│   ├── Test configs
│   │   ├── Test Item table
│   │   │   ├── Test ID
│   │   │   ├── Category
│   │   │   ├── Fixture ID
│   │   │   └── Fixture mode
│   │   └── Fixture table
│   │       ├── Interface
│   │       ├── Equipment
│   │       ├── Equipment mode
│   │       └── Interface mode
│   ├── Test Source
│   ├── Measurement
│   ├── Statistics
│   └── Logs
└── Local LLM Analysis
    ├── Classification
    ├── Confidence
    ├── Analyzer
    ├── Status
    ├── LLM Test Prompt
    ├── Test Result
    │   ├── Status
    │   ├── Severity
    │   ├── Warnings
    │   └── Needs Escalation
    └── Test Summary
        ├── Summary
        ├── Failure Analysis
        ├── Source Review
        ├── Warnings
        └── Recommendations
```

| Index field | Source |
|---|---|
| Category | Latest `result.json` → `test_case.category` |
| Mode | Latest `result.json` → `fixture_configs.test_mode` |
| Test ID | Latest TEST document link |
| Latest | Latest `result.json` → Seoul timestamp date |
| Execution Count | `docs/tests/pytest/<test-id>__<execution-id>.md` count |

| Recent Executions column | Source |
|---|---|
| Execution ID | Execution document link |
| Category | Matching `result.json` → `test_case.category` |
| Test ID | pytest TEST ID |

| unittest index column | Source |
|---|---|
| Test Function Count | Latest unittest `summary.total` |
| Pass | Latest unittest Execution status |
| Latest | Latest unittest Seoul timestamp date + Execution document link |

| unittest Recent Executions column | Source |
|---|---|
| Execution ID | Execution document link |
| Result | Execution status |
| Tests | `summary.total` |
| Passed | `summary.passed` |
| Failed | `summary.failed + summary.errors` |

| unittest excluded field | Rule |
|---|---|
| Test ID | pytest only |
| Mode | pytest only |

### unittest Result Contract

A result of unittest has fewer fields than one of pytest:

| Field | Rule |
|---|---|
| TEST ID | Not serialized |
| Mode | Not serialized |
| Identifier | Execution ID |
| `test_functions[].function` | Test Function name |
| `test_functions[].path` | Test source file path; Markdown PATH uses parent directory |
| `test_functions[].pass` | Boolean pass result |
| `test_functions[].status` | `PASS`, `FAIL`, `ERROR`, `SKIP` |
| `test_functions[].failure` | Failure detail |

```text
execution
summary
test_functions[]
```

| unittest Local LLM | Rule |
|---|---|
| Analysis | Not used |
| Ollama request | Not used |
| Local LLM log | Not generated |

## Local LLM Analysis

<br/>

| Component | Value |
|---|---|
| Runtime | Ollama |
| Default endpoint | `http://127.0.0.1:11434` |
| Environment variable | `OLLAMA_URL` |
| Configured model | `test_envs/configs/config_ollama.json` → `selected_model` |
| Model variable | `OLLAMA_MODEL` |
| Project configuration | `test_envs/configs/config_env.json`, `test_envs/configs/config_ollama.json` |
| Environment checks | `test_reports/checks/check_envs.json`, `test_reports/checks/check_ollama.json` |
| Selection priority | CLI → Environment → Config |
| Missing model | Configuration error |
| Config selection | `ollama.selected_model` |
| Installed inventory | Ollama `/api/tags` |
| Offline fallback | Deterministic analysis |
| Default prompt | `ollama.default_prompt` |
| TEST prompt | `@pytest.mark.ct(test_prompt="...")` |
| Prompt priority | Non-empty `test_prompt` → `default_prompt` |
| Timeout | `ollama.max_timeout_s` |
| Retry | `ollama.max_retry` |
| Diagnostic log | `test_reports/local_llm/<execution-id>_local_llm.log` |
| Markdown input | `result.json`, `test.log` only |

| Process | Execution mode | Stop rule |
|---|---|---|
| Setup task | No child server | Task completion |
| Existing Ollama server | External process | No control |
| VS Code Ollama server task | Foreground process task | VS Code task termination |
| VS Code task + existing server | Endpoint reuse | Exit `0` |

Model config schema:

```text
test_envs/configs/config_env.json
test_envs/configs/config_ollama.json
├── version
├── os
├── time
│   ├── timezone
│   └── utc_offset_hours
└── ollama
    ├── url
    ├── selected_model
    ├── default_prompt
    ├── max_timeout_s
    └── max_retry
```

Environment check schema:

```text
test_reports/checks/check_envs.json
test_reports/checks/check_ollama.json
├── generated_at
├── os
│   ├── configured
│   ├── detected
│   └── name
├── python
│   ├── installed
│   ├── executable
│   └── version
└── ollama
    ├── installed
    ├── executable
    ├── version
    ├── available
    ├── endpoint
    ├── selected_model
    ├── selected_model_installed
    └── supported_models
```

Runtime status schema:

```text
Local LLM Status
├── endpoint
├── configured_model
├── configured_model_installed
├── available
└── installed_models
    ├── name
    ├── size
    ├── modified_at
    └── digest
```

Analysis outputs:

- Test summary
- Failure classification
- Confidence
- Warning severity
- Failure analysis
- Source review
- Codex escalation flag

| Warning count | Severity |
|---:|---|
| 0–1 | `LOW` |
| 2–3 | `MEDIUM` |
| 4–5 | `HIGH` |
| 6+ | `CRITICAL` |

## Codex Escalation

<br/>

Trigger conditions:

- Local LLM confidence `< 0.5`
- Local LLM inconclusive result
- Unknown root cause
- Repeated failure
- Multi-file modification
- Refactoring
- Architecture change
- Explicit source fix request

```mermaid
flowchart LR
    LLM["Local LLM"] -->|resolved| DONE["Complete"]
    LLM -->|escalation required| CODEX["Codex"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class LLM entry
    class DONE result
    class CODEX focus
```

## Documentation Outputs

<br/>

| Output | Source | Destination |
|---|---|---|
| pytest Canonical Markdown | pytest execution | `test_reports/markdown/pytest/test_cases/<test-id>/<execution-id>_result.md` |
| unittest Canonical Markdown | unittest execution | `test_reports/markdown/unittest/<execution-id>_result.md` |
| Duplicate latest Markdown | None | None |
| MkDocs pytest latest page | Canonical Markdown | `docs/tests/pytest/<test-id>.md` |
| MkDocs unittest execution page | Canonical Markdown | `docs/tests/unittest/<execution-id>.md` |
| pytest MkDocs execution | Canonical Markdown | `docs/tests/pytest/<test-id>__<execution-id>.md` |
| unittest MkDocs execution | Canonical Markdown | `docs/tests/unittest/<execution-id>.md` |
| Latest page history | Normalized TEST results | Date + Time + linked Execution ID + 7-character commit |
| Execution page history | None | None |
| MkDocs index | Document links·system summary | `docs/index.md` |
| Python environment document | OS·Python·venv | `docs/python_environment.md` |
| Local LLM environment document | Ollama·model·prompt | `docs/local_llm_environment.md` |
| VS Code environment document | Settings·Testing·Discovery·Launch·Tasks | `docs/vscode_environment.md` |
| Pytest operation document | TEST ID·Fixture·Local LLM·Report | `docs/pytest_operation.md` |
| Unittest operation document | Function·Execution ID·Result·Report | `docs/unittest_operation.md` |
| pytest framework document | Test cases·fixtures·HIL·Mock·CLI override·HIL gate | `docs/pytest_framework.md` |
| MkDocs pytest result index | Published pytest page scan | `docs/tests/pytest/index.md` |
| MkDocs unittest result index | Published unittest page scan | `docs/tests/unittest/index.md` |
| DOCX | Canonical Markdown + `docx/reference/reference.docx` | `test_reports/pandocs/{pytest/test_cases/<test-id>,unittest}/<execution-id>_result.docx` |
| PDF | Canonical Markdown | `test_reports/pandocs/{pytest/test_cases/<test-id>,unittest}/<execution-id>_result.pdf` |
| HTML | Canonical Markdown | `test_reports/pandocs/{pytest/test_cases/<test-id>,unittest}/<execution-id>_result.html` |

## GitHub Automation

<br/>

```mermaid
flowchart TD
    CHECK["test_check.yml <br/> Issue"] --> WF["continuous-test.yml <br/> request job, issue_parser"]
    REQ["pytest_request.yml <br/> unittest_request.yml <br/> Issue"] --> WF
    WF --> RUNNER["Selected runner <br/> GitHub-hosted or Self-hosted <br/> Ubuntu or Windows"]
    RUNNER -->|check| ENV["Automatic environment <br/> detection"]
    RUNNER -->|pytest| CT["TEST ID <br/> mock or hil <br/> Local LLM"]
    RUNNER -->|unittest| UT["Unittest scope <br/> No Local LLM"]
    CT --> PIPE["Normalized result <br/> test_pipeline.pipeline"]
    UT --> PIPE
    PIPE --> DOCS["mkdocs_reporter <br/> MkDocs Markdown"]
    PIPE --> PANDOC["pandoc_reporter <br/> HTML, DOCX"]
    PIPE --> ART["upload-artifact <br/> Test evidence, Coverage"]
    ART --> PUB["publish job, result_site <br/> ct-result branch, GitHub Pages"]
    PUB --> ISSUE["github_reporter <br/> Issue comment"]
    ENV --> ISSUE

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class CHECK,REQ entry
    class ENV,PIPE,DOCS,PANDOC,ART,PUB result
    class ISSUE focus
```

<br/>

| Automation item | Design rule |
|---|---|
| Pytest request | `.github/ISSUE_TEMPLATE/pytest_request.yml`; TEST ID, or a group such as `CT-FTDI-*`, and Fixture mode are present only here |
| Unittest request | `.github/ISSUE_TEMPLATE/unittest_request.yml`; Unittest scope is present only here |
| Environment check request | `.github/ISSUE_TEMPLATE/test_check.yml`; user selects Test Environment and OS separately |
| Environment check result | Workflow detects host type, OS, Python, and Ollama and posts them through `github_reporter` |
| Result publication | The `publish` job on `ubuntu-latest` alone has `contents: write`; it commits the report to the newest `ct-result_NNNN` branch, deploys the latest `v*` tag with all results, waits for the page, then posts the comment |
| Unified workflow | `.github/workflows/continuous-test.yml` (`Test Request`) |
| Automatic trigger | Request Issue opened, edited, or reopened |
| Duplicate-run rule | `labeled` is not subscribed; workflow-applied labels do not start another run |
| Label provisioning | A relevant default-branch push creates both labels; the request job also recognizes `[PYTEST-REQUEST]`, `[UNITTEST-REQUEST]`, and `[TEST-ENV-CHECK]` |
| Rerun trigger | Edit or reopen the Issue, or use manual `workflow_dispatch` |
| Local/manual trigger | `workflow_dispatch`; replaces the former local request workflow |
| GitHub Issue execution environments | GitHub-hosted Runner or Self-hosted Runner; Local MCP is excluded |
| Host Operating System | Ubuntu or Windows |
| Self-hosted Runner OS | Same as Host, or Ubuntu (WSL, not recommended) on the Windows host; WSL rejects HIL |
| Default combination | GitHub-hosted Runner + Ubuntu (`ubuntu-latest`) |
| Hosted compatibility | Mock CT and Unittest run on GitHub-hosted Ubuntu or Windows |
| Self-hosted Ubuntu host | `[self-hosted, linux, hw-test]` |
| Self-hosted Windows host, WSL runner | `[self-hosted, linux, wsl]` |
| Self-hosted Windows host | `[self-hosted, windows, hw-test]` |
| HIL constraint | GitHub-hosted Runner rejects HIL; GitHub Issue HIL requires a matching Self-hosted Runner and never falls back to Mock |
| Pytest selection | A TEST ID generated in `test_catalog.json`, or a group such as `CT-FTDI-*`, plus `mock` or `hil` Fixture mode |
| Pytest-only fields | TEST ID and Fixture Mode; Test Category is not requested |
| Unittest selection | All Unittest or CT Framework Python |
| Unittest excluded fields | TEST ID, Fixture Mode, Unittest Target, Additional Evidence, Expected Result, and MkDocs selection |
| Coverage | None, terminal missing-lines, or HTML report |
| Result selection | Only the normalized result created after the current workflow marker |
| Issue result | Posts the existing canonical Test Report Markdown; its Test Summary already contains Result JSON `test_envs` values |
| Issue-form report selection | Log, canonical Markdown, Pandoc DOCX, and Pandoc HTML are normalized independently |
| `report_mkdocs` | Publishes the generated canonical Markdown into `docs/tests`; it does not mean Markdown generation itself |
| Failure handling | Test failures keep the normalized result; setup/capture failures post an ERROR comment |
| Node.js | No project Node.js installation or command; JavaScript-based official Actions use their GitHub-managed runtime |

GitHub Issue automation is handled only by GitHub-hosted and GitHub Self-hosted runner selection. Local MCP remains separate and is invoked directly through its allowlisted MCP tools.

<br/>

GitHub Issue content:

- Test configuration
- PASS / FAIL
- Measurement summary
- Warning summary
- Pytest Local LLM summary, or `Not used` for Unittest
- Markdown path
- MkDocs path
- Artifact path

Excluded from GitHub Issue:

- Full raw log
- Full measurement data
- Complete stack trace dump

<br/>

## Repository Structure

<br/>

| GitHub automation source | Role |
|---|---|
| `.github/ISSUE_TEMPLATE/pytest_request.yml` | Pytest-only request form |
| `.github/ISSUE_TEMPLATE/unittest_request.yml` | Unittest-only request form |
| `.github/ISSUE_TEMPLATE/test_check.yml` | Test Environment + OS request for automatic host type, Python, and Ollama detection |
| `.github/workflows/continuous-test.yml` | Unified request parsing, runner routing, test, report, Issue update, and artifact workflow |
| `.github/workflows/github_pages.yaml` | Site deployment for a `v*` tag or a manual run |
| `.github/workflows/result_branch.yml` | Creates the next DB Branch `ct-result_NNNN` |
| `test_envs/tool_github/issue_parser.py` | Issue Form and manual input normalization |
| `test_envs/tool_github/github_reporter/` | Result and workflow-error Issue comments |
| `test_envs/tool_github/latency.py` | Request latency and its reason, from the workflow run times |
| `test_envs/tool_github/group_page.py` | MkDocs page and index of the group requests |
| `test_envs/tool_github/result_site.py` | Issue results on the `ct-result_NNNN` branches and the site |
| `test_envs/mcp_server/` | Local `stdio` MCP tools for allowlisted execution, result lookup, and GitHub MCP request payload processing |

```text
.
├── .vscode/
│   ├── settings.json
│   ├── launch.json
│   └── tasks.json
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── pytest_request.yml
│   │   ├── unittest_request.yml
│   │   └── test_check.yml
│   └── workflows/
│       ├── continuous-test.yml
│       ├── github_pages.yaml
│       └── result_branch.yml
├── .venv/                         # Git ignored
├── docs/
│   ├── index.md                     # Manual system overview
│   ├── overview/                    # Core features
│   ├── architecture/                # System, AI Agent & MCP, pipelines, Mock/QEMU/HIL, detailed design
│   ├── getting-started/             # Quick start
│   ├── python_environment.md        # Python environment
│   ├── vscode_environment.md        # VS Code environment
│   ├── local_llm_environment.md     # Local LLM environment
│   ├── mcp_environment.md           # MCP environment
│   ├── github_environment.md        # GitHub repository, Pages, and runner setup
│   ├── pytest_framework.md          # pytest system, HIL, and Mock
│   ├── unittest_framework.md        # unittest system description
│   ├── test-framework/              # Test interface, equipment, fixtures
│   ├── pytest_operation.md          # Pytest operation
│   ├── unittest_operation.md        # Unittest operation
│   ├── test-operation/              # VS Code, AI Agent, GitHub Actions operation
│   ├── developer-guide/             # Configuration, repository structure, extension
│   ├── test-results/                # Test Results overview and DB Branches
│   └── tests/
│       ├── groups/                  # Index of the group requests
│       ├── pytest/                  # Markdown and SVG captures
│       └── unittest/                # Markdown only
├── test_envs/
│   ├── configs/
│   │   ├── config_env.json
│   │   ├── test_equipments.toml
│   │   ├── test_interface.toml
│   │   ├── config_ollama.json
│   │   └── test_rules/
│   ├── tool_github/
│   │   ├── github_reporter/
│   │   ├── issue_parser.py
│   │   ├── latency.py
│   │   ├── group_page.py
│   │   └── result_site.py
│   ├── mcp_server/
│   │   ├── ollama_workflow.py
│   │   ├── runner.py
│   │   └── server.py
│   ├── test_pipeline/
│   │   ├── environment_setup.py
│   │   ├── pipeline.py
│   │   ├── tiered.py
│   │   └── tiered_analysis.py
│   └── tools/
│       ├── capture_svg/
│       ├── codex_escalation/
│       ├── configuration/
│       ├── extensions/
│       ├── local_llm/
│       ├── log_parser/
│       ├── mkdocs_reporter/
│       ├── pandoc_reporter/
│       ├── result_normalizer/
│       ├── test_catalog/
│       └── test_result/
├── test_programs/
│   ├── pytest/
│   │   ├── fixtures/
│   │   ├── test_cases/
│   │   ├── test_equipments/
│   │   └── test_interfaces/
│   └── unittest/
│       ├── ct_framework/python/
│       ├── python/
│       ├── c_cpp/
│       ├── firmware/
│       └── common/
├── test_reports/
│   ├── results/{pytest/test_cases,unittest}/
│   ├── markdown/{pytest/test_cases,unittest}/
│   ├── pandocs/{pytest/test_cases,unittest}/
│   └── local_llm/
├── AGENTS.md                      # Agent guide and architecture (single source)
├── CLAUDE.md                      # Imports AGENTS.md for Claude Code
├── mkdocs.yml
├── pytest.ini
├── requirements.txt
└── README.md
```
