# AI Agent & MCP

<br/>

!!! abstract "AI Agent & MCP"
    The AI agent uses MCP tools to inspect the local environment, list tests, and request a registered test.
    The MCP host starts `test_envs.mcp_server` on the same machine and exchanges messages over **`stdio`**, with no network port required.

```mermaid
flowchart LR
    AGENT["**AI Agent** <br/> MCP host"] -->|stdio| SERVER["test_envs.mcp_server"]
    SERVER --> ENV["get_test_envs"]
    SERVER --> LIST["get_test_list_all"]
    SERVER --> RUN["run_test_pytest <br/> run_test_unittest"]
    RUN --> OUT["**Status, Execution ID** <br/> and artifact paths"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class AGENT entry
    class RUN result
    class OUT focus
```

## Test requests

<br/>

| Step | Tool | Role |
| --- | --- | --- |
| 1 | `get_test_envs` | Check Python, Ollama, Pandoc, and execution permissions. |
| 2 | `get_test_list_all` | List registered Pytest TEST IDs, fixture modes, and Unittest scopes. |
| 3 | `run_test_pytest`, `run_test_unittest` | Run the selected test and return its status, Execution ID, and artifact paths. |
| 4 | `update_latest_result`, `update_mkdocs` | Refresh reports and converted files or publish generated Markdown to the docs tree. |

!!! warning "Allowlist and permission flags"
    The MCP server checks requests against the test catalog and its allowlist of Unittest scopes.
    HIL requires `PYTEST_HIL_ALLOW=true`, and a documentation update requires `MKDOC_UPDATE=true`.
    Each server process runs tests sequentially to keep their reports distinct.

## Registered Ollama workflows

<br/>

Each TOML file in `test_envs/configs/test_rules/` is a rule, and its file name is the command:
`all` and `uart`. `default` is `uart`. Review tests and artifact options
with `get_ollama_test_plan` before executing a rule through
`run_ollama_test_workflow`. 

!!! note "Model"
    The model must be available in Ollama. Every rule uses `selected_model` in `config_ollama.json`.

!!! info "Codex escalation"
    Ollama uses Pytest results and logs to suggest failure causes and follow-up checks.
    The report can flag low confidence, a failure classification, or repeated failures for review in Codex.

!!! tip "Next"
    [MCP setup](../mcp_environment.md) · [AI Agent operations](../test-operation/ai-agent.md) ·
    [Local AI Agent MCP example](https://jeonghunlee.github.io/local-ai-agent-mcp/index.html)

