# Python Environment

<br/>

!!! abstract "Python in this project"
    The project uses **system Python** for initial setup and the project-local **`.venv`** for normal test and report execution.
    Ollama and the Local LLM are installed separately. See [Local LLM Environment](local_llm_environment.md).

<br/>

## Python Usage

<br/>

| Stage | Python | Purpose |
|---|---|---|
| OS selection | System Python | Selects the host OS before `.venv` is required |
| Virtual environment creation | System Python | Creates `.venv` and installs project dependencies |
| Pytest and Unittest | Project Python | Runs tests in an isolated environment |
| Environment and report tools | Project Python | Runs `test_envs.tools.*` modules |
| VS Code Testing | Project Python | Discovers and executes tests through pytest |

<br/>

| OS | Project Python |
|---|---|
| Windows | `.venv/Scripts/python.exe` |
| Linux | `.venv/bin/python` |
| macOS | `.venv/bin/python` |

<br/>

## VS Code Usage

<br/>

| VS Code entry | Interpreter | Operation |
|---|---|---|
| `SETUP 1: Select Operating System` | System Python | Selects the OS through the matching Task |
| `SETUP 2: Install Python Virtual Environment` | System Python | Creates `.venv` through the matching Task |
| `SETUP 3: Install Ollama and Local LLM` | Project Python | Installs the Local LLM environment after `.venv` exists |
| VS Code Testing | Project Python | Discovers pytest and unittest tests through pytest |
| Report Tasks | Project Python | Generates Markdown, MkDocs, HTML, and DOCX reports |

<br/>

VS Code uses `python.defaultInterpreterPath` from `.vscode/settings.json`.

| OS | VS Code interpreter setting |
|---|---|
| Windows | `${workspaceFolder}/.venv/Scripts/python.exe` |
| Linux | `${workspaceFolder}/.venv/bin/python` |
| macOS | `${workspaceFolder}/.venv/bin/python` |

<br/>

!!! note "Terminal activation is disabled"
    `python.terminal.activateEnvironment` is `false`.
    Use the explicit project Python path or activate `.venv` manually when needed.

See [VS Code Environment](vscode_environment.md) for Settings, Run and Debug, Run Tasks, and Testing configuration.

<br/>

## Configuration and Status

<br/>

### config_env.json and config_ollama.json

<br/>

| File | Stores |
|---|---|
| `test_envs/configs/config_env.json` | Selected OS and timezone |
| `test_envs/configs/config_ollama.json` | Ollama endpoint, model, prompt, timeout, and retry configuration |

| Key | Role |
|---|---|
| `version` | Configuration schema version |
| `os` | Platform used by environment setup |
| `time` | Report timezone and UTC offset |
| `ollama` | Local LLM endpoint, model, prompt, timeout, and retry settings |

<br/>

### check_envs.json

<br/>

`test_reports/checks/check_envs.json` records detected OS and Python runtime status.
Ollama status is written separately to `test_reports/checks/check_ollama.json`.

| Section | Recorded status |
|---|---|
| `generated_at` | Time of the latest environment check |
| `os` | Configured OS, detected OS, and host platform name |
| `python` | Installation status, executable path, and version |
| `ollama` | Executable, endpoint, selected model, and installed models |

<br/>

!!! warning "Generated files"
    Both check files are generated data.
    Change `config_env.json` or `config_ollama.json` and rerun the check command instead of editing them manually.

<br/>

## Usage Rules

<br/>

| Rule | Reason |
|---|---|
| Run commands from the repository root | `test_envs` imports and repository-relative paths depend on it |
| Use system Python for Setup 1 and Setup 2 | The project environment may not exist yet |
| Use `.venv` Python after setup | Keeps project dependencies isolated from global packages |
| Keep `.venv` out of Git | It is reproducible from `requirements.txt` |
| Do not manually edit `check_envs.json` or `check_ollama.json` | They are regenerated from detected runtime state |

<br/>

## Troubleshooting

<br/>

| Symptom | Check |
|---|---|
| `No module named test_envs` | Run the command from the repository root |
| Configured platform does not match host | Set `os` to `auto` or the current host OS |
| `.venv` Python is missing | Run Setup 2 with system Python |
| pip installation fails | Verify network access and `requirements.txt` |
| `Invalid VS Code settings` during OS selection | The configuration tool currently reads `.vscode/settings.json` with a strict JSON parser; JSONC comments are not accepted |
| Test discovery imports fail | Verify the project interpreter and workspace root |

<br/>

## Environment Installation

<br/>

### Requirements

<br/>

| Requirement | Purpose |
|---|---|
| System Python | Provides `venv` and `ensurepip` |
| Repository root | Contains `requirements.txt` and `test_envs/` |
| Network access | Downloads missing Python packages |
| Windows PowerShell | Runs the Windows commands below |

<br/>

### Install Steps

<br/>

Run each command from the repository root.

=== "Windows PowerShell"

    1. Select the operating system.

        ```powershell
        python -m test_envs.tools.configuration select-os
        ```

    2. Create or update `.venv`.

        ```powershell
        python -m test_envs.test_pipeline.environment_setup python --platform config
        ```

    3. Verify project Python.

        ```powershell
        .\.venv\Scripts\python.exe --version
        ```

    4. Refresh environment status.

        ```powershell
        .\.venv\Scripts\python.exe -m test_envs.tools.configuration check
        ```

    5. Verify test discovery.

        ```powershell
        .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider --collect-only
        ```

