# VS Code Environment

<br/>

!!! abstract "VS Code setup for this project"
    VS Code runs this project through **Testing**, **Run and Debug**, and **Tasks**, all configured in `.vscode/`.
    This page explains the configuration. To run tests, see [Test Operation: VS Code](test-operation/vscode.md).

<br/>

## VS Code Files

<br/>

!!! info "VS Code documentation"
    [VS Code Testing](https://code.visualstudio.com/docs/debugtest/testing) ·
    [Testing for Python](https://code.visualstudio.com/docs/python/testing) ·
    [Project guide: VS Code Testing](https://jeonghunlee.github.io/vscode_doc/#vscode-testing)

<br/>

```text
.vscode/
├── settings.json    # Python interpreter, analysis, and Testing
├── launch.json      # Run and Debug configurations
└── tasks.json       # Setup, check, test, report, and MkDocs tasks
```

<br/>

| File | Responsibility | How to use |
|---|---|---|
| `settings.json` | Define project settings for [Testing](#testing) and the [Python Extension](#python-extension) | [Test Operation: Testing](test-operation/vscode.md#testing) |
| `launch.json` | Define [Run and Debug](#run-and-debug) configurations | [Test Operation: Run and Debug](test-operation/vscode.md#run-and-debug) |
| `tasks.json` | Define [Run Tasks](#run-tasks) configurations | [Test Operation: Tasks](test-operation/vscode.md#tasks) |

<br/>

!!! note "No extensions.json"
    There is currently no `.vscode/extensions.json`; extension recommendations are not managed by the repository.

<br/>

### settings

<br/>

Connected VS Code features: [Testing](#testing) and [Python Extension](#python-extension) ·
[VS Code docs](https://code.visualstudio.com/docs/python/testing)

??? example "Source: .vscode/settings.json"

    ```json
    {
      //.venv
      //Python Automatic Environment Activation 
      //    true: automatically activate venv  (.\.venv\Scripts\Activate.ps1)
      //    false: do not automatically activate venv  
      "python.terminal.activateEnvironment": false,

      //venv path for Python
      "python.defaultInterpreterPath": "${workspaceFolder}/.venv/Scripts/python.exe",

      //Python Testing Configuration
      "python.testing.pytestEnabled": true,
      "python.testing.unittestEnabled": false,
      "python.testing.pytestArgs": [
        "-p",
        "no:cacheprovider",
        "test_programs/pytest",
        "test_programs/unittest"
      ],
      "python.testing.cwd": "${workspaceFolder}",
      "python.testing.autoTestDiscoverOnSaveEnabled": true,
      "python.analysis.extraPaths": [
        "${workspaceFolder}"
      ]
    }
    ```

<br/>

| Setting | Current value | Effect |
|---|---|---|
| `python.defaultInterpreterPath` | `${workspaceFolder}/.venv/Scripts/python.exe` | Testing, debugging, and most Tasks use the project virtual environment |
| `python.terminal.activateEnvironment` | `false` | New terminals do not automatically activate the selected environment |
| `python.testing.pytestEnabled` | `true` | VS Code Testing uses the pytest adapter |
| `python.testing.unittestEnabled` | `false` | Prevents duplicate native-unittest discovery |
| `python.testing.pytestArgs` | Cache option plus two test roots | Discovers pytest CT and `unittest.TestCase` through pytest |
| `python.testing.cwd` | `${workspaceFolder}` | Resolves `test_envs.*` imports from the repository root |
| `python.testing.autoTestDiscoverOnSaveEnabled` | `true` | Recollects tests after test-file saves |
| `python.analysis.extraPaths` | `${workspaceFolder}` | Lets Pylance resolve repository packages |

!!! note "`-p no:cacheprovider`"
    Disables pytest's cache provider, so VS Code discovery and execution do not create or update `.pytest_cache`.

<br/>

### tasks 

<br/>

Connected VS Code feature: [Run Tasks](#run-tasks) ·
[VS Code docs](https://code.visualstudio.com/docs/debugtest/tasks)

??? example "Source: .vscode/tasks.json"

    ```json
    {
        "version": "2.0.0",
        "tasks": [
            //Setup Task Section
            // This section contains tasks for setting up the development environment, including selecting the OS, installing Python virtual environment, and installing Ollama and local LLM.
            // Each task is labeled with a "SETUP" prefix for easy identification.
            {
                "label": "SETUP 1: Select Operating System",
                "type": "process",
                "command": "python",
                "args": [
                    "-m",
                    "test_envs.tools.configuration",
                    "select-os"
                ],
                "presentation": {
                    "reveal": "always",
                    "panel": "dedicated",
                    "clear": true
                },
                "problemMatcher": []
            },
            {
                "label": "SETUP 2: Install Python Virtual Environment",
                "type": "process",
                "command": "python",
                "args": [
                    "-m",
                    "test_envs.test_pipeline.environment_setup",
                    "python"
                ],
                "problemMatcher": []
            },
            {
                "label": "SETUP 3: Install Ollama and Local LLM",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.test_pipeline.environment_setup",
                    "ollama"
                ],
                "problemMatcher": []
            },
            {
                "label": "SETUP 4: Register Pytest Test Catalog",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.test_catalog"
                ],
                "presentation": {
                    "reveal": "always",
                    "panel": "dedicated",
                    "clear": true
                },
                "problemMatcher": []
            },
            // Check Task Section
            // This section contains tasks for checking the environment and running the Ollama server.
            // Each task is labeled with a "CHECK" prefix for easy identification.
            {
                "label": "CHECK 1: Refresh Environment Check Files",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.configuration",
                    "check"
                ],
                "problemMatcher": []
            },
            {
                "label": "CHECK 2: Show Environment Configuration",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.configuration",
                    "config"
                ],
                "problemMatcher": []
            },
            {
                "label": "CHECK 3: Run Ollama Server (Foreground)",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.test_pipeline.environment_setup",
                    "serve"
                ],
                "presentation": {
                    "reveal": "always",
                    "panel": "dedicated",
                    "clear": true
                },
                "problemMatcher": []
            },
            // Test Case Task Section
            // "TEST CASE" prefix for easy identification and Input Section for test case ID and fixture mode        
            {
                "label": "CT: Run Tier 1 Host Tests",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": ["-m", "test_envs.test_pipeline.tiered"],
                "group": "test",
                "problemMatcher": []
            },
            {
                "label": "TEST CASE: ALL",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "pytest",
                    "-p",
                    "no:cacheprovider",
                    "test_programs/pytest/test_cases",
                    "--fixture-mode",
                    "${input:fixtureMode}"
                ],
                "group": {
                    "kind": "test",
                    "isDefault": true
                },
                "problemMatcher": []
            },
            {
                "label": "TEST CASE: TEST ID",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "pytest",
                    "-p",
                    "no:cacheprovider",
                    "test_programs/pytest/test_cases",
                    "--test-id",
                    "${input:testCaseId}",
                    "--fixture-mode",
                    "${input:fixtureMode}"
                ],
                "group": {
                    "kind": "test",
                    "isDefault": false
                },
                "problemMatcher": []
            },
            {
                "label": "TEST AI Agent: Ollama MCP Workflow",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.mcp_server.ollama_workflow",
                    "--command",
                    "${input:ollamaTestCommand}"
                ],
                "group": {
                    "kind": "test",
                    "isDefault": false
                },
                "presentation": {
                    "reveal": "always",
                    "panel": "dedicated",
                    "clear": true
                },
                "problemMatcher": []
            },
            // Report Task Section
            // This section contains tasks for generating and converting test reports.
            // Each task is labeled with a "REPORT" prefix for easy identification.
            {
                "label": "REPORT-Mkdocs: Generate Markdown to Pytest/Unittest",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.test_result",
                    "--pending",
                    "--docs"
                ],
                "problemMatcher": []
            },
            {
                "label": "REPORT-Pandoc: Convert Latest Markdown to HTML",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.pandoc_reporter",
                    "--latest",
                    "--format",
                    "html"
                ],
                "problemMatcher": []
            },
            {
                "label": "REPORT-Pandoc: Convert Latest Markdown to DOCX",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "test_envs.tools.pandoc_reporter",
                    "--latest",
                    "--format",
                    "docx"
                ],
                "problemMatcher": []
            },
            // MkDocs Task Section
            // This section contains tasks for serving and building MkDocs documentation.
            // Each task is labeled with a "MkDocs" prefix for easy identification.
            {
                "label": "MkDocs: Serve 8000",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "mkdocs",
                    "serve"
                ],
                "problemMatcher": []
            },
            {
                "label": "MkDocs: Serve 8001",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "mkdocs",
                    "serve",
                    "-a",
                    "0.0.0.0:8001"
                ],
                "problemMatcher": []
            },
            {
                "label": "MkDocs: Serve Remote ",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "mkdocs",
                    "serve",
                    "-a",
                    "0.0.0.0:8000"
                ],
                "problemMatcher": []
            },
            {
                "label": "MkDocs: Build",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "mkdocs",
                    "build"
                ]
            },
            {
                "label": "MkDocs: Build Strict",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "-m",
                    "mkdocs",
                    "build",
                    "--strict"
                ]
            },
            {
                "label": "MkDocs: Check Documents",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "scripts/check_docs.py"
                ],
                "problemMatcher": []
            },
            {
                "label": "MkDocs: One HTML File",
                "type": "process",
                "command": "${config:python.defaultInterpreterPath}",
                "args": [
                    "scripts/make_html_site.py",
                    "site",
                    "mkdocs-site.html"
                ],
                "dependsOn": "MkDocs: Build",
                "problemMatcher": []
            },
            {
                "label": "Git: Show Local Config",
                "type": "shell",
                "command": "git config --local --list",
                "problemMatcher": []
            },
            {
                "label": "Git: Show Remotes",
                "type": "shell",
                "command": "git remote -v",
                "problemMatcher": []
            }
        ],
        // End of tasks array
        // End of tasks section

        // Inputs section (Test case and fixture mode inputs)
        // "TEST CASE: TEST ID", and "TEST CASE: ALL" 
        "inputs": [
            {
                "id": "testCaseId",
                "type": "pickString",
                "description": "TEST ID",
                "options": [
                    "CT-UART-001",
                    "CT-USB-001",
                    "CT-NETWORK-001",
                    "CT-FPGA-001",
                    "CT-BRIDGE-001",
                    "CT-GATEWAY-001",
                    "CT-SOFTCORE-001",
                    "CT-SYSTEM-001",
                    "CT-DIGILENT-001",
                    "CT-DIGILENT-002",
                    "CT-DIGILENT-003",
                    "CT-DIGILENT-004",
                    "CT-DIGILENT-005",
                    "CT-DIGILENT-006",
                    "CT-DIGILENT-007",
                    "CT-DIGILENT-008",
                    "CT-DIGILENT-009",
                    "CT-DIGILENT-010",
                    "CT-DIGILENT-011",
                    "CT-DIGILENT-012",
                    "CT-DIGILENT-013",
                    "CT-DIGILENT-014",
                    "CT-DIGILENT-015",
                    "CT-DIGILENT-016",
                    "CT-DIGILENT-017",
                    "CT-DIGILENT-018",
                    "CT-DIGILENT-019",
                    "CT-DIGILENT-020",
                    "CT-DIGILENT-021",
                    "CT-DIGILENT-022",
                    "CT-DIGILENT-023",
                    "CT-DIGILENT-024",
                    "CT-DIGILENT-025",
                    "CT-DIGILENT-026",
                    "CT-DIGILENT-027",
                    "CT-DIGILENT-028",
                    "CT-FTDI-001",
                    "CT-FTDI-002",
                    "CT-FTDI-003",
                    "CT-FTDI-004",
                    "CT-FTDI-005",
                    "CT-FTDI-006",
                    "CT-FTDI-007",
                    "CT-FTDI-008",
                    "CT-FTDI-009",
                    "CT-FTDI-010",
                    "CT-FTDI-011",
                    "CT-FTDI-012",
                    "CT-FTDI-013",
                    "CT-FTDI-014",
                    "CT-FTDI-015",
                    "CT-FTDI-016",
                    "CT-DIGILENT-*",
                    "CT-FTDI-*"
                ],
                "default": "CT-UART-001"
            },
            {
                "id": "fixtureMode",
                "type": "pickString",
                "description": "Fixture mode",
                "options": [
                    "mock",
                    "hil"
                ],
                "default": "mock"
            },
            {
                "id": "ollamaTestCommand",
                "type": "pickString",
                "description": "Ollama MCP test rule",
                "options": [
                    "default",
                    "all",
                    "uart"
                ],
                "default": "default"
            }
        ]
    }
    ```

<br/>

### launch

<br/>

Connected VS Code feature: [Run and Debug](#run-and-debug) ·
[VS Code docs](https://code.visualstudio.com/docs/debugtest/debugging) ·
[Debug configuration](https://code.visualstudio.com/docs/debugtest/debugging-configuration)

??? example "Source: .vscode/launch.json"

    ```json
    {
      "version": "0.2.0",
      "configurations": [
        //
        // Setup Section : OS and Python/LLM Envs
        {
          "name": "SETUP 1: Select Operating System",
          "type": "debugpy",
          "request": "launch",
          "python": "python",
          "module": "test_envs.tools.configuration",
          "args": ["config"],
          "preLaunchTask": "SETUP 1: Select Operating System",
          "console": "internalConsole",
          "internalConsoleOptions": "neverOpen",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "SETUP 2: Install Python Virtual Environment",
          "type": "debugpy",
          "request": "launch",
          "python": "python",
          "module": "test_envs.tools.configuration",
          "args": ["config"],
          "preLaunchTask": "SETUP 2: Install Python Virtual Environment",
          "console": "internalConsole",
          "internalConsoleOptions": "neverOpen",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "SETUP 3: Install Ollama and Local LLM",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.configuration",
          "args": ["config"],
          "preLaunchTask": "SETUP 3: Install Ollama and Local LLM",
          "console": "internalConsole",
          "internalConsoleOptions": "neverOpen",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "SETUP 4: Register Pytest Test Catalog",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.configuration",
          "args": ["config"],
          "preLaunchTask": "SETUP 4: Register Pytest Test Catalog",
          "console": "internalConsole",
          "internalConsoleOptions": "neverOpen",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "CHECK 1: Refresh Environment Check Files",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.configuration",
          "args": ["config"],
          "preLaunchTask": "CHECK 1: Refresh Environment Check Files",
          "console": "internalConsole",
          "internalConsoleOptions": "neverOpen",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        // Run and Debug Section
        {
          "name": "Run : Extension Module (Not Support Now)",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.extension_runner",
          "args": ["--module", "test_envs.tools.extensions.example"],
          "console": "integratedTerminal",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        // Reporting Section (Mkdocs Markdown and Pandoc(HTML/DOCX))
        {
          "name": "REPORT-Mkdocs: Generate Markdown to Pytest/Unittest",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.test_result",
          "args": ["--pending", "--docs"],
          "console": "integratedTerminal",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "REPORT-Pandoc: Convert Latest Markdown to HTML",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.pandoc_reporter",
          "args": ["--latest", "--format", "html"],
          "console": "integratedTerminal",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        },
        {
          "name": "REPORT-Pandoc: Convert Latest Markdown to DOCX",
          "type": "debugpy",
          "request": "launch",
          "python": "${config:python.defaultInterpreterPath}",
          "module": "test_envs.tools.pandoc_reporter",
          "args": ["--latest", "--format", "docx"],
          "console": "integratedTerminal",
          "cwd": "${workspaceFolder}",
          "justMyCode": true
        }
      ],
      // End of Configurations Section

      // Inputs Section for fixture mode selection (Not use currently, reserved for future use)
      "inputs": [
        {
          "id": "fixtureMode",
          "type": "pickString",
          "description": "Fixture mode",
          "options": ["mock", "hil"],
          "default": "mock"
        }
      ]
    }
    ```

<br/>


## Run and Debug

<br/>

Source: `.vscode/launch.json`    
How to use: [Test Operation: Run and Debug](test-operation/vscode.md#run-and-debug)

![VS Code Run and Debug panel](imgs/vscode_runanddebug_00.png)

<br/>

### Run and Debug-Setup and Check

<br/>

| Launch configuration | Python | `preLaunchTask` | Purpose | Related Task |
|---|---|---|---|---|
| `SETUP 1: Select Operating System` | System `python` | Same label | Selects the project operating system, then displays the resulting configuration | [Tasks-Setup and Check](#tasks-setup-and-check) |
| `SETUP 2: Install Python Virtual Environment` | System `python` | Same label | Creates `.venv`, then displays the resulting configuration | [Tasks-Setup and Check](#tasks-setup-and-check) |
| `SETUP 3: Install Ollama and Local LLM` | Project Python | Same label | Installs or checks Ollama and the configured model, then displays the resulting configuration | [Tasks-Setup and Check](#tasks-setup-and-check) |
| `SETUP 4: Register Pytest Test Catalog` | Project Python | Same label | Registers the Pytest test catalog, then displays the resulting configuration | [Tasks-Setup and Check](#tasks-setup-and-check) |
| `CHECK 1: Refresh Environment Check Files` | Project Python | Same label | Refreshes `check_envs.json` and `check_ollama.json`, then displays the resulting configuration | [Tasks-Setup and Check](#tasks-setup-and-check) |

<br/>

!!! info "Overlap with Run Tasks"
    These configurations intentionally overlap with [Run Tasks](#run-tasks).
    The matching Task performs the setup or check operation through `preLaunchTask`;
    after it succeeds, Run and Debug executes `test_envs.tools.configuration config` to show the current configuration.

!!! note "Python interpreter"
    Setup 1 and Setup 2 use system `python`.
    “Project Python” (Setup 3 and later) means `${config:python.defaultInterpreterPath}`.

<br/>

### Run and Debug-Extension Module

<br/>

| Launch configuration | Entry point | Current status | Future purpose |
|---|---|---|---|
| `Run : Extension Module (Not Support Now)` | `test_envs.tools.extension_runner` | **Not supported now** | Extension execution with future GDB-based debugging |

<br/>

!!! warning "Not supported now"
    This configuration is a placeholder and is not part of the currently supported test workflow.
    It has no matching Task. A future implementation will connect extension modules to GDB or another target debugger.

<br/>

### Run and Debug-Report

<br/>

| Launch configuration | Entry point and arguments | Purpose | Related Task |
|---|---|---|---|
| `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | `test_envs.tools.test_result --pending --docs` | Generates every pending Pytest or Unittest report and publishes it to `docs/tests/` | [Tasks-Report](#tasks-report) |
| `REPORT-Pandoc: Convert Latest Markdown to HTML` | `test_envs.tools.pandoc_reporter --latest --format html` | Converts the latest Markdown report to HTML | [Tasks-Report](#tasks-report) |
| `REPORT-Pandoc: Convert Latest Markdown to DOCX` | `test_envs.tools.pandoc_reporter --latest --format docx` | Converts the latest Markdown to DOCX using `docx/reference/reference.docx` | [Tasks-Report](#tasks-report) |

<br/>

!!! tip "Tasks or Run and Debug?"
    These configurations overlap with [Tasks-Report](#tasks-report), but they do not use `preLaunchTask`.
    Run and Debug starts the same Python modules through `debugpy`, while Run Tasks executes them directly as foreground processes.
    Use Run Tasks for normal report generation and Run and Debug when breakpoints or debugger inspection are required.

<br/>

#### Run and Debug-Inputs

<br/>

| Input ID | Options | Current use |
|---|---|---|
| `fixtureMode` | `mock`, `hil` | Declared in `launch.json`, but no current launch configuration references it |

<br/>

## Run Tasks

<br/>

Source: `.vscode/tasks.json`    
How to use: [Test Operation: Tasks](test-operation/vscode.md#tasks)

![VS Code Tasks](imgs/vscode_task_00.png)

<br/>

!!! note "Task execution"
    Every Task runs in the foreground as a process; none sets `isBackground`.
    Setup 1 and Setup 2 use system `python`; all later Tasks use `${config:python.defaultInterpreterPath}`.

<br/>

### Tasks-Setup and Check 

<br/>

| Task label | Module | Arguments | Function |
|---|---|---|---|
| `SETUP 1: Select Operating System` | `test_envs.tools.configuration` | `select-os` | Stores the selected OS in project configuration |
| `SETUP 2: Install Python Virtual Environment` | `test_envs.test_pipeline.environment_setup` | `python` | Creates `.venv` and installs dependencies |
| `SETUP 3: Install Ollama and Local LLM` | `test_envs.test_pipeline.environment_setup` | `ollama` | Installs/checks Ollama and pulls the configured model |
| `SETUP 4: Register Pytest Test Catalog` | `test_envs.tools.test_catalog` | None | Reads Python CT markers, generates `test_catalog.json`, and synchronizes every static TEST ID picker |
| `CHECK 1: Refresh Environment Check Files` | `test_envs.tools.configuration` | `check` | Regenerates `check_envs.json` and `check_ollama.json` |
| `CHECK 2: Show Environment Configuration` | `test_envs.tools.configuration` | `config` | Prints the current project configuration |
| `CHECK 3: Run Ollama Server (Foreground)` | `test_envs.test_pipeline.environment_setup` | `serve` | Runs an Ollama server owned by the terminal Task |

<br/>

!!! note "Dedicated terminals"
    Setup 1, Setup 4, Check 3, and the AI Agent Task open a dedicated terminal.
    Closing or stopping Check 3 ends the foreground Ollama server owned by that Task.

!!! info "Also in Run and Debug"
    Setup 1 through Setup 4 and Check 1 are also exposed through [Run and Debug-Setup and Check](#run-and-debug-setup-and-check).
    In Run and Debug, each matching Task runs first through `preLaunchTask`.

<br/>

### Tasks-TEST CASE 

<br/>

| Task label | Scope | Arguments | Test group |
|---|---|---|---|
| `TEST CASE: ALL` | All CT files in `test_cases` | `--fixture-mode ${input:fixtureMode}` | Default test Task |
| `TEST CASE: TEST ID` | One selected TEST ID | `--test-id ${input:testCaseId} --fixture-mode ${input:fixtureMode}` | Non-default test Task |

<br/>

Both Tasks disable the pytest cache provider and execute `test_programs/pytest/test_cases`.

<br/>

### Tasks-AI Agent

<br/>

| Task label | Entry point | Command input | Execution flow |
|---|---|---|---|
| `TEST AI Agent: Ollama MCP Workflow` | `test_envs.mcp_server.ollama_workflow` | `${input:ollamaTestCommand}` | Reads the rule from `test_rules/`, runs allowlisted Pytest and Unittest targets, then creates Markdown and Pandoc DOCX/HTML reports |

!!! info "Rules"
    The Task prints progress for each selected Pytest TEST ID and Unittest scope.
    `all` runs every cataloged Pytest TEST ID and the complete Unittest scope;
    `default` and `uart` use the TOML rule `uart.toml` in `test_envs/configs/test_rules`.

<br/>

### Tasks-Report 

<br/>

| Task label | Entry point | Function |
|---|---|---|
| `REPORT-Mkdocs: Generate Markdown to Pytest/Unittest` | `test_envs.tools.test_result --pending --docs` | Generates every pending report and publishes it to `docs/tests/` |
| `REPORT-Pandoc: Convert Latest Markdown to HTML` | `test_envs.tools.pandoc_reporter --latest --format html` | Converts the latest Markdown to HTML |
| `REPORT-Pandoc: Convert Latest Markdown to DOCX` | `test_envs.tools.pandoc_reporter --latest --format docx` | Converts the latest Markdown to Word using `docx/reference/reference.docx` |

<br/>

!!! tip "Also in Run and Debug"
    The same report operations are available through [Run and Debug-Report](#run-and-debug-report).
    Run Tasks is the normal execution path; Run and Debug uses `debugpy` when debugger inspection is needed.

<br/>

### Tasks-MkDocs 

<br/>

| Task label | Arguments | Address / result |
|---|---|---|
| `MkDocs: Serve 8000` | `mkdocs serve` | MkDocs default local address and port 8000 |
| `MkDocs: Serve 8001` | `mkdocs serve -a 0.0.0.0:8001` | All interfaces, port 8001 |
| `MkDocs: Serve Remote ` | `mkdocs serve -a 0.0.0.0:8000` | All interfaces, port 8000 |
| `MkDocs: Build` | `mkdocs build` | Generates the static site |
| `MkDocs: Build Strict` | `mkdocs build --strict` | Treats build warnings as errors |
| `MkDocs: One HTML File` | `python scripts/make_html_site.py site mkdocs-site.html` | Puts the whole site into one file that needs no web server and no internet |
| `MkDocs: Check Documents` | `python scripts/check_docs.py` | Finds pages that do not follow `docs/SKILL.md` |

!!! note
    The `MkDocs: Serve Remote ` source label currently contains a trailing space.

<br/>

#### Tasks-Inputs

<br/>

| Input ID | Type | Options | Default | Used by |
|---|---|---|---|---|
| `testCaseId` | `pickString` | Generated from `test_catalog.json` | First registered TEST ID | `TEST CASE: TEST ID` |
| `fixtureMode` | `pickString` | `mock`, `hil` | `mock` | Both TEST CASE Tasks |
| `ollamaTestCommand` | `pickString` | `default`, `all`, `uart` | `default` | `TEST AI Agent: Ollama MCP Workflow` |

!!! note "OS selection"
    OS selection is not a Task or launch input. It is managed by `test_envs/configs/config_env.json` through the Setup 1 command.

!!! tip "New TEST ID"
    Run Setup 4 after adding or changing a `@pytest.mark.ct` test.
    VS Code must reload `.vscode/tasks.json` before a newly generated picker option appears.

<br/>

## Testing

<br/>

Source: `.vscode/settings.json`    
How to use: [Test Operation: Testing](test-operation/vscode.md#testing)

| Pytest and Unittest | Testing Coverage |
|---|---|
| ![VS Code Testing tree](imgs/vscode_testing_00.png) | ![VS Code Testing coverage](imgs/vscode_testing_01.png) |

<br/>

### Discovery model

<br/>

```text
VS Code Testing
└── Microsoft Python extension
    └── pytest adapter
        ├── test_programs/pytest
        │   └── CT test cases: mock or hil
        └── test_programs/unittest
            └── unittest.TestCase collected by pytest
```

<br/>

| Component | Current rule |
|---|---|
| Adapter | pytest only |
| Interpreter | Project `.venv` |
| Working directory | Workspace root |
| CT root | `test_programs/pytest` |
| unittest root | `test_programs/unittest` |
| File pattern | `test_*.py` from `pytest.ini` |
| Automatic discovery | Enabled on save |
| Cache provider | Disabled |

<br/>

### Discovery lifecycle

<br/>

```mermaid
flowchart LR
    OPEN["**Open** <br/> workspace"] --> LOAD["Load <br/> settings.json"]
    LOAD --> PY["Select <br/> .venv/Scripts/python.exe"]
    PY --> COL["Run pytest collection <br/> from workspace root"]
    COL --> TREE["**Unified <br/> Testing tree**"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class OPEN entry
    class COL result
    class TREE focus
```
<br/>

| Trigger | Result |
|---|---|
| Workspace open | Initial collection of both configured roots |
| Save a test file | Automatic rediscovery |
| Refresh Tests | Full manual recollection |
| Change Testing settings | Adapter restarts with the new scope |

<br/>

### Execution contracts

<br/>

| Area | Identifier | Mode | Result |
|---|---|---|---|
| pytest CT | TEST ID | Final mode is `mock` or `hil` | `<execution-id>_result.json` + `<execution-id>_test.log` |
| unittest | Test function | Fixture mode is not used | `<execution-id>_result.json` + `<execution-id>_result.log` |

!!! info "Run scope and normalization"
    The Testing panel supports running or debugging the full tree, a folder, a module, a class, or one test function.
    CT normalization is handled by `test_programs/pytest/conftest.py`; unittest normalization is handled by `test_programs/unittest/conftest.py`.

<br/>

### Discovery troubleshooting

<br/>

| Symptom | Check |
|---|---|
| No tests found | Verify both paths in `python.testing.pytestArgs` |
| Import error | Verify the `.venv` interpreter, workspace `cwd`, and `extraPaths` |
| `.venv` missing | Run `SETUP 2: Install Python Virtual Environment` |
| Duplicate unittest nodes | Keep `python.testing.unittestEnabled` set to `false` |
| Cache path warning | Keep `-p no:cacheprovider` in `pytestArgs` |

<br/>

## Python Extension

<br/>

![VS Code Python interpreter](imgs/vscode_python_00.png)

<br/>

| Stage | Interpreter |
|---|---|
| Setup 1: OS selection | System `python` |
| Setup 2: `.venv` creation | System `python` |
| Setup 3 and later | `${workspaceFolder}/.venv/Scripts/python.exe` |
| VS Code Testing | `${workspaceFolder}/.venv/Scripts/python.exe` |
| Python terminal | Automatic environment activation is disabled; activate `.venv` manually when needed |

<br/>
