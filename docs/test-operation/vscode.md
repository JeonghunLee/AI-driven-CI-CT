# VS Code

<br/>

!!! abstract "VS Code"
    Open the repository root in VS Code and select the workspace's `.venv` as the Python interpreter.
    VS Code runs this project in three ways: **Tasks**, **Run and Debug**, and **Testing**.
    [VS Code setup](../vscode_environment.md)

| Feature | How to open | Defined in | Use it for |
| --- | --- | --- | --- |
| Tasks | `Ctrl+Shift+P` → **Tasks: Run Task** | `.vscode/tasks.json` | Setup, checks, CT runs with a TEST ID or fixture mode, reports, MkDocs |
| Run and Debug | **Run and Debug** view (`Ctrl+Shift+D`) | `.vscode/launch.json` | Running setup and report tools under the debugger |
| Testing | **Testing** view (beaker icon) | `.vscode/settings.json` | Running or debugging single Pytest CT and Unittest nodes |

!!! info "One pipeline for every entry point"
    VS Code, AI Agent, and GitHub run the same allowlisted Pytest CT or Unittest pipeline.
    Each run creates **result JSON and log** files, canonical Markdown, published test history, and optional **Pandoc HTML/DOCX**.
    Tests come from the catalog or a scope; a run creates results and reports, not new test code.

    | Entry point | Test type | How the test reaches the test machine |
    | --- | --- | --- |
    | VS Code | Local | The person runs it in the workspace |
    | AI Agent | **Remote** | Through **MCP** over SSH (or HTTP, planned): the agent requests and runs the test |
    | GitHub | **Remote** | Through a **self-hosted runner**: an Issue or manual run sends the test |

    Other entry points: [AI Agent](ai-agent.md) · [GitHub](github-actions.md)

## Flow

```mermaid
flowchart TD
    EDITOR["**VS Code**"] --> TESTING["VS Code Testing <br/> Run and Debug"]
    EDITOR --> TASKS["VS Code Tasks <br/> TEST ID and fixture mode"]
    TESTING --> CT["Pytest CT <br/> Operation"]
    TESTING --> UNIT["Unittest <br/> Operation"]
    TASKS --> CT
    CT --> CT_RESULT["**Pytest CT result** <br/> JSON and test log"]
    UNIT --> UNIT_RESULT["**Unittest result** <br/> JSON and test log"]
    CT_RESULT --> ANALYSIS["Local LLM <br/> Ollama analysis"]
    ANALYSIS --> REPORT["**MarkdownReporter** <br/> test_envs/tools/mkdocs_reporter"]
    UNIT_RESULT --> REPORT
    REPORT -->|Publish to <br/> docs/tests| MKDOCS["**MkDocs** <br/> test history"]
    REPORT -->|Pandoc <br/> report task| PANDOC["HTML or DOCX"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class EDITOR entry
    class CT_RESULT,UNIT_RESULT,PANDOC result
    class MKDOCS focus
```

| Stage | VS Code operation |
| --- | --- |
| **Select and run** | Use **Testing** to run or debug CT and Unittest cases. Use `TEST CASE: ALL` or `TEST CASE: TEST ID` to choose CT coverage by case and set the fixture mode. |
| **Generate and publish Markdown** | Run `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` to process pending results and copy the reports to `docs/tests/`. Pytest CT reports include analysis. Unittest reports summarize function results. |
| **Convert reports** | Run a `REPORT-Pandoc` task to convert the latest Markdown report to HTML or DOCX. |

## Tasks

