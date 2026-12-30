# Repository Structure

<br/>

!!! abstract "Repository Structure"
    | Directory | Holds |
    | --- | --- |
    | `test_programs/` | Test logic |
    | `test_envs/` | Execution and reporting tools |
    | `test_reports/`, `docs/tests/` | Test artifacts and published results |

```mermaid
flowchart LR
    TP["**test_programs/** <br/> tests"] --> TE["test_envs/ <br/> execution and reporting"]
    TE --> TR["test_reports/ <br/> evidence"]
    TR --> DT["**docs/tests/** <br/> published results"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TP entry
    class TR result
    class DT focus
```

## Source and execution environment

<br/>

| Path | Contents |
| --- | --- |
| `test_programs/pytest/test_cases/` | CT scenarios and the generated catalog |
| `test_programs/pytest/fixtures/` | Fixtures that combine communication and measurements |
| `test_programs/pytest/test_interfaces/` | UART, USB, network, and JTAG adapters |
| `test_programs/pytest/test_equipments/` | Instrument adapters and the physical bench implementation |
| `test_programs/unittest/` | CT framework unit tests and product test extension folders |
| `test_envs/configs/` | Environment, Ollama, firmware, and bench settings |
| `test_envs/test_pipeline/` | Environment setup, tiered execution, result analysis, and reporting |
| `test_envs/mcp_server/` | MCP server, test runner, and Ollama workflow |
| `test_envs/tool_github/` | GitHub Issue request parser and result publisher |
| `test_envs/tools/` | Result normalization, log analysis, catalog, and conversion tools |

## Entry points and results

<br/>

| Path | Contents |
| --- | --- |
| `pytest.ini` | Test discovery targets and the `ct` and `hardware` markers |
| `.vscode/` | Test, task, debug, and MCP settings for VS Code |
| `.github/` | Test request forms and workflows for execution and Pages deployment |
| `test_reports/` | JSON, logs, Markdown, Pandoc conversions, and tiered test evidence |
| `docs/`, `mkdocs.yml` | Site content, navigation, and build settings |
| `docs/tests/` | Older test results on `main`, and the generated result indexes |
| `ct-result_NNNN` branches | Test results of the GitHub requests: [DB Branches](../test-results/overview.md#db-branches) |
| `docx/reference/` | Reference document for Pandoc DOCX conversion |

!!! tip "Next"
    See the [Extension Guide](extension-guide.md) to add tests, instrument adapters, and tools.
    What you may do with this project: [License](license.md).

