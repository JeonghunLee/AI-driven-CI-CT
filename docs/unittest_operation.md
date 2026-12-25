# Unittest Operation

<br/>

!!! abstract "Unittest Operation"
    Unittest executes Python unit-test functions **through the pytest adapter**.
    It records function-level results and generates reports **without Local LLM analysis**.
    Framework structure and result contracts: [Unittest Framework](unittest_framework.md)

<br/>

## Operation Summary

<br/>

| Item | Unittest operation |
|---|---|
| Test unit | Test function or `unittest.TestCase` method |
| Primary identifier | Execution ID |
| TEST ID and Fixture ID | Not used |
| Mock/HIL mode | Not used |
| Result capture | `test_programs/unittest/conftest.py` |
| Local LLM | Not used |
| Coverage | `pytest-cov` or VS Code Testing Coverage |

<br/>

## Execution Sequence

<br/>

```mermaid
flowchart TD
    COL["**Collect** unittest tests <br/> through pytest"] --> EXE["Execute setup, call, <br/> and teardown phases"]
    EXE --> CAP["Capture function status, <br/> duration, and failure detail"]
    CAP --> AGG["Aggregate every function <br/> at session finish"]
    AGG --> OUT["**Write Result JSON** <br/> and Result Log"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class COL entry
    class CAP result
    class OUT focus
```

<br/>

| Step | Operation |
|---:|---|
| 1 | The pytest adapter collects tests under `test_programs/unittest` |
| 2 | The result hook observes setup, call, and teardown reports |
| 3 | Each function becomes `PASS`, `FAIL`, `ERROR`, or `SKIP` |
| 4 | `pytest_sessionfinish` aggregates function results into one execution |
| 5 | The framework stores one Result JSON and Result Log per Execution ID |

<br/>

!!! note "`ERROR` and `FAIL`"
    Setup or teardown failures become `ERROR`. Assertion failures during the call phase become `FAIL`.

<br/>

## Run Unittest

<br/>

| Goal | Command |
|---|---|
| Complete Unittest area | `.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest` |
| One test file | `.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest/ct_framework/python/test_configuration.py` |

<br/>

!!! info "VS Code Testing"
    VS Code Testing also discovers these tests through the pytest adapter.
    Native VS Code unittest discovery remains disabled to prevent duplicate nodes.

<br/>

## Test Coverage

<br/>

Run Unittest and print missing Python lines:

<br/>

```powershell
.\.venv\Scripts\python.exe -m pytest -p no:cacheprovider test_programs/unittest --cov=test_envs --cov-report=term-missing
```

<br/>

!!! tip "HTML coverage"
    `pytest-cov` stores coverage data in `.coverage`. Add `--cov-report=html` to generate an HTML report under `htmlcov/`.
    In VS Code Testing, select the Unittest tree or a test node and use **Run Test with Coverage**.

<br/>

## Result and Report

<br/>

Unittest execution and Report generation are separate operations. The shared Report pipeline detects `category: unit` and skips Local LLM analysis and escalation.

<br/>

```mermaid
flowchart TD
    RUN["**Unittest execution**"] --> RES["Result JSON <br/> + Result Log"]
    RES --> TR["test_envs.tools.test_result"]
    TR --> SKIP["Local LLM and escalation <br/> skipped"]
    SKIP --> MD["**Canonical Markdown**"]
    MD --> SITE["**MkDocs Results**"]
    MD --> PAN["Pandoc Report"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class RUN entry
    class RES,MD,PAN result
    class SITE focus
```

<br/>

| Output | Path |
|---|---|
| Result JSON | `test_reports/results/unittest/<execution-id>_result.json` |
| Result log | `test_reports/results/unittest/<execution-id>_result.log` |
| Local LLM log | Not generated |
| Canonical Markdown | `test_reports/markdown/unittest/<execution-id>_result.md` |
| MkDocs result | `docs/tests/unittest/` |
| Pandoc output | `test_reports/pandocs/unittest/` |
| DOCX reference | `docx/reference/reference.docx` |

<br/>

Generate every pending Markdown report and publish MkDocs result pages
(VS Code: `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest`):

<br/>

```powershell
.\.venv\Scripts\python.exe -m test_envs.tools.test_result --pending --docs
```

<br/>

!!! info "Shared command"
    The command is shared with Pytest, but Unittest produces its Markdown directly from the aggregated function results without contacting Ollama.

!!! success "Browse published test results"
    [Overview](test-results/overview.md) · [Unittest Results](tests/unittest/index.md)

<br/>
