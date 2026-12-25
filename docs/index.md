# Introduction

<br/>

!!! abstract "AI-driven Continuous Testing"
    **AI-driven Continuous Testing** brings unit tests, integration tests, and hardware validation together for embedded software.
    Run tests from **VS Code**, a **local MCP client**, or **GitHub Actions**.
    Review reports and execution history based on the saved JSON results and logs.

```mermaid
flowchart LR
    VS["**VS Code**"] --> RUN["pytest CT <br/> Unittest"]
    MCP["**AI Agent** <br/> Local MCP"] --> RUN
    GH["**GitHub** <br/> Issue / Actions"] --> RUN
    RUN --> RES["Result JSON <br/> and log"]
    RES --> REP["Markdown report <br/> Ollama analysis"]
    REP --> SITE["**MkDocs** <br/> execution history"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class VS,MCP,GH entry
    class RES,REP result
    class SITE focus
```

<br/>

| Area | Role |
|---|---|
| VS Code | Common entry point for Testing, Tasks, debugging, and environment setup |
| GitHub Actions | CI entry point for hosted Mock/unit tests and for equipment checks on a self-hosted runner |
| pytest CT | Runs TEST ID scenarios using a final `mock` or `hil` fixture mode |
| unittest | Runs function-level framework and extension tests without TEST ID or fixture mode |
| Result pipeline | Normalizes execution data and generates Markdown reports |
| MCP server | Allows an external local MCP host to discover and run allowlisted Pytest/Unittest operations through `stdio` |
| Local LLM | Analyzes pytest CT results only; it is not used for unittest |
| MkDocs | Publishes pytest and unittest Markdown and execution history |

<br/>

!!! info "VS Code Testing guide"
    [VS Code Testing](https://jeonghunlee.github.io/vscode_doc/#vscode-testing)

!!! success "AI Agent workflow based on MCP"
    Connect Codex, Ollama, and GitHub operations through MCP<br/>
    Support Local MCP execution, GitHub Issue based TEST automation,
    and documentation-first project flow<br/>
    <https://jeonghunlee.github.io/local-ai-agent-mcp/index.html>

## Where to start

<br/>

| Goal | Documentation |
| --- | --- |
| Run a first test without hardware | [Quick Start](getting-started/quick-start.md) |
| Understand the components and data flow | [System Architecture](architecture/system-architecture.md) |
| Write a test or add equipment | [Pytest](pytest_framework.md) · [Extension Guide](developer-guide/extension-guide.md) |
| Request a test in CI | [GitHub](test-operation/github-actions.md) |
| Review previous runs | [Test Results Overview](test-results/overview.md) · [Pytest Results](tests/pytest/index.md) · [Unittest Results](tests/unittest/index.md) |

!!! tip "More"
    See [Core Features](overview/core-features.md) for the full capabilities.
    [Project overview](https://jeonghunlee.github.io/project_ai.html#ai-driven-embedded-continuous-testing)