Choose a task in **Tasks: Run Task**.
Tasks that need a TEST ID, fixture mode, or rule ask for it in a pick list.
[Task configuration details](../vscode_environment.md#run-tasks)

### Setup and check

Run these once, and after a change of the environment:

| Task | Function |
| --- | --- |
| `SETUP 1: Select Operating System` | Selects the OS profile for the environment configuration |
| `SETUP 2: Install Python Virtual Environment` | Creates `.venv` and installs the Python packages |
| `SETUP 3: Install Ollama and Local LLM` | Installs Ollama and pulls the local LLM |
| `SETUP 4: Register Pytest Test Catalog` | Registers TEST IDs from the Pytest test cases |
| `CHECK 1: Refresh Environment Check Files` | Regenerates the environment check files in `test_envs/configs/` |
| `CHECK 2: Show Environment Configuration` | Prints the current environment configuration |
| `CHECK 3: Run Ollama Server (Foreground)` | Runs the Ollama server in a dedicated terminal |

### Test

Each task asks for its input:

| Task | Input | Function |
| --- | --- | --- |
| `TEST CASE: TEST ID` | TEST ID, fixture mode | Runs one Pytest CT case |
| `TEST CASE: ALL` | Fixture mode | Runs all Pytest CT cases (default test task) |
| `CT: Run Tier 1 Host Tests` | — | Runs host unit tests and Mock HAL tests |
| `TEST AI Agent: Ollama MCP Workflow` | Rule: `default`, `all`, `uart` | Runs tests and generates reports from a registered rule. [AI Agent](ai-agent.md) |

| Input | Options |
| --- | --- |
| TEST ID | `CT-UART-001`, `CT-USB-001`, `CT-NETWORK-001`, `CT-FPGA-001`, `CT-BRIDGE-001`, `CT-GATEWAY-001`, `CT-SOFTCORE-001`, `CT-SYSTEM-001`, `CT-DIGILENT-001` to `028`, `CT-FTDI-001` to `016` |
| Fixture mode | `mock` (default), `hil` |

!!! tip "Fixture mode"
    Start with `mock` for a first CT run.
    If a new TEST ID is missing from the list, run `SETUP 4: Register Pytest Test Catalog`.

[Pytest execution options](../pytest_operation.md)

### Report and documentation

These tasks use the stored results, and never run a test again:

| Task | Function |
| --- | --- |
| `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | Generates pending Markdown reports and copies them to `docs/tests/` |
| `REPORT-Pandoc: Convert Latest Markdown to HTML` | Converts the latest Markdown report to HTML |
| `REPORT-Pandoc: Convert Latest Markdown to DOCX` | Converts the latest Markdown report to DOCX |
| `MkDocs: Serve 8000` | Serves the site at `127.0.0.1:8000` |
| `MkDocs: Serve 8001` | Serves the site at `0.0.0.0:8001` |
| `MkDocs: Serve Remote` | Serves the site at `0.0.0.0:8000` |
| `MkDocs: Build` / `MkDocs: Build Strict` | Builds the site; `Strict` fails on warnings |
| `MkDocs: One HTML File` | Puts the whole site into `mkdocs-site.html`, to send it to somebody |
| `MkDocs: Check Documents` | Finds pages that do not follow `docs/SKILL.md` |
| `Git: Show Local Config` / `Git: Show Remotes` | Shows the local Git config or remotes |

!!! note "Report order"
    Run `REPORT-Mkdocs` before `REPORT-Pandoc`. Pandoc converts the latest Markdown report.

[Report Pipeline](../architecture/report-pipeline.md)

## Run and Debug

Choose a configuration in the **Run and Debug** view and press `F5`.
[Run and Debug configuration details](../vscode_environment.md#run-and-debug)

| Configuration | Function |
| --- | --- |
| `SETUP 1` – `SETUP 4` | Runs the matching setup task first, then shows the environment configuration |
| `CHECK 1: Refresh Environment Check Files` | Runs the check task first, then shows the environment configuration |
| `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | Generates pending Markdown reports under the debugger |
| `REPORT-Pandoc: Convert Latest Markdown to HTML` | Converts the latest report to HTML under the debugger |
| `REPORT-Pandoc: Convert Latest Markdown to DOCX` | Converts the latest report to DOCX under the debugger |
| `Run : Extension Module (Not Support Now)` | Reserved for extension modules; not supported yet |

Set breakpoints in `test_envs/` to debug the setup or report tools.

!!! tip "Debugging a test case"
    To debug a test case, use **Debug Test** in [Testing](#testing) instead.

## Testing

The pytest adapter in **Testing** discovers both Pytest CT and Unittest.
It reads `test_programs/pytest` and `test_programs/unittest`, as set in `.vscode/settings.json`.
[Testing configuration details](../vscode_environment.md#testing)

| Action | Function |
| --- | --- |
| **Run Test** | Runs the selected folder, file, class, or function |
| **Debug Test** | Runs the selected node under the debugger |
| **Run Test with Coverage** | Runs the selected node and shows coverage |
| **Refresh Tests** | Discovers the tests again; discovery also runs on save |

| Target | Node to select |
| --- | --- |
| Pytest CT | A case under `test_programs/pytest` |
| All or part of Unittest | `test_programs/unittest`, a folder, a file, or a function |

!!! tip "No tests discovered"
    Check that the interpreter is `.venv`, then choose **Refresh Tests**.

[Unittest execution options](../unittest_operation.md)

## Results

Find the JSON results and logs in `test_reports/results/`.
Generate Markdown, HTML, or DOCX reports with the [`REPORT` tasks](#report-and-documentation).

!!! success "Browse published test results"
    The website includes the latest 20 executions of `main` per test type and all results of GitHub requests.
    [Overview](../test-results/overview.md) · [Pytest Results](../tests/pytest/index.md) · [Unittest Results](../tests/unittest/index.md)

The project also documents the VS Code test explorer.
[Testing setup](https://jeonghunlee.github.io/vscode_doc/#settingjson) · [Using Testing](https://jeonghunlee.github.io/vscode_doc/#vscode-testing)
