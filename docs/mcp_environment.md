# MCP External Test Execution

<br/>

!!! abstract "MCP in this project"
    `test_envs.mcp_server` exposes the repository test pipeline to an external MCP host through the local **`stdio`** transport.
    To run tests through it, see [Test Operation: AI Agent](test-operation/ai-agent.md).

<br/>

## Exposed Tools

<br/>

Source: `test_envs/mcp_server/`

| Group | MCP tool | Purpose |
|---|---|---|
| Inspect | `get_test_envs` | Checks OS, Python/venv, Ollama/model, Pandoc, and MCP permission flags |
| Inspect | `get_test_list_pytest` | Reads `test_catalog.json` and lists Pytest TEST IDs, source paths, fixture metadata, modes, and HIL availability |
| Inspect | `get_test_list_unittest` | Lists Unittest scopes and discovered test files |
| Inspect | `get_test_list_all` | Returns the combined Pytest and Unittest inventory |
| Run | `run_test_pytest` | Runs one allowlisted Pytest CT and returns its normalized result and report paths |
| Run | `run_test_unittest` | Runs all Unittest tests, CT Framework Python, or another allowlisted extension scope |
| Run | `run_test_all` | Runs `run_test_pytest` and `run_test_unittest` sequentially |
| Rule | `get_ollama_test_plan` | Reads and validates the command-selected YAML rule registered in `test_config.json` without executing it |
| Rule | `run_ollama_test_workflow` | Runs the command-selected YAML rule's allowlisted Pytest and Unittest selections, then generates Markdown and optional DOCX/HTML reports |
| Report | `update_latest_result` | Reads the latest normalized result and log and updates Markdown or Pandoc DOCX/HTML outputs |
| Report | `update_mkdocs` | Publishes the latest generated Markdown into `docs/tests` |

<br/>

## Install

<br/>

The MCP server uses the project `.venv`. Install the project requirements:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

<br/>

## VS Code MCP

<br/>

The workspace configuration is stored in `.vscode/mcp.json`.
Open the Command Palette, run `MCP: List Servers`, and start `ai-driven-ci-ct`.

```json
{
  "servers": {
    "ai-driven-ci-ct": {
      "type": "stdio",
      "command": "${workspaceFolder}/.venv/Scripts/python.exe",
      "args": ["-m", "test_envs.mcp_server"],
      "cwd": "${workspaceFolder}",
      "env": {
        "TEST_NAME": "local_01",
        "PYTEST_HIL_ALLOW": "false",
        "MKDOC_UPDATE": "false",
        "OLLAMA_TEST_CONFIG": "${workspaceFolder}/test_envs/configs/test_config.json"
      }
    }
  }
}
```

