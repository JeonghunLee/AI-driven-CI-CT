# Local LLM Environment

<br/>

!!! abstract "Ollama in this project"
    The Local LLM integration uses **Ollama** to analyze **Pytest CT** results.
    Unittest reports do not use the Local LLM.
    Create the Python environment first. See [Python Environment](python_environment.md).

![Ollama Local LLM](imgs/ollama_llm_00.png)

<br/>

## Local LLM Usage

<br/>

| Item | Current value |
|---|---|
| Runtime | Ollama |
| Default endpoint | `http://127.0.0.1:11434` |
| Default model | `deepseek-r1:7b` |
| Analysis target | Pytest CT result and logs |
| Unittest analysis | Not used |
| Configuration | `test_envs/configs/config_ollama.json` |
| Runtime status | `test_envs/configs/check_ollama.json` → `ollama` |
| Analysis log | `test_reports/local_llm/<execution-id>_local_llm.log` |

<br/>

## Pytest Analysis

<br/>

```mermaid
flowchart TD
    INPUT["**Pytest CT result** <br/> and execution log"] --> PARSE["Normalize result <br/> and parse log evidence"]
    PARSE --> PROMPT["Select test prompt <br/> or default prompt"]
    PROMPT --> GENERATE["POST /api/generate <br/> to the configured Ollama model"]
    GENERATE --> VALIDATE{"Structured response <br/> valid?"}
    VALIDATE -->|Yes| REPORT["**Write** Local LLM log <br/> and Pytest Markdown report"]
    VALIDATE -->|No, retries left| GENERATE
    VALIDATE -->|No, all attempts failed| FALLBACK["Deterministic <br/> fallback analysis"]
    FALLBACK --> REPORT

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class INPUT entry
    class FALLBACK result
    class REPORT focus
```

| Prompt source | Priority |
|---|---:|
| Non-empty CT marker `test_prompt` | 1 |
| `ollama.default_prompt` | 2 |

<br/>

!!! info "What the model receives and returns"
    The analyzer sends normalized test data, extracted errors, warnings, important log lines, and an optional source diff.
    The model must return structured JSON containing summary, classification, confidence, warnings, failure analysis,
    source review, recommendations, and escalation status.

<br/>

### Retry and Fallback

<br/>

| Condition | Behavior |
|---|---|
| Ollama response is valid | Use the Local LLM analysis |
| Request or response validation fails | Retry up to `max_retry` times after the initial attempt |
| All attempts fail | Generate a deterministic fallback analysis |
| Ollama is unavailable | Preserve report generation through the fallback |

!!! note "Attempts"
    With the current `max_retry: 3`, the analyzer can make up to four total attempts.

<br/>

## Configuration and Status

<br/>

### Ollama Configuration

<br/>

Source: `test_envs/configs/config_ollama.json`

```json
{
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "selected_model": "deepseek-r1:7b",
    "default_prompt": "analyze the test result and provide a detailed report with recommendations for improvement.",
    "max_timeout_s": 20,
    "max_retry": 3
  }
}
```

| Field | Role |
|---|---|
| `url` | Ollama API endpoint |
| `selected_model` | Model used for pull and analysis |
| `default_prompt` | Fallback when the CT has no `test_prompt` |
| `max_timeout_s` | Timeout for each analysis request |
| `max_retry` | Additional attempts after the first failure |

!!! tip "Environment overrides"
    `OLLAMA_URL` and `OLLAMA_MODEL` override the configured endpoint and model for the current process.

<br/>

### Ollama Status

<br/>

Source: `test_envs/configs/check_ollama.json`

| Field | Meaning |
|---|---|
| `installed` | Ollama executable was found |
| `executable` | Resolved executable path |
| `version` | Ollama version output |
| `available` | The configured `/api/tags` endpoint responded |
| `endpoint` | Configured Ollama URL |
| `selected_model` | Model selected in project configuration |
| `selected_model_installed` | Selected model exists in the Ollama inventory |
| `supported_models` | Model inventory returned by Ollama |

!!! warning "Generated file"
    Refresh this generated status instead of editing `check_ollama.json` manually.

<br/>

## Runtime Inspection

<br/>

| Purpose | Command |
|---|---|
| Show the selected endpoint and model | `.\.venv\Scripts\python.exe -m test_envs.tools.local_llm config` |
| Show endpoint availability and installed models | `.\.venv\Scripts\python.exe -m test_envs.tools.local_llm status` |
| Refresh the complete project environment status | `.\.venv\Scripts\python.exe -m test_envs.tools.configuration check` |

On Linux and macOS, use `./.venv/bin/python` instead of `.\.venv\Scripts\python.exe`.

<br/>

## VS Code Usage

<br/>

| VS Code entry | Purpose |
|---|---|
| `SETUP 3: Install Ollama and Local LLM` | Installs or detects Ollama and pulls the selected model |
| `CHECK 1: Refresh Environment Check Files` | Refreshes Python status in `check_envs.json` and Ollama status in `check_ollama.json` |
| `CHECK 3: Run Ollama Server (Foreground)` | Runs the local Ollama server in its Task terminal |

!!! info "Foreground server"
    The server Task is deliberately foreground-owned. Stopping or closing that Task stops the process it owns.
    No hidden background-server lifecycle is managed by the repository.

See [VS Code Environment](vscode_environment.md) for the corresponding Run and Debug and Run Tasks configuration.

<br/>

## Output and Logs

<br/>