=== "Linux and macOS"

    1. Select the operating system.

        ```bash
        python3 -m test_envs.tools.configuration select-os
        ```

    2. Create or update `.venv`.

        ```bash
        python3 -m test_envs.test_pipeline.environment_setup python --platform config
        ```

    3. Refresh environment status.

        ```bash
        ./.venv/bin/python -m test_envs.tools.configuration check
        ```

!!! tip "Non-interactive OS selection"
    Skip the prompt with `set-os`, for example on Windows:

    ```powershell
    python -m test_envs.tools.configuration set-os --os windows
    ```

<br/>

### Installation Flow

<br/>

`test_envs.test_pipeline.environment_setup python` performs these operations:

```mermaid
flowchart TD
    START["**environment_setup python**"] --> PLATFORM["Resolve <br/> configured platform"]
    PLATFORM --> VERIFY{"Configured OS <br/> matches host OS?"}
    VERIFY -->|Yes| VENV["Create .venv <br/> when missing"]
    VENV --> PIP["ensurepip --upgrade <br/> Upgrade pip"]
    PIP --> REQ["**Install** <br/> requirements.txt"]
    REQ --> CHECK["**Refresh** <br/> check_envs.json <br/> check_ollama.json"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class START entry
    class REQ result
    class CHECK focus
```

!!! info "Safe to rerun"
    An existing `.venv` is reused. The command still installs `requirements.txt` again, so it can be rerun after dependency changes.

<br/>

### Installed Packages

<br/>

| Requirement | Purpose |
|---|---|
| `pytest` | Runs CT and unit tests |
| `pytest-cov` | Produces Python coverage data |
| `mkdocs` | Builds and serves documentation |
| `mkdocs-material` | Provides the documentation theme |
| `mkdocs-mermaid2-plugin` | Renders Mermaid diagrams |
| `pyserial` | Supports UART interfaces |
| `pyusb` | Supports USB interfaces |

The authoritative package versions are defined in `requirements.txt`.

<br/>

## Full test_envs Structure

<br/>

??? example "test_envs, test_programs, and test_reports"

    ```text
    test_envs/
    ├── configs/
    │   ├── config_env.json             # Selected OS and timezone
    │   ├── config_ollama.json          # Ollama settings
    │   ├── test_equipments.toml        # Test equipment and USB IDs
    │   ├── test_interface.toml         # UART, USB, Network settings
    │   └── test_rules/                 # AI Agent TOML rules
    ├── mcp_server/                     # MCP server and Ollama workflow
    ├── tool_github/
    │   ├── github_reporter/            # GitHub Issue result reporting
    │   ├── issue_parser.py             # GitHub Issue request parsing
    │   ├── latency.py                  # Request latency
    │   ├── group_page.py               # Result page of a group request
    │   └── result_site.py              # DB Branches and the site
    ├── test_pipeline/
    │   ├── environment_setup.py        # Python and Ollama setup
    │   ├── pipeline.py                 # Test result analysis and report pipeline
    │   ├── tiered.py                   # Tiered runner
    │   └── tiered_analysis.py          # Analysis of a failed tiered run
    └── tools/
        ├── capture_svg/                # SVG captures of the measurements
        ├── configuration/              # config, check, set-os, and select-os
        ├── extension_runner.py         # Future extension execution
        ├── extensions/                 # Extension modules
        ├── local_llm/                  # Local LLM client and status
        ├── test_catalog/               # Pytest TEST ID catalog
        ├── test_result/                # Pending-result processing
        ├── mkdocs_reporter/            # MkDocs Markdown publishing
        ├── pandoc_reporter/            # HTML, DOCX, and PDF conversion
        ├── result_normalizer/          # Common result model
        ├── codex_escalation/
        └── log_parser/

    test_programs/
    ├── fixtures/
    │   └── junit.xml                   # Shared result fixture
    ├── pytest/
    │   ├── conftest.py                 # TEST ID and mock/hil normalization
    │   ├── fixtures/                   # Equipment/interface combinations
    │   ├── test_cases/                 # CT test cases and test_catalog.json
    │   ├── test_equipments/
    │   │   ├── fpga/{mock,hil}/
    │   │   ├── saleae/{mock,hil}/
    │   │   ├── digilent/{mock,hil}/
    │   │   └── ftdi/{mock,hil}/
    │   └── test_interfaces/
    │       ├── usb/{mock,hil}/
    │       ├── uart/{mock,hil}/
    │       ├── jtag/{mock,hil}/
    │       └── network/{mock,hil}/
    └── unittest/
        ├── conftest.py                 # Unittest result normalization
        ├── ct_framework/python/        # Current Python framework tests
        ├── python/
        ├── c_cpp/
        ├── firmware/
        └── common/

    test_reports/
    ├── results/{pytest/test_cases,unittest}/  # Result JSON and execution logs
    ├── markdown/{pytest/test_cases,unittest}/ # Generated Markdown reports
    ├── pandocs/{pytest/test_cases,unittest}/  # Generated HTML, DOCX, or PDF
    └── local_llm/                             # Local LLM analysis artifacts
    ```

!!! note "`{mock,hil}`"
    Each listed equipment or interface provides separate `mock/` and `hil/` implementations.
    Pytest CT execution ultimately resolves to one of these two modes.

<br/>
