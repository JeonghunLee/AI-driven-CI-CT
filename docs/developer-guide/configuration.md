# Configuration

<br/>

!!! abstract "Configuration"
    `test_envs/` runs the tests, and **`test_envs/configs/`** holds all of its settings.
    Change a setting here, and the next test uses it.
    [Test Equipment](../test-framework/test-equipment.md) · [Test Interface](../test-framework/test-interface.md) · [AI Agent](../test-operation/ai-agent.md)

```mermaid
flowchart LR
    DEV["**Developer** <br/> Edit the settings"] --> EQ["test_equipments.toml"]
    DEV --> IF["test_interface.toml"]
    DEV --> RULE["test_rules/ <br/> uart.toml, all.toml"]
    DEV --> ENV["config_env.json <br/> config_ollama.json"]
    EQ --> HIL["HIL equipment check <br/> Digilent, FTDI"]
    IF --> MOCK["Mock interfaces <br/> UART, USB, Network"]
    RULE --> AGENT["AI Agent <br/> VS Code Task, MCP"]
    ENV --> AGENT
    ENV --> REPORT["Time zone, Ollama analysis"]
    HIL --> RESULT["**Test result**"]
    MOCK --> RESULT
    AGENT --> RESULT
    REPORT --> RESULT

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class DEV entry
    class EQ,IF,RULE,ENV,HIL,MOCK,AGENT,REPORT result
    class RESULT focus
```

## File structure

<br/>

```text
AI-driven-CI-CT/
├── test_envs/
│   ├── configs/                     # All settings. Edit these files
│   │   ├── test_equipments.toml     # Test equipment: name and USB ID
│   │   ├── test_interface.toml      # Interfaces: UART, USB, Network
│   │   ├── test_rules/              # Test lists for the AI Agent
│   │   │   ├── uart.toml            # UART test and the framework unit tests
│   │   │   └── all.toml             # Every test
│   │   ├── config_env.json          # Operating system and time zone
│   │   └── config_ollama.json       # Local LLM: address, model, prompt
│   └── test_pipeline/
│       ├── ct.example.json          # Example: firmware, QEMU, bench
│       └── ct.local.json            # Your copy. Git ignores it
└── test_reports/
    └── checks/                      # Written by CHECK 1. Git ignores it
        ├── check_envs.json          # Detected operating system and Python
        └── check_ollama.json        # Detected Ollama and models
```

