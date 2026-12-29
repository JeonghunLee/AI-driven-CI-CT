# Unittest Framework

<br/>

!!! abstract "Unittest in this project"
    The unittest area validates the CT framework and provides extension points for product-level Python, C/C++, firmware, and shared tests.
    Tests may use `unittest.TestCase`, but VS Code and the project command run them **through the pytest adapter** so that the repository result hook is applied.
    Results are keyed by **Execution ID**; TEST ID, fixtures, and the Local LLM are not used.

## Scope

<br/>

| Item | unittest rule |
|---|---|
| Result unit | Test function or method |
| Execution unit | One pytest session over the unittest tree |
| Primary identifier | Execution ID |
| TEST ID | Not used or serialized |
| Fixture ID / mode | Not used or serialized |
| Function statuses | `PASS`, `FAIL`, `ERROR`, `SKIP` |
| Local LLM | Not used |
| Output | Result JSON, result log, Markdown, MkDocs execution page |

<br/>

## Architecture

```mermaid
flowchart TD
    A["**VS Code Testing** <br/> or pytest command"] --> B["pytest adapter"]
    B --> C["test_programs/unittest"]
    C --> D["Function-level <br/> reports"]
    D --> E["unittest <br/> conftest hooks"]
    E --> F["**Execution Result** <br/> JSON"]
    E --> G["Execution Result <br/> log"]
    F --> H["Unittest <br/> Markdown reporter"]
    G --> H
    H --> I["**MkDocs** <br/> execution page and index"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class A entry
    class F,G result
    class I focus
```

!!! note "No Local LLM"
    The unittest branch does not call Ollama, create a Local LLM log, add `test_analysis`, or evaluate Codex escalation.

<br/>

## Repository Structure

<br/>

??? example "test_programs/unittest/"

    ```text
    test_programs/unittest/
    ├── conftest.py
    ├── ct_framework/
    │   └── python/
    │       ├── test_configuration.py
    │       ├── test_environment_setup.py
    │       ├── test_extension_runner.py
    │       ├── test_fixture_contract.py
    │       ├── test_issue_parser.py
    │       ├── test_latest_result.py
    │       ├── test_local_llm.py
    │       ├── test_log_parser.py
    │       ├── test_markdown_reporter.py
    │       ├── test_mock_digilent.py
    │       ├── test_mock_network.py
    │       ├── test_mock_uart.py
    │       ├── test_mock_usb.py
    │       ├── test_pandoc_reporter.py
    │       ├── test_reporting.py
    │       ├── test_repository_structure.py
    │       ├── test_result_normalizer.py
    │       └── test_vscode_local_llm_contract.py
    ├── python/
    ├── c_cpp/
    ├── firmware/
    └── common/
    ```

| Directory | Role | Current state |
|---|---|---|
| `ct_framework/python/` | Unit tests for framework configuration, fixtures, mocks, reporting, LLM, and VS Code contracts | Implemented |
| `python/` | Product Python unit-test extension | Reserved extension directory |
| `c_cpp/` | C/C++ unit-test integration extension | Reserved extension directory |
| `firmware/` | Firmware unit-test integration extension | Reserved extension directory |
| `common/` | Shared unit-test data and helpers | Reserved extension directory |

<br/>

## Execution

<br/>