| Output | Location | Scope |
|---|---|---|
| Local LLM request log | `test_reports/local_llm/<execution-id>_local_llm.log` | Pytest only |
| Generated Markdown | `test_reports/markdown/pytest/test_cases/` | Pytest reports processed with Local LLM analysis |
| Published MkDocs result | `docs/tests/pytest/` | Pytest result pages |

!!! note "Local LLM log contents"
    The log records the execution ID, TEST ID, model, endpoint, timeout, retry count, effective prompt,
    each attempt, and fallback source when used.

<br/>

## Usage Rules

<br/>

| Rule | Reason |
|---|---|
| Create `.venv` before Local LLM setup | Setup and analysis tools run with project Python |
| Configure the model in `config_ollama.json` | Model selection is project-owned |
| Run the local server before pulling or analyzing | `/api/tags`, `/api/pull`, and `/api/generate` require a reachable endpoint |
| Keep the server in the foreground Task | Process ownership and shutdown remain visible |
| Use Local LLM analysis only for Pytest | This is the currently implemented reporting path |
| Keep generated logs out of source control | Report outputs are runtime artifacts |

<br/>

## Troubleshooting

<br/>

| Symptom | Check |
|---|---|
| Ollama executable not found | Run the setup command and verify the OS installer is available |
| `Ollama is not reachable` | Start the foreground server and verify `ollama.url` |
| Selected model is missing | Run model setup again to pull `selected_model` |
| Status reports `available: false` | Verify the server and `/api/tags` endpoint |
| Analysis uses `deterministic-fallback` | Inspect the execution-specific Local LLM log for request or validation errors |
| Requests time out | Check model size, system resources, and `max_timeout_s` |

<br/>

## Environment Installation

<br/>

### Requirements

<br/>

| Requirement | Purpose |
|---|---|
| Project `.venv` | Runs the setup and Local LLM tools |
| Supported OS configuration | Selects the platform installer |
| Network access | Installs Ollama and pulls the configured model |
| Local endpoint access | Connects to Ollama through HTTP |
| Windows `winget` | Automatic Windows installation |
| macOS Homebrew | Automatic macOS installation |
| Linux `sh` | Runs the downloaded Ollama installer |

<br/>

### OS Installers

<br/>

| OS | Automatic installation path |
|---|---|
| Windows | `winget install --id Ollama.Ollama --exact` |
| macOS | `brew install ollama` |
| Linux | Download and run `https://ollama.com/install.sh` with `sh` |

!!! warning "Local endpoint only"
    The installer is used only when the configured endpoint is local and an Ollama executable cannot be found.
    A remote Ollama endpoint is never installed or started by this project.

<br/>

### Install Steps

<br/>

=== "Windows PowerShell"

    1. Start the local server in a dedicated foreground terminal and keep it running.

        ```powershell
        .\.venv\Scripts\python.exe -m test_envs.test_pipeline.environment_setup serve --platform config
        ```

    2. In another terminal, install or update the selected model.

        ```powershell
        .\.venv\Scripts\python.exe -m test_envs.test_pipeline.environment_setup ollama --platform config
        ```

    3. Refresh the environment status.

        ```powershell
        .\.venv\Scripts\python.exe -m test_envs.tools.configuration check
        ```

=== "Linux and macOS"

    1. Start the local server in a dedicated foreground terminal and keep it running.

        ```bash
        ./.venv/bin/python -m test_envs.test_pipeline.environment_setup serve --platform config
        ```

    2. In another terminal, install or update the selected model.

        ```bash
        ./.venv/bin/python -m test_envs.test_pipeline.environment_setup ollama --platform config
        ```

    3. Refresh the environment status.

        ```bash
        ./.venv/bin/python -m test_envs.tools.configuration check
        ```

<br/>

### Installation Flow

<br/>

```mermaid
flowchart TD
    CONFIG["**Resolve settings** <br/> config_env.json OS <br/> config_ollama.json Ollama"] --> VERIFY["Verify configured OS <br/> matches the host OS"]
    VERIFY --> LOCATE{"Ollama <br/> executable found?"}
    LOCATE -->|No, local endpoint| INSTALL["Install Ollama <br/> with the OS installer"]
    LOCATE -->|Yes| SERVE["Run the Ollama server <br/> in the foreground"]
    INSTALL --> SERVE
    SERVE --> TAGS["Read /api/tags <br/> model inventory"]
    TAGS --> PULL["**Pull** selected_model <br/> through /api/pull"]
    PULL --> CHECK["**Refresh** <br/> check_envs.json <br/> check_ollama.json"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class CONFIG entry
    class PULL result
    class CHECK focus
```

<br/>

## Full Local LLM Structure

<br/>

??? example "Local LLM files"

    ```text
    test_envs/
    ├── configs/
    │   ├── config_env.json             # Selected OS and timezone
    │   ├── config_ollama.json          # Endpoint, model, prompt, timeout, and retry
    │   ├── check_envs.json             # OS and Python runtime status
    │   └── check_ollama.json           # Ollama executable, server, and model inventory status
    ├── test_pipeline/
    │   └── environment_setup.py        # Install Ollama, run server, and pull model
    └── tools/
        ├── local_llm/
        │   ├── __init__.py             # Runtime status and LocalLLMAnalyzer
        │   └── __main__.py             # config and status CLI
        ├── log_parser/                 # Extracts errors, warnings, and important logs
        ├── result_normalizer/          # Provides normalized ResultRecord input
        └── test_result/                # Connects results, analysis, and reporting

    test_reports/
    ├── local_llm/                      # Per-execution Local LLM logs
    └── markdown/pytest/test_cases/     # Generated Pytest Markdown

    docs/
    └── tests/pytest/                   # Published Pytest result pages
    ```

<br/>
