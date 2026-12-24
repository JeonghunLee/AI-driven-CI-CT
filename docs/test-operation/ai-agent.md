# AI Agent

<br/>

!!! abstract "AI Agent"
    Connect the `ai-driven-ci-ct` server in the MCP client and inspect the runtime and allowed test scopes.
    You can run a **registered YAML rule** or select an **individual test**.
    [MCP connection](../mcp_environment.md) · [Ollama setup](../local_llm_environment.md)

!!! info "One pipeline for every entry point"
    VS Code, AI Agent, and GitHub run the same allowlisted Pytest CT or Unittest pipeline.
    Each run creates **result JSON and log** files, canonical Markdown, published test history, and optional **Pandoc HTML/DOCX**.
    Tests come from the catalog or a scope; a run creates results and reports, not new test code.
    Other entry points: [VS Code](vscode.md) · [GitHub](github-actions.md)

## Flow

```mermaid
flowchart TD
    AGENT["**Codex or <br/> local AI Agent**"] --> MCP["Local ai-driven-ci-ct <br/> MCP server over stdio"]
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
    The website includes the latest 20 executions per test type.
    [Pytest Results](../tests/pytest/index.md) · [Unittest Results](../tests/unittest/index.md)
