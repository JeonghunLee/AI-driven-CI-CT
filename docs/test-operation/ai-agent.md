# AI Agent

<br/>

!!! abstract "AI Agent"
    Connect the `ai-driven-ci-ct` server in the MCP client and inspect the runtime and allowed test scopes.
    You can run a **registered YAML rule** or select an **individual test**.
    [MCP connection](../mcp_environment.md) · [Ollama setup](../local_llm_environment.md)

!!! success "AI Agent = Remote Test through MCP"
    The person gives the request to the AI Agent; the agent **checks the environment, runs the test, and reads the result through MCP**.
    Nobody has to operate the test machine or VS Code for the run.
    Install one MCP test server per test machine and give each a unique `TEST_NAME`, such as `local_01` or `hil_lab_01`,
    so every result shows which machine ran it.

!!! warning "`stdio` needs SSH or HTTP for a remote machine"
    The MCP server uses `stdio`. To reach a test machine from another PC, connect through **SSH** (supported now)
    or **HTTP** (planned). See [Remote Test through MCP](#remote-test-through-mcp).

!!! info "One pipeline for every entry point"
    VS Code, AI Agent, and GitHub run the same allowlisted Pytest CT or Unittest pipeline.
    Each run creates **result JSON and log** files, canonical Markdown, published test history, and optional **Pandoc HTML/DOCX**.
    Tests come from the catalog or a scope; a run creates results and reports, not new test code.

    | Entry point | Test type | How the test reaches the test machine |
    | --- | --- | --- |
    | VS Code | Local | The person runs it in the workspace |
    | AI Agent | **Remote** | Through **MCP** over SSH (or HTTP, planned): the agent requests and runs the test |
    | GitHub | **Remote** | Through a **self-hosted runner**: an Issue or manual run sends the test |

    Other entry points: [VS Code](vscode.md) · [GitHub](github-actions.md)

## Flow

```mermaid
flowchart TD
    AGENT["**Codex or <br/> local AI Agent**"] -->|Remote Test| MCP["**ai-driven-ci-ct <br/> MCP server** <br/> stdio"]
    MCP --> ENV["get_test_envs"]
    ENV --> PATH{"Request type"}
    PATH -->|Individual test| LIST["get_test_list_all"]
    LIST --> SELECT["**Select an allowlisted** <br/> TEST ID or Unittest scope"]
    SELECT --> RUN["run_test_pytest <br/> run_test_unittest"]
    PATH -->|Registered rule| PLAN["get_ollama_test_plan"]
    PLAN --> WORKFLOW["run_ollama_test_workflow"]
    RUN --> RESULT["**Normalized results** <br/> and logs"]
    WORKFLOW --> RESULT
    RESULT --> RESPONSE["**Structured status** <br/> and artifact paths"]
    RESULT -->|Report requested| REPORT["Markdown and optional <br/> HTML or DOCX"]
    REPORT --> RESPONSE

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class AGENT entry
    class RESULT,REPORT result
    class SELECT,RESPONSE focus
```

| Stage | MCP operation |
| --- | --- |
| **Check readiness** | `get_test_envs` reports Python, Ollama, Pandoc, and permission status. |
| **Run an individual test** | Choose a TEST ID or Unittest scope from `get_test_list_all` and call the corresponding run tool. |
| **Run a registered rule** | Preview a rule such as `uart`, `usb`, or `network` with `get_ollama_test_plan` and execute it with `run_ollama_test_workflow`. |
| **Review or publish** | Read the returned status and artifact paths. HIL requires `PYTEST_HIL_ALLOW=true` and a compatible fixture. Updating `docs/tests/` through `update_mkdocs` requires `MKDOC_UPDATE=true`. |

## Remote Test through MCP

<br/>

The MCP server speaks **`stdio`**, so the process that starts it must run on the test machine.
To make the AI Agent a **server-based Remote Test**, connect the agent's machine to the test machine with **SSH** or **HTTP**.

```mermaid
flowchart LR
    AGENT["**AI Agent** <br/> MCP host <br/> agent's PC"] -->|SSH <br/> stdio tunnel| SSH["sshd <br/> test machine"]
    AGENT -.->|HTTP + TLS <br/> Planned| HTTP["Streamable HTTP <br/> endpoint"]
    SSH --> SERVER["**ai-driven-ci-ct <br/> MCP server**"]
    HTTP -.-> SERVER
    SERVER --> BENCH["Test machine <br/> .venv · equipment"]
    BENCH --> RES["**Result** <br/> TEST_NAME = hil_lab_01"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class AGENT entry
    class SERVER,BENCH result
    class RES focus
```

| Connection | Status | How it works | Needs |
| --- | --- | --- | --- |
| Local `stdio` | Supported | The MCP host runs on the test machine and starts the server directly | Nothing extra |
| **SSH** | **Supported, no code change** | The MCP host on the agent's PC runs `ssh`, which starts the server on the test machine; `stdio` travels inside SSH | SSH server on the test machine, key-based login |
| **HTTP** | Planned | The server listens as a Streamable HTTP endpoint and the agent connects over the network | Code change, TLS, authentication, firewall rules |

### SSH

<br/>

Register the remote server in the MCP host on the agent's PC. The host starts `ssh` as the server command:

=== "Linux test machine"

    ```json
    {
      "servers": {
        "ai-driven-ci-ct-hil-lab-01": {
          "type": "stdio",
          "command": "ssh",
          "args": [
            "-T", "ci@hil-lab-01",
            "cd ~/AI-driven-CI-CT && TEST_NAME=hil_lab_01 PYTEST_HIL_ALLOW=false MKDOC_UPDATE=false ./.venv/bin/python -m test_envs.mcp_server"
          ]
        }
      }
    }
    ```

=== "Windows test machine"

    ```json
    {
      "servers": {
        "ai-driven-ci-ct-hil-lab-01": {
          "type": "stdio",
          "command": "ssh",
          "args": [
            "-T", "ci@hil-lab-01",
            "powershell -NoProfile -Command \"cd D:\\AI-driven-CI-CT; $env:TEST_NAME='hil_lab_01'; .\\.venv\\Scripts\\python.exe -m test_envs.mcp_server\""
          ]
        }
      }
    }
    ```

| Rule | Reason |
| --- | --- |
| Use key-based login (`ssh-agent` or a key file) | The MCP host cannot answer a password prompt |
| Pass `-T` (no terminal) | A terminal would add control characters to `stdout`, which carries MCP messages |
| Keep login scripts quiet | Any banner or `echo` in the shell profile breaks the MCP stream |
| Set `TEST_NAME` per machine | Each result records which machine ran it |
| Set the permission flags on the test machine | `PYTEST_HIL_ALLOW` and `MKDOC_UPDATE` stay under the bench owner's control |

!!! tip "Check the connection first"
    Run the same `ssh -T …` command in a terminal. It should print nothing and wait for input; press `Ctrl+C` to stop it.
    Any text printed before that comes from the login shell and must be removed.

### HTTP (Planned)

<br/>

!!! warning "Not enabled yet"
    `test_envs/mcp_server/__main__.py` starts the server with `mcp.run()`, which uses `stdio`.
    The Python MCP SDK also provides a Streamable HTTP transport, but this repository does not enable it.

An HTTP endpoint needs all of the following before it is safe to expose:

| Requirement | Why |
| --- | --- |
| Run the server with the Streamable HTTP transport | Replaces `stdio` with a network endpoint |
| TLS, for example behind a reverse proxy | MCP messages include test results and environment details |
| Authentication on every request | The endpoint can start tests, and HIL when allowed |
| Network limits (VPN, firewall, allowlist) | Keeps the bench off the open internet |
| One server per bench with its own `TEST_NAME` | Results stay traceable to the machine |

!!! info "SSH or self-hosted runner?"
    SSH and HTTP make the **AI Agent** remote. For remote tests requested from **GitHub Issues**, use a
    [self-hosted runner](github-actions.md#self-hosted-runners) instead; it needs no inbound port on the test machine.

## Run a registered rule

1. Use `get_test_envs` to check the Python virtual environment, Ollama server, and model status.
2. Pass `uart`, `usb`, `network`, `all`, or `default` to `get_ollama_test_plan`.
   Check the test target, fixture mode, and report formats.
3. Call `run_ollama_test_workflow` with the same command.
   Inspect the returned status and result paths for each test.

!!! warning "Before running a rule"
    Start the Ollama server and install the selected model.
    The YAML `agent.model` must match `selected_model` in `config_ollama.json`.
    The rules are selected in `test_envs/configs/test_config.json`.

[Configuration](../developer-guide/configuration.md)

VS Code offers the same rules through `TEST AI Agent: Ollama MCP Workflow`.
With `.venv` active, use the following command for the UART rule.

```sh
python -m test_envs.mcp_server.ollama_workflow --command uart
```

## Run an individual test

Use `get_test_list_all` to find eligible tests.
Pass a TEST ID to `run_test_pytest` or a scope to `run_test_unittest`.
For UART CT without hardware, use `test_id="CT-UART-001"` and `fixture_mode="mock"`.

Pytest reports include Ollama analysis and use a rule-based summary if the analysis request fails.
Unittest reports aggregate statuses by test function.
[Report Pipeline](../architecture/report-pipeline.md)

!!! warning "Permission flags"
    | Flag | Required for |
    | --- | --- |
    | `PYTEST_HIL_ALLOW=true` | MCP HIL runs. The selected fixture also needs a hardware implementation |
    | `MKDOC_UPDATE=true` | `update_mkdocs` publishing results to `docs/tests/` |

[Mock / QEMU / HIL](../architecture/mock-qemu-hil.md)

!!! success "Browse published test results"
    The website includes the latest 20 executions per test type and all results of GitHub requests.
    [Pytest Results](../tests/pytest/index.md) · [Unittest Results](../tests/unittest/index.md)
