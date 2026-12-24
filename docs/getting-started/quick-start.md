# Quick Start

<br/>

!!! abstract "Quick Start"
    Create a Python virtual environment from the repository root and run `CT-UART-001` in **Mock** mode.
    Python 3.12 matches the GitHub Actions test workflow.

!!! tip "Run each step from VS Code"
    Each step below names the VS Code entry that does the same work as the command.

    | VS Code | How to open |
    | --- | --- |
    | [Tasks](../test-operation/vscode.md#tasks) | `Ctrl+Shift+P` → **Tasks: Run Task** |
    | [Run and Debug](../test-operation/vscode.md#run-and-debug) | **Run and Debug** view (`Ctrl+Shift+D`), then `F5` |
    | [Testing](../test-operation/vscode.md#testing) | **Testing** view |

## Set up Python

Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Linux or macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

!!! tip "VS Code"
    | Tasks | Run and Debug | Same as |
    | --- | --- | --- |
    | `SETUP 1: Select Operating System` | `SETUP 1: Select Operating System` | Selecting the OS profile for the configuration |
    | `SETUP 2: Install Python Virtual Environment` | `SETUP 2: Install Python Virtual Environment` | Creating `.venv` and installing `requirements.txt` |

    Run and Debug runs the same Task first, then shows the resulting configuration.

For operating-system settings and interpreter selection, see
[Python](../python_environment.md) and [VS Code](../vscode_environment.md).

## Run a Mock CT

```text
python -m pytest -p no:cacheprovider test_programs/pytest/test_cases --test-id CT-UART-001 --fixture-mode mock -m ct
```

!!! tip "VS Code"
    | Entry | Action |
    | --- | --- |
    | Tasks | Run `TEST CASE: TEST ID`, then select `CT-UART-001` and `mock` |
    | Testing | Run and Debug has no test configuration. To debug the case, choose **Debug Test** on it in **Testing** |

Find the result JSON and log in `test_reports/results/pytest/test_cases/CT-UART-001/`.
Each filename includes the Execution ID for that run.

## Review the result

Generate a Markdown report from the latest test result. The report generator
uses a rule-based summary when Ollama is unavailable. See
[Ollama](../local_llm_environment.md) for model setup.

```text
python -m test_envs.tools.test_result
```

Run `python -m mkdocs serve` and open the address printed in the terminal
to view the documentation and published test history locally.

!!! tip "VS Code"
    | Tasks | Run and Debug | Same as |
    | --- | --- | --- |
    | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | Generating Markdown for pending results and copying it to `docs/tests/` |
    | `MkDocs: Serve Local 8000` | — | `python -m mkdocs serve` |

See [Report Pipeline](../architecture/report-pipeline.md) for publishing steps.

## Next steps

- Run the unit suite with `python -m pytest -p no:cacheprovider test_programs/unittest`.
  See [Unittest](../unittest_framework.md).
- Run tests from the editor or a local agent.
  See [VS Code](../test-operation/vscode.md) and [MCP](../mcp_environment.md).
