# Pytest Operation

<br/>

!!! abstract "Pytest Operation"
    Pytest executes Fixture-based CT Test Cases in **`mock`** or **`hil`** mode.
    After execution, the Report operation uses a Local LLM to analyze the result and generate Markdown.
    Framework structure and Fixture contracts: [Pytest CT Framework](pytest_framework.md)

<br/>

## Operation Summary

<br/>

| Item | Pytest operation |
|---|---|
| Test unit | One CT Test Case |
| Primary identifier | TEST ID, such as `CT-UART-001` |
| Test registration | `python -m test_envs.tools.test_catalog` generates the shared TEST ID catalog |
| Test composition | Numbered Fixture with interfaces and equipment |
| Runtime mode | `mock` or `hil` |
| Result capture | `test_programs/pytest/conftest.py` |
| Local LLM | Used during Report generation |
| Coverage | `pytest-cov` or VS Code Testing Coverage |

<br/>

## Execution Sequence

<br/>

```mermaid
flowchart TD
    subgraph Select["Select the Test"]
        REG["**Register** <br/> CT markers in test_catalog.json"] --> COL["Collect <br/> CT Test Cases"]
        COL --> VAL["Validate TEST ID, Fixture ID, <br/> marker, and Fixture metadata"]
        VAL --> SEL["Apply optional <br/> --test-id selection"]
        SEL --> MODE["Resolve <br/> mock or hil mode"]
    end

    subgraph Run["Run It"]
        CON["Connect Fixture <br/> interfaces and equipment"]
        CON --> EXE["Execute Test Case <br/> record metrics/statistics"]
        EXE --> DIS["Disconnect <br/> Fixture resources"]
    end

    MODE --> Run
    DIS --> OUT["**Write Result JSON** <br/> and Test Log"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class REG entry
    class EXE result
    class OUT focus
    style Select fill:#1c7ed611,stroke:#1c7ed6,stroke-dasharray:5 5
    style Run fill:#2f9e4411,stroke:#2f9e44,stroke-dasharray:5 5
```

<br/>

| Step | Operation |
|---:|---|
| 1 | Setup 4 reads Python CT markers and generates `test_catalog.json` plus static TEST ID choices |
| 2 | Pytest collects `test_programs/pytest/test_cases` |
| 3 | `conftest.py` validates the CT marker and numbered Fixture contract |
| 4 | `--test-id` keeps one TEST ID, or a group such as `CT-FTDI-*`, when provided |
| 5 | `--fixture-mode` overrides the marker or uses its default mode |
| 6 | The Fixture connects its interface and equipment before `yield` |
| 7 | The Test Case executes assertions and updates `ct_result` |
| 8 | Fixture cleanup disconnects resources in reverse order |
| 9 | The result hook stores normalized evidence by TEST ID and Execution ID |

<br/>

!!! note "Without `--fixture-mode`"
    A test uses the `mock` or `hil` value declared by `@pytest.mark.ct`. All tests declare `mock`.

<br/>

## Run Pytest

<br/>

| Goal | Command | VS Code |
|---|---|---|
| Every configured test | `.\.venv\Scripts\python.exe -m pytest` | Testing |
| Force Mock mode | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --fixture-mode=mock` | Task `TEST CASE: ALL` → `mock` |
| **One TEST ID** | `.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --test-id CT-UART-001 --fixture-mode=mock` | Task `TEST CASE: TEST ID` |

<br/>

!!! warning "HIL"
    The equipment checks `CT-DIGILENT-*` and `CT-FTDI-*` run on the real equipment with `PYTEST_HIL_ALLOW=true`.
    All other CT Test Cases have only a Mock implementation, so they fail in `hil` mode. [Test Equipment](test-framework/test-equipment.md#equipment-check)

<br/>

## Test Coverage

<br/>

Run CT Test Cases and print missing Python lines:

<br/>

```powershell
.\.venv\Scripts\python.exe -m pytest test_programs/pytest/test_cases --fixture-mode=mock --cov=test_envs --cov-report=term-missing
```

<br/>

!!! tip "HTML coverage"
    `pytest-cov` stores coverage data in `.coverage`. Add `--cov-report=html` when an HTML report under `htmlcov/` is needed.
    In VS Code Testing, select a Pytest node and use **Run Test with Coverage**.

!!! note "What coverage measures"
    Coverage measures executed Python code; it does not measure physical HIL signal or protocol coverage.

<br/>

## Result and Report

<br/>

Pytest execution and Report generation are separate operations.

<br/>

```mermaid
flowchart TD
    RUN["**Pytest execution**"] --> RES["Result JSON <br/> + Test Log"]
    RES --> TR["test_envs.tools.test_result"]
    TR --> LLM["Local LLM analysis"]
    LLM --> ESC["Conditional <br/> escalation decision"]
    ESC --> MD["**Canonical Markdown**"]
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
| Result JSON | `test_reports/results/pytest/test_cases/<test-id>/<execution-id>_result.json` |
| Test log | `test_reports/results/pytest/test_cases/<test-id>/<execution-id>_test.log` |
| Local LLM log | `test_reports/local_llm/<execution-id>_local_llm.log` |
| Canonical Markdown | `test_reports/markdown/pytest/test_cases/<test-id>/<execution-id>_result.md` |
| MkDocs result | `docs/tests/pytest/` |
| Pandoc output | `test_reports/pandocs/pytest/test_cases/<test-id>/` |
| DOCX reference | `docx/reference/reference.docx` |

<br/>

Generate every pending Markdown report and publish MkDocs result pages
(VS Code: `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest`):

<br/>

```powershell
.\.venv\Scripts\python.exe -m test_envs.tools.test_result --pending --docs
```

<br/>

!!! info "Ollama fallback"
    If Ollama is unavailable or returns invalid analysis, the reporter records the attempts
    and uses deterministic fallback analysis so Report generation can continue.

!!! success "Browse published test results"
    [Overview](test-results/overview.md) · [Pytest Results](tests/pytest/index.md)

<br/>