### Project command

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest
```

<br/>

### VS Code Testing

The settings are in `.vscode/settings.json`:

| Setting | Value |
|---|---|
| Adapter | pytest |
| Discovery root | `test_programs/unittest` |
| Native unittest adapter | Disabled |
| Result capture | `test_programs/unittest/conftest.py` |

!!! warning "Do not use `python -m unittest`"
    It bypasses the pytest hooks and therefore does not generate this framework's normalized result or log.

<br/>

### GitHub Actions

`continuous-test.yml` selects the Unittest path when the request comes from `unittest_request.yml` or the manual Test Type is `Unittest`:

```mermaid
flowchart TD
    ISSUE["**unittest_request.yml** <br/> Issue"] --> PARSE["test_envs.tool_github.issue_parser <br/> selects Unittest scope and runner"]
    PARSE --> RUN["pytest <br/> test_programs/unittest"]
    RUN --> SESSION["unittest conftest <br/> session result"]
    SESSION --> PIPE["pipeline processes <br/> the explicit result"]
    PIPE --> OUT["**Markdown + Issue comment** <br/> + uploaded evidence"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class ISSUE entry
    class SESSION result
    class OUT focus
```

!!! info "Single result-capture path"
    The unified workflow uses the unittest pytest hook as the single result-capture path.
    It does not run Local LLM analysis for the resulting `category: unit` record.

<br/>

## Result Capture Lifecycle

Source: `test_programs/unittest/conftest.py`

<br/>

### Function capture

The `pytest_runtest_logreport` hook accepts only node IDs under `test_programs/unittest/`. Results are stored by full pytest node ID and written in sorted order when the session finishes.

| pytest phase | Condition | Function status | Failure detail |
|---|---|---|---|
| Setup | Failed | `ERROR` | Setup traceback |
| Setup | Skipped | `SKIP` | Empty |
| Call | Passed | `PASS` | Empty |
| Call | Failed | `FAIL` | Call traceback |
| Call | Skipped | `SKIP` | Empty |
| Teardown | Failed | `ERROR` | Teardown traceback |

!!! note "Teardown errors"
    A teardown error replaces the earlier function result and adds teardown duration to the previously captured duration.

<br/>

### Session result

The result of the whole run comes from its functions:

| Field | Derivation |
|---|---|
| Status | `ERROR` if any function errored; otherwise `FAIL` if any failed; otherwise `PASS` |
| Duration | Sum of captured function durations |
| Environment | `Self-hosted Runner` or `GitHub-hosted Runner` in GitHub Actions; otherwise `local` |
| Runner | `RUNNER_NAME`; fallback `local` |
| Commit / branch | CI environment variables or local Git |
| Timestamp / Execution ID | Project-configured time |

!!! warning "Edge cases"
    - If no unittest function report is captured, the session hook does not create result files.
    - A session containing only skipped functions currently has overall status `PASS`, while each function retains `SKIP`.

<br/>

## Result Files

Unlike pytest CT, unittest results are flat because they are keyed only by Execution ID.

```text
test_reports/results/unittest/
├── <execution-id>_result.json
└── <execution-id>_result.log
```

| File | Contents |
|---|---|
| `<execution-id>_result.json` | Execution metadata, summary counts, and function records |
| `<execution-id>_result.log` | Execution summary, function status lines, and failure details |

<br/>

### Result JSON schema

??? example "Result JSON schema"

    ```text
    execution
    ├── execution_id
    ├── timestamp
    ├── status
    ├── duration
    ├── environment
    ├── runner
    ├── commit
    ├── branch
    └── logs
    summary
    ├── total
    ├── passed
    ├── failed
    ├── errors
    └── skipped
    test_functions[]
    ├── path
    ├── function
    ├── pass
    ├── status
    ├── duration
    └── failure
    ```

| Function field | Rule |
|---|---|
| `path` | Source path before the first `::`, normalized to `/` |
| `function` | Final component of the pytest node ID |
| `pass` | `true` only when `status == "PASS"` |
| `status` | Authoritative `PASS`, `FAIL`, `ERROR`, or `SKIP` value |
| `duration` | Captured pytest phase duration in seconds |
| `failure` | Failure/error traceback; otherwise empty |

<br/>

### Result log schema

??? example "Result log schema"

    ```text
    [execution]
    execution_id=...
    timestamp=...
    status=...
    total=...
    passed=...
    failed=...
    errors=...
    skipped=...

    [test_functions]
    PASS | <function> | duration=<seconds>s

    [failed_functions]
    <function> | FAIL or ERROR
    <failure detail>
    ```

!!! note
    The `[failed_functions]` section is emitted only when at least one function has `FAIL` or `ERROR` status.

<br/>

## Markdown and MkDocs

Generate every pending execution report and publish the MkDocs pages
(VS Code: `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest`):

```powershell
.\.venv\Scripts\python.exe -m test_envs.tools.test_result --pending --docs
```

```mermaid
flowchart TD
    JSON["**test_reports/results/unittest/** <br/> {execution-id}_result.json"] --> MD["test_reports/markdown/unittest/ <br/> {execution-id}_result.md"]
    MD --> PAGE["docs/tests/unittest/ <br/> {execution-id}.md"]
    PAGE --> INDEX["**docs/tests/unittest/index.md**"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class JSON entry
    class MD,PAGE result
    class INDEX focus
```

| Output | Rule |
|---|---|
| Canonical Markdown | One file per Execution ID |
| MkDocs execution page | One file per Execution ID |
| Latest summary | Generated in the unittest index |
| Recent executions | Generated in the unittest index |
| Local LLM analysis section | Not generated |

<br/>

### Markdown sections

```text
# unittest Result
└── Test Summary
    ├── Execution summary
    ├── Test Functions
    │   ├── PATH directory mapping
    │   └── Function result table
    ├── Failed Functions
    ├── Test Source
    └── Logs
```

!!! info "`Pass` column"
    The function table's `Pass` column is a simplified Boolean display: `PASS` when `test_functions[].pass` is true and `FAIL` otherwise.
    Use the JSON `status` field for the authoritative distinction between `FAIL`, `ERROR`, and `SKIP`.
    Skipped functions are excluded from the Failed Functions section; each failed function keeps its traceback in a fenced `text` code block.

<br/>

### Index columns

Each column of the index comes from the stored results:

| Section | Column | Source |
|---|---|---|
| Local Test → Unit Tests | Test Function Count | Latest `summary.total` |
| Local Test → Unit Tests | Pass | Latest execution status |
| Local Test → Unit Tests | Latest | Latest timestamp and execution-page link |
| Local Test → Recent Executions | Execution ID | Execution-page link |
| Local Test → Recent Executions | Result | Execution status |
| Local Test → Recent Executions | Tests | `summary.total` |
| Local Test → Recent Executions | Passed | `summary.passed` |
| Local Test → Recent Executions | Failed | `summary.failed + summary.errors` |

<br/>

## Pytest CT Comparison

Both run with pytest, but record different things:

| Capability | unittest | pytest CT |
|---|---:|---:|
| Function/method result | Yes | Test-case result |
| TEST ID | No | Yes |
| Fixture ID | No | Yes |
| Mock/HIL mode | No | Yes |
| Metrics/statistics | No dedicated schema | Yes |
| Local LLM | No | Yes |
| Codex escalation | No | Conditional |
| Primary result key | Execution ID | TEST ID + Execution ID |

<br/>

## Related Documents

Continue here:

| Scope | Document |
|---|---|
| Unittest operation | [Unittest Operation](unittest_operation.md) |
| Unittest results | [tests/unittest/index.md](tests/unittest/index.md) |
| Pytest CT comparison | [pytest_framework.md](pytest_framework.md) |

<br/>

## Report

<br/>

Unittest and Pytest connect to the same Markdown-first Report pipeline. Unittest bypasses Local LLM analysis and escalation, then uses the shared Markdown, MkDocs, and Pandoc reporters.

<br/>

```mermaid
flowchart TD
    IN["**Unittest result JSON** <br/> + result log"] --> TR["test_envs.tools.test_result"]
    TR --> SKIP["Local LLM and escalation <br/> not used"]
    SKIP --> MR["test_envs.tools.mkdocs_reporter"]
    MR --> MD["**Canonical Markdown**"]
    MD --> SITE["**MkDocs Results**"]
    MD --> PAN["Pandoc Report <br/> HTML or DOCX"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class IN entry
    class MD,PAN result
    class SITE focus
```

<br/>

| Report stage | Source or tool | Output |
|---|---|---|
| Test evidence | `test_reports/results/unittest/` | `<execution-id>_result.json` and `<execution-id>_result.log` |
| Test environment metadata | Top-level `test_envs` in result JSON | OS, unique test server name, host environment, and request source; rendered in the Markdown Test Summary |
| Analysis | Not used for unittest | No Local LLM analysis or escalation |
| Report coordination | `test_envs.tools.test_result` | Processes the latest or every pending result |
| Canonical Markdown | `test_envs.tools.mkdocs_reporter` | `test_reports/markdown/unittest/<execution-id>_result.md` |
| MkDocs publication | `test_envs.tools.mkdocs_reporter` | `docs/tests/unittest/<execution-id>.md` and index page |
| Pandoc conversion | `test_envs.tools.pandoc_reporter` | `test_reports/pandocs/unittest/<execution-id>_result.<format>`; DOCX uses `docx/reference/reference.docx` |

<br/>

| Goal | Command | VS Code |
|---|---|---|
| Generate pending Markdown and publish MkDocs pages | `.\.venv\Scripts\python.exe -m test_envs.tools.test_result --pending --docs` | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` |
| Convert the latest Markdown to HTML | `.\.venv\Scripts\python.exe -m test_envs.tools.pandoc_reporter --latest --format html` | `REPORT-Pandoc: Convert Latest Markdown to HTML` |
| Convert the latest Markdown to DOCX | `.\.venv\Scripts\python.exe -m test_envs.tools.pandoc_reporter --latest --format docx` | `REPORT-Pandoc: Convert Latest Markdown to DOCX` |

The VS Code entries are available in [Run and Debug-Report](vscode_environment.md#run-and-debug-report) and [Tasks-Report](vscode_environment.md#tasks-report).

!!! success "Browse published test results"
    Unittest result pages are published under [Unittest Results](tests/unittest/index.md).

<br/>
