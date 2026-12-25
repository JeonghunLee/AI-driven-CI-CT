# Configuration

<br/>

!!! abstract "Configuration"
    Project configuration lives under **`test_envs/configs/`**.
    The environment, Ollama workflow rules, and firmware and hardware profiles have separate files.

<br/>

| File | Settings |
| --- | --- |
| `config_env.json` | Execution OS and result time zone. Repository defaults are `auto` and `Asia/Seoul`. |
| `config_ollama.json` | Ollama URL, model, default analysis prompt, timeout, and retries |
| `test_config.json` | Maps commands such as `default`, `all`, `uart`, `usb`, and `network` to Ollama rule files |
| `test_equipments.toml` | [Name and USB ID of the test equipment](#test-equipment-and-interfaces) |
| `test_interface.toml` | [UART, USB, and Network settings](#test-equipment-and-interfaces) |
| `test_rules/*.yaml` | Tests and reports to include in an Ollama workflow |
| `ct.example.json` | Example profile for firmware staging, QEMU boot, flashing, and physical measurements |
| `check_envs.json`, `check_ollama.json` | Environment and Ollama check results |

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
| `OLLAMA_TEST_CONFIG` | Override the Ollama workflow command map path |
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