| Environment variable | Default | Role |
|---|---|---|
| `TEST_NAME` | `local_01` | Unique server name recorded in results, such as `local_02` or `hil_lab_01` |
| `PYTEST_HIL_ALLOW` | `false` | Allows Pytest HIL execution. See [HIL Safety](#hil-safety) |
| `MKDOC_UPDATE` | `false` | Allows `update_mkdocs` to update `docs/tests` |
| `OLLAMA_TEST_CONFIG` | `test_envs/configs/test_config.json` | Maps rule commands to YAML files under `test_rules/` |

![VS Code MCP servers](./imgs/vscode_mcp_00.png)

<br/>

!!! info "GitHub MCP"
    GitHub access uses the GitHub MCP already installed and authenticated in VS Code.
    This workspace file registers only `ai-driven-ci-ct`, preventing duplicate GitHub MCP tools or conflicting server definitions.

!!! tip "Other MCP hosts"
    Any MCP host that supports `stdio` can use the same Python command and repository working directory.
    Standard output is reserved for MCP protocol messages; test process output is captured and returned in the tool result.

!!! note "Result records"
    Results created through this server record `test_request` as `mcp`.

<br/>

### Rule commands

<br/>

`OLLAMA_TEST_CONFIG` selects `test_config.json`, which maps commands such as `default`, `all`, `uart`, `usb`, and `network` to YAML files under `test_rules/`.
An AI Agent passes the command to `get_ollama_test_plan` or `run_ollama_test_workflow`.

!!! warning "Registered commands only"
    The MCP server rejects unregistered commands and any YAML target outside `test_rules/`.

| Entry | Command | Output |
|---|---|---|
| MCP tool | `run_ollama_test_workflow(command)` | Structured response with the final result paths |
| VS Code Task | `TEST AI Agent: Ollama MCP Workflow` | Progress per Pytest TEST ID and Unittest scope, then the result paths |
| CLI | `python -m test_envs.mcp_server.ollama_workflow --command <command>` | Same progress output as the VS Code Task |

<br/>

## Connection Test

<br/>

1. Run the protocol contract tests without starting a child process.

    ```powershell
    .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest/ct_framework/python/test_mcp_runner.py -k "not stdio" -vv
    ```

2. Optional: run the integration test that launches the server as an external `stdio` process.

    ```powershell
    $env:AI_CT_RUN_STDIO_TEST = "true"
    .\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest/ct_framework/python/test_mcp_runner.py -k stdio -vv
    ```

<br/>

## Result Flow

<br/>

```mermaid
flowchart TD
    HOST["**External MCP Host**"] -->|stdio| SERVER["**test_envs.mcp_server**"]
    SERVER --> PYTEST["Pytest CT"]
    SERVER --> UNITTEST["Unittest"]
    PYTEST --> RESULT["test_reports/results <br/> result JSON and log"]
    UNITTEST --> RESULT
    RESULT --> MARKDOWN["test_reports/markdown <br/> canonical Markdown"]
    MARKDOWN -. update_mkdocs .-> DOCS["**docs/tests** <br/> MkDocs test history"]
    MARKDOWN -. pandoc .-> PANDOC["test_reports/pandocs <br/> HTML or DOCX"]
    SERVER --> RESPONSE["**Structured <br/> MCP Result**"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class HOST entry
    class RESULT,MARKDOWN,PANDOC result
    class DOCS,RESPONSE focus
```

| Output | Created by |
|---|---|
| Canonical Markdown report | `markdown` report option |
| `docs/tests` pages | `update_mkdocs`, as a separate copy of the generated Markdown |
| Pandoc DOCX | `docx/reference/reference.docx` as the reference template |

!!! tip "Adding a CT case"
    The MCP Pytest allowlist is loaded from `test_programs/pytest/test_cases/test_catalog.json`.
    Adding a Python CT case requires no MCP source-code edit; run `python -m test_envs.tools.test_catalog` to register it.

!!! info "Local MCP and GitHub are separate paths"
    Local MCP remains an independent external test-control path. GitHub Issue Forms do not select Local MCP;
    Issue automation belongs to GitHub-hosted or self-hosted runners. See [GitHub Environment](github_environment.md).

<br/>

## HIL Safety

<br/>

!!! danger "Pytest HIL is disabled by default"
    Enable it only on a machine connected to the intended equipment.

    ```powershell
    $env:PYTEST_HIL_ALLOW = "true"
    .\.venv\Scripts\python.exe -m test_envs.mcp_server
    ```

!!! warning "MkDocs updates are disabled by default"
    Set `MKDOC_UPDATE=true` only when the MCP client is allowed to update `docs/tests`.

| Safeguard | Behavior |
|---|---|
| Allowlist | Accepts only the configured TEST IDs and Unittest scopes |
| No arbitrary input | Rejects arbitrary pytest paths, node IDs, and shell commands |
| Serialized calls | Runs one test call at a time to prevent report collisions |

<br/>

## Network Boundary

<br/>

!!! info "Local `stdio` only"
    The default server is local `stdio`, so it is available to external MCP applications on the same machine without opening a TCP port.
    A remotely hosted Streamable HTTP endpoint requires authentication, TLS, and runner authorization and is intentionally not enabled by this configuration.

| Remote option | Status |
|---|---|
| **SSH**: the remote MCP host runs `ssh -T user@host "… python -m test_envs.mcp_server"` | Works with the current `stdio` server |
| **HTTP**: Streamable HTTP endpoint | Planned; needs a code change, TLS, and authentication |

See [Test Operation: Remote Test through MCP](test-operation/ai-agent.md#remote-test-through-mcp) for the SSH configuration.

<br/>