| File | What it is for | Who changes it | Read by |
| --- | --- | --- | --- |
| [`test_equipments.toml`](#test_equipmentstoml) | Which USB equipment to use | Developer | HIL equipment checks |
| [`test_interface.toml`](#test_interfacetoml) | Interface values of the tests | Developer | Fixtures in Mock mode |
| [`test_rules/*.toml`](#test_rules) | Which tests the AI Agent runs | Developer | AI Agent (MCP) and its VS Code Task |
| [`config_env.json`](#config_envjson) | Operating system and time zone | `SETUP 1`, or you | Setup and all reports |
| [`config_ollama.json`](#config_ollamajson) | Local LLM | Developer | Analysis of the test results |
| `check_envs.json`, `check_ollama.json` | What was found on this PC | `CHECK 1` only | Developer, to find a problem |
| [`ct.example.json`](#firmware-and-bench-profile) | Example for firmware tests | Copy it to `ct.local.json` | Tiered Runner |

!!! info "TOML and JSON"
    **TOML** files are for you: they allow comments, and the next test uses your change.
    **JSON** files are also read or written by programs.

## Settings files

<br/>

### test_equipments.toml

<br/>

The USB equipment on the bench. Windows and Linux use the same file.

```toml
# USB test equipment. The HIL checks use only the devices listed here.
# usb_id is "vendor:product" in hexadecimal, as Windows and Linux (lsusb) show it.

[digilent]
name = "Analog Discovery 2"
usb_id = "0403:6014"

[ft2232]
name = "FT2232H"
usb_id = "0403:6010"
board = "ESP-Prog"

# Pins that the board drives. The checks never use them as outputs.
[ft2232.input_only_pins]
ADBUS2 = "The TDO buffer of the ESP-Prog drives this pin"
```

| Key | Meaning |
| --- | --- |
| `[digilent]`, `[ft2232]` | One section for each equipment |
| `name` | Name of the device. For Digilent, the check opens the device with this name |
| `usb_id` | `vendor:product`. For FT2232H, the check opens the device with this ID. For Digilent, a different ID stops the test |
| `board` | Optional. Board that carries the chip. The report shows it, for example `FT2232H (ESP-Prog)` |
| `[ft2232.input_only_pins]` | Optional. Pins that the board drives, each with the reason. `CT-FTDI-012` does not drive them |

The report shows this ID as **USB ID**. Find out what is connected now:

```powershell
python -m test_envs.tools.configuration.devices
```

```text
digilent: Analog Discovery 2 (0403:6014), connected: 1
ft2232: FT2232H (ESP-Prog) (0403:6010), connected: 1
```

### test_interface.toml

<br/>

The values that the fixtures give to the interfaces between the test and the DUT.

```toml
# Interfaces between the test and the DUT. The fixtures read these values.
# Only Mock uses them now: the HIL interfaces need a target board.
# JTAG has no setting.

[uart]
baudrate = 921600

[usb]
endpoint = 1
max_packet_size = 64

[network]
host = "127.0.0.1"
port = 9000
```

| Key | Meaning |
| --- | --- |
| `[uart]` `baudrate` | UART speed |
| `[usb]` `endpoint`, `max_packet_size` | USB endpoint number and bytes in one packet |
| `[network]` `host`, `port` | Address of the DUT |

!!! note "Mock only for now"
    The HIL interfaces need a target board, so only the Mock interfaces use these values.

### test_rules

<br/>

A rule is a **test list for the AI Agent**: which tests to run, and which reports to make.
You select one name, and the AI Agent runs the tests, analyzes the results with Ollama, and writes the reports.

```mermaid
flowchart LR
    CMD["**Select a rule** <br/> uart"] --> FILE["test_rules/uart.toml"]
    FILE --> T1["Pytest <br/> CT-UART-001"]
    FILE --> T2["Unittest <br/> ct_framework_python"]
    T1 --> LLM["Ollama analysis"]
    LLM --> REP["**Reports** <br/> Markdown, DOCX, HTML"]
    T2 --> REP

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class CMD entry
    class FILE,T1,T2,LLM result
    class REP focus
```

| File | Runs |
| --- | --- |
| `uart.toml` | `CT-UART-001` in Mock mode and the unit tests of the CT framework. This is also `default` |
| `all.toml` | Every Pytest CT in Mock mode and all unit tests |

```toml
# UART test. This is also the default rule.
# Run: python -m test_envs.mcp_server.ollama_workflow --command uart

[selection.pytest]
mode = "selected"  # all, selected
test_ids = ["CT-UART-001"]
fixture_mode = "mock"  # mock, hil

[selection.unittest]
mode = "selected"  # all, selected
scopes = ["ct_framework_python"]

[reports]
markdown = true
pandoc = "both"  # none, docx, html, both

[execution]
coverage = "none"  # none, terminal, html
timeout_seconds = 3600
```

| Key | Meaning |
| --- | --- |
| `[selection.pytest]` | `all` tests, or the `selected` TEST IDs, and the fixture mode |
| `[selection.unittest]` | `all` unit tests, or the `selected` scopes |
| `[reports]` | Markdown, and the Pandoc formats |
| `[execution]` | Coverage and the time limit of each test |

| Goal | How |
| --- | --- |
| Run a rule in VS Code | Task `TEST AI Agent: Ollama MCP Workflow` |
| Run a rule in a terminal | `python -m test_envs.mcp_server.ollama_workflow --command uart` |
| Add a rule | Copy `uart.toml` to `fpga.toml` and change `test_ids`. The file name is the command: `--command fpga` |
| Show a new rule in the VS Code Task | `python -m test_envs.tools.test_catalog` |

!!! note "You do not need a rule for one test"
    GitHub Issues, VS Code Testing, and the Task `TEST CASE: TEST ID` select a TEST ID directly and do not read `test_rules/`.

### config_env.json

<br/>

```json
{
  "version": 1,
  "os": "auto",
  "time": {
    "timezone": "Asia/Seoul",
    "utc_offset_hours": 9
  }
}
```

| Key | Meaning |
| --- | --- |
| `version` | Version of the file format |
| `os` | `auto`, `windows`, `linux`, or `macos`. The Task `SETUP 1: Select Operating System` writes it |
| `time.timezone`, `time.utc_offset_hours` | Name and offset of the time zone in the results |

### config_ollama.json

<br/>

```json
{
  "version": 1,
  "url": "http://127.0.0.1:11434",
  "selected_model": "deepseek-r1:7b",
  "default_prompt": "analyze the test result and provide a detailed report with recommendations for improvement.",
  "max_timeout_s": 120,
  "max_retry": 1
}
```

| Key | Meaning |
| --- | --- |
| `version` | Version of the file format |
| `url` | Address of the Ollama server |
| `selected_model` | Model for every analysis and every rule |
| `default_prompt` | Question to the model when the test has no `test_prompt` |
| `max_timeout_s`, `max_retry` | Seconds for one answer, and how often to try again |

## Inspect the current settings

<br/>

Run these commands from the repository root with the Python virtual environment active.

| Command | Effect | VS Code Task |
| --- | --- | --- |
| `python -m test_envs.tools.configuration config` | Prints the resolved configuration | `CHECK 2: Show Environment Configuration` |
| `python -m test_envs.tools.configuration check` | Also updates the environment check files | `CHECK 1: Refresh Environment Check Files` |

<br/>

| Environment variable | Purpose |
| --- | --- |
| `TEST_ENV_CONFIG` | Override the OS and time zone configuration path |
| `LOCAL_LLM_CONFIG` | Override the Ollama analysis configuration path |
| `OLLAMA_URL`, `OLLAMA_MODEL` | Override the Ollama URL and model |
| `PYTEST_HIL_ALLOW=true` | Enable HIL for every entry point: pytest CT (CLI, VS Code, GitHub), MCP requests, and the tiered pipeline's physical bench |
| `EQUIPMENT_OUTPUT_ALLOW=true` | Let the Digilent and FTDI checks drive pins or a supply. HIL permission is also needed |
| `MKDOC_UPDATE=true` | Allow MCP to update result documents under `docs/tests/` |

!!! warning "Permission flags"
    `PYTEST_HIL_ALLOW` and `MKDOC_UPDATE` default to off. Turn them on only where hardware access or documentation updates are intended.

!!! tip "Related setup"
    See [Python](../python_environment.md) for environment setup and [Ollama](../local_llm_environment.md) for model settings.

## Firmware and bench profile

<br/>

Copy `test_envs/test_pipeline/ct.example.json` to `ct.local.json` in the same folder and set the target firmware, QEMU machine, instrument addresses, and measurement limits.

!!! note "`ct.local.json` is local"
    Git ignores `ct.local.json`, so bench addresses and limits stay on each machine.

| Key | Settings |
| --- | --- |
| `firmware`, `build` | Firmware file and optional build command. When `build` is absent, the existing image is copied to the run directory. |
| `qemu.command`, `qemu.ready_line` | QEMU command arguments and the ready message expected from the firmware |
| `hil.flash`, `hil.bench` | Flash command arguments and the power, instruments, and limit definitions |

!!! info "Command arrays"
    Specify the executable and its arguments as an array.
    The runner replaces `{firmware}` with the image staged for that run.
    [Mock / QEMU / HIL](../architecture/mock-qemu-hil.md)

