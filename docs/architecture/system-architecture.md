# System Architecture

<br/>

!!! abstract "System Architecture"
    AI-driven CI/CT connects **test execution**, **result analysis**, and **documentation**.
    Every entry point uses the same repository tests and result format. The TEST ID lets you compare runs of the same scenario.

```mermaid
flowchart LR
    VS["**VS Code** <br/> CLI"] --> RUN["pytest <br/> Unittest"]
    MCP["**AI Agent** <br/> Local MCP"] --> RUN
    GHA["**GitHub** <br/> Actions"] --> RUN
    RUN --> REC["Result JSON <br/> Test Log"]
    REC --> PIPE["Report <br/> Pipeline"]
    PIPE --> MD["**Markdown**"]
    MD --> DOCS["**MkDocs**"]
    MD --> PANDOC["Pandoc"]
    MD --> ISSUE["**GitHub Issue** <br/> comment"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class VS,MCP,GHA entry
    class REC,MD,PANDOC result
    class DOCS,ISSUE focus
```

<br/>

| Component | Repository path | Role |
| --- | --- | --- |
| Tests | `test_programs/` | Define CT cases, unit tests, DUT interfaces, instruments, and fixtures. |
| Environment | `.vscode/`, `test_envs/configs/` | Set up the project `.venv`, editor tasks, and runtime and analysis settings. |
| Test requests | `test_envs/mcp_server/`, `.github/workflows/` | Select the test target and environment through local MCP or GitHub Actions. |
| Analysis and reporting | `test_envs/test_pipeline/`, `test_envs/tools/` | Analyze JSON results and logs, then generate Markdown and derivative reports. |
| Artifacts and history | `test_reports/`, `docs/tests/` | Store test evidence and published results. |

!!! info "Firmware runner"
    A dedicated firmware runner combines host unit tests, Mock HAL, QEMU boot, and optional measurements on hardware.
    See the [Test Pipeline](test-pipeline.md) and [Mock / QEMU / HIL](mock-qemu-hil.md) for stage criteria and evidence.

