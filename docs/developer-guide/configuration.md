# Configuration

<br/>

!!! abstract "Configuration"
    `test_envs/` runs the tests, and **`test_envs/configs/`** holds all of its settings.
    Change a setting here, and the next test uses it.
    [Test Equipment](../test-framework/test-equipment.md) · [Test Interface](../test-framework/test-interface.md) · [AI Agent](../test-operation/ai-agent.md)

```mermaid
flowchart LR
    YOU["**You** <br/> Edit the settings"] --> EQ["test_equipments.toml"]
    YOU --> IF["test_interface.toml"]
    YOU --> RULE["test_rules/ <br/> uart.toml, all.toml"]
    YOU --> ENV["config_env.json <br/> config_ollama.json"]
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
    class YOU entry
    class EQ,IF,RULE,ENV,HIL,MOCK,AGENT,REPORT result
    class RESULT focus
```

## Settings files

<br/>

```text
test_envs/configs/
├── test_equipments.toml     # Test equipment and USB IDs
├── test_interface.toml      # UART, USB, Network
├── test_rules/              # AI Agent rules
│   ├── uart.toml            # Default rule
│   └── all.toml             # Every test
├── config_env.json          # OS and time zone
└── config_ollama.json       # Ollama and model
```

| Format | Role | Who changes it |
| --- | --- | --- |
| **TOML** | Settings of the tests | You. A change is used in the next run |
| JSON | Settings and results that the programs read and write | The Setup and Check tasks, or you |

| File | Settings |
| --- | --- |
| **`test_equipments.toml`** | [Name and USB ID of the test equipment](#test-equipment-and-interfaces) |
| **`test_interface.toml`** | [UART, USB, and Network settings](#test-equipment-and-interfaces) |
| **`test_rules/*.toml`** | [Tests and reports of an Ollama workflow](#ollama-test-rules) |
| `config_env.json` | Execution OS and result time zone. Repository defaults are `auto` and `Asia/Seoul` |
| `config_ollama.json` | Ollama URL, model, default analysis prompt, timeout, and retries |

| Other place | Contents |
| --- | --- |
| `test_reports/checks/` | Results of the environment and Ollama checks. Git ignores them; do not edit |
| `test_envs/test_pipeline/ct.example.json` | Example profile for firmware staging, QEMU boot, flashing, and physical measurements |

## Test equipment and interfaces

<br/>

The pytest fixtures read `test_equipments.toml` and `test_interface.toml`:

| File | Settings | Used by |
| --- | --- | --- |
| `test_equipments.toml` | Name and USB ID of the Digilent and FTDI devices, for Windows and Linux | HIL equipment checks |
| `test_interface.toml` | UART baud rate, USB endpoint and packet size, Network host and port | Mock interfaces. The HIL interfaces need a target board |

=== "test_equipments.toml"

    ```toml
    [digilent]
    name = "Analog Discovery 2"
    usb_id = "0403:6014"

    [ftdi]
    name = "FT2232H"
    usb_id = "0403:6010"
    ```

=== "test_interface.toml"

    ```toml
    [uart]
    baudrate = 921600

    [usb]
    endpoint = 1
    max_packet_size = 64

    [network]
    host = "127.0.0.1"
    port = 9000
    ```

Find out which equipment of the file is connected now:

```powershell
python -m test_envs.tools.configuration.devices
```

```text
digilent: Analog Discovery 2 (0403:6014), connected: 1
ftdi: FT2232H (0403:6010), connected: 1
```

## Ollama test rules

<br/>

A rule selects the tests, the reports, and the limits of one AI Agent run.
Only `TEST AI Agent: Ollama MCP Workflow` in VS Code and the MCP tool `run_ollama_test_workflow` use the rules.
GitHub Issues and the other VS Code Tasks select a TEST ID directly.

Each file in `test_rules/` is one rule. **The file name is the command**, so a new file needs no registration.

```toml
[selection.pytest]
mode = "selected"  # all, selected
test_ids = ["CT-UART-001"]
fixture_mode = "mock"  # marker, mock, hil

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

| Goal | How |
| --- | --- |
| Run a rule | `python -m test_envs.mcp_server.ollama_workflow --command uart` |
| Add a rule | Copy `uart.toml` to `fpga.toml`, change `test_ids`, and run `--command fpga` |
| Show it in the VS Code Task | Run `python -m test_envs.tools.test_catalog` |
| Change the model | `selected_model` in `config_ollama.json`, for all rules |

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
| `EQUIPMENT_OUTPUT_ALLOW=true` | Let the Digilent output checks drive pins or the V+ supply. HIL permission is also needed |
| `MKDOC_UPDATE=true` | Allow MCP to update result documents under `docs/tests/` |

!!! warning "Permission flags"
    `PYTEST_HIL_ALLOW` and `MKDOC_UPDATE` default to off. Turn them on only where hardware access or documentation updates are intended.

!!! tip "Related setup"
    See [Python](../python_environment.md) for environment setup and [Ollama](../local_llm_environment.md) for model settings.

## Firmware and bench profile

<br/>

Copy `ct.example.json` to `ct.local.json` and set the target firmware, QEMU machine, instrument addresses, and measurement limits.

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

