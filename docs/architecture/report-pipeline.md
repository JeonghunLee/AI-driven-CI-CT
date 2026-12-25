# Report Pipeline

<br/>

!!! abstract "Report Pipeline"
    Tests write normalized JSON and logs to `test_reports/results/`.
    Pytest CT records both a **TEST ID** and an **Execution ID**; Unittest uses an Execution ID for each session.
    Use the Execution ID to find the JSON, logs, Markdown, and converted files for one run.

```mermaid
flowchart LR
    N["**Normalize** <br/> result JSON and log"] --> A["Analyze <br/> Ollama or rule-based"]
    A --> M["**Markdown** <br/> test_reports/markdown"]
    M --> D["**MkDocs** <br/> docs/tests"]
    M --> P["Pandoc <br/> HTML · DOCX · PDF"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class N entry
    class M,P result
    class D focus
```

## Report generation

<br/>

| Stage | Result |
| --- | --- |
| Normalize | Store CT measurements and status, or each unit test's status and failures, as JSON. |
| Analyze | Analyze Pytest CT results and logs with Ollama. If the model is unreachable, use rule-based analysis. Unittest reports use the saved results for each function. |
| Markdown | Save the original report for each run to `test_reports/markdown/pytest/test_cases/<test-id>/` or `test_reports/markdown/unittest/`. |
| MkDocs | If publishing is enabled, copy run reports into `docs/tests/` and update the indexes. The site builds the latest 20 execution pages of `main` per test type and all results of GitHub requests. |
| DB Branch | For a GitHub request, GitHub Actions saves the report in a [DB Branch](../test-results/overview.md#db-branches) instead of `main`, and deploys the site again. |
| Pandoc | Convert Markdown to HTML, DOCX, or PDF. DOCX uses `docx/reference/reference.docx` for default styling. PDF requires a PDF engine. |

From the repository root, generate reports for existing results.

| Command | Effect |
| --- | --- |
| `python -m test_envs.tools.test_result` | Processes the latest result |
| `python -m test_envs.tools.test_result --pending --docs` | `--pending` processes every run without a report; `--docs` updates `docs/tests/` |
| `python -m test_envs.tools.pandoc_reporter --latest --format html` | Converts the latest Markdown report to HTML |

!!! info "Site deployment"
    A separate [GitHub Actions workflow](../test-operation/github-actions.md#deploy-the-documentation) deploys the site to GitHub Pages.

!!! note "Firmware runner output"
    The firmware runner writes `result.json`, `report.md`, stage logs, and JUnit XML to `test_reports/tiered/ct-*/`.
    HIL measurement JSON and optional Saleae CSV use the same directory.
    On failed runs, an Ollama analysis requested with `--analyze` appears in `analysis.json`.

!!! success "Browse published test results"
    [Overview](../test-results/overview.md) · [Pytest Results](../tests/pytest/index.md) · [Unittest Results](../tests/unittest/index.md)

