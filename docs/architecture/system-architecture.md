# System Architecture

<br/>

!!! abstract "System Architecture"
    AI-driven CI/CT connects **test execution**, **result analysis**, and **documentation**.
    Every entry point uses the same repository tests and result format. The TEST ID lets you compare runs of the same scenario.
    [Detailed Design](detailed-design.md) · [Test Pipeline](test-pipeline.md) · [Report Pipeline](report-pipeline.md)

## Introduction

<br/>

Every entry point runs the same tests, and one report pipeline turns the results into documents.

```mermaid
flowchart LR
    VS["**VS Code** <br/> CLI"]
    MCP["**AI Agent** <br/> Local MCP"]
    GHA["**GitHub** <br/> Actions"]

    subgraph Host["Execution Host: Local PC, GitHub-hosted Runner, or Self-hosted Runner (Windows, Linux)"]
        RUN["pytest <br/> Unittest"] --> REC["Result JSON <br/> Test Log"]
        REC --> PIPE["Report <br/> Pipeline"]
        PIPE --> MD["**Markdown**"]
    end

    VS --> RUN
    MCP --> RUN
    GHA --> RUN
    MD --> DOCS["**MkDocs**"]
    MD --> PANDOC["Pandoc"]
    MD --> ISSUE["**GitHub Issue** <br/> comment"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class VS,MCP,GHA entry
    class REC,MD,PANDOC result
    class DOCS,ISSUE focus
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

## Overall Architecture

<br/>

The full diagram shows the parts of each group and how they connect.
For one area at a time, see [Architecture by Area](#architecture-by-area).
Parts marked `Planned` exist only as a name or an empty scaffold.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart TD
    subgraph VSCode["VS Code"]
        direction TB
        RD["Run and Debug <br/> Setup 1 to 4, Check 1 <br/> Report tools <br/> Extension module: Planned"]
        TESTING["Testing <br/> pytest adapter <br/> Test discovery"]
        TTEST["Test Tasks <br/> TEST CASE: ALL, TEST ID <br/> CT: Tier 1 <br/> TEST AI Agent"]
        TREPORT["Report Tasks <br/> REPORT-Mkdocs <br/> REPORT-Pandoc <br/> MkDocs serve, build"]
    end

    subgraph Agent["AI Agent"]
        direction TB
        HOST["MCP Host"]
        RULES["Ollama workflow <br/> test_rules"]
        MCP["Local MCP server, stdio <br/> Test list, Run, Report tools"]
        MRUN["runner <br/> Allowlist, Permission flags"]
        HOST --> MCP --> MRUN
        RULES --> MRUN
    end

    subgraph GitHub["GitHub Actions"]
        direction TB
        FORM["Issue Forms <br/> pytest, unittest, test check"]
        PARSER["continuous-test.yml <br/> issue_parser"]
        FORM --> PARSER
    end

    subgraph Host["Execution Host"]
        LOCAL["Local PC <br/> Windows, Linux, macOS <br/> Mock, HIL"]
        HOSTED["GitHub-hosted Runner <br/> Windows, Ubuntu <br/> Mock only"]
        SELF["Self-hosted Runner <br/> Windows, Ubuntu <br/> Mock, HIL"]

        subgraph Env["Test Environment"]
            direction LR
            CONFIG["Configuration <br/> config_env.json <br/> config_ollama.json"]
            VENV["Python <br/> .venv or runner Python <br/> requirements.txt"]
            CHECK["Environment check <br/> check_envs.json <br/> check_ollama.json"]
            CONFIG --> VENV --> CHECK
        end

        subgraph Tests["Test Execution"]
            direction TB
            CATALOG["test_catalog.json <br/> TEST ID catalog"]
            C1["CT-UART-001 <br/> timing"]
            C2["CT-USB-001 <br/> communication"]
            C3["CT-NETWORK-001 <br/> communication"]
            F1["Fixture 001 <br/> UART, Saleae"]
            F2["Fixture 002 <br/> USB, Digilent"]
            F3["Fixture 003 <br/> Network"]
            C4["CT-FPGA-001 <br/> functional"]
            C5["Combined CT <br/> BRIDGE, GATEWAY <br/> SOFTCORE, SYSTEM"]
            F4["Fixture 004 <br/> JTAG, FPGA"]
            F5["Fixture 007 to 010 <br/> Several Interfaces <br/> Several Equipment"]
            C6["Equipment check <br/> DIGILENT, FTDI"]
            F6["Fixture 011, 012 <br/> Digilent, FTDI <br/> Mock, HIL"]
            UNIT["unittest <br/> CT framework <br/> Python, C/C++, Firmware: Planned"]
            CATALOG --> C1 --> F1
            CATALOG --> C2 --> F2
            CATALOG --> C3 --> F3
            CATALOG --> C4 --> F4
            CATALOG --> C5 --> F5
            CATALOG --> C6 --> F6
        end

        subgraph Tiered["Tiered Runner"]
            direction TB
            STAGE["Firmware build or copy <br/> SHA-256, if configured"]
            HOSTT["Tier 1 <br/> unittest, Mock CT"]
            QEMU["Tier 1 <br/> QEMU boot, if configured"]
            FLASH["Tier 2 <br/> Device lock, Flash"]
            MEASURE["Tier 2 <br/> HIL measurement, limits"]
            RECOVER["Recovery <br/> Power cycle or Reset"]
            STAGE --> HOSTT -->|pass| QEMU -->|pass| FLASH --> MEASURE
            FLASH -->|failure| RECOVER
            MEASURE -->|session failure| RECOVER
        end

        subgraph MockBench["Mock Bench"]
            direction TB
            MIFACE["Mock Interface <br/> UART, USB <br/> JTAG, Network"]
            MEQUIP["Mock Equipment <br/> FPGA, Saleae <br/> Digilent"]
            MDUT["DUT (Mock) <br/> Simulated in software"]
            MIFACE --- MDUT
            MEQUIP -.- MDUT
        end

        subgraph Results["Test Results"]
            direction TB
            PJSON["pytest Result JSON <br/> TEST ID, Execution ID <br/> Measurement, Statistics"]
            UJSON["unittest Result JSON <br/> Execution ID <br/> Function status"]
            LOG["Test Log <br/> stdout, stderr <br/> Equipment, Interface"]
        end

        subgraph Hardware["HIL Bench"]
            direction TB
            EQUIP["Test Equipment <br/> Saleae Logic 2 <br/> Digilent WaveForms"]
            VISA["VISA instrument <br/> PyVISA, Power"]
            ADAPT["USB devices <br/> Analog Discovery 2 <br/> FTDI FT2232H"]
            IFACE["HIL fixtures: Planned <br/> UART, USB, JTAG, Network <br/> FPGA"]
        end

        TREP["Tiered Report <br/> test_reports/tiered <br/> result.json, report.md <br/> JUnit XML, Saleae CSV <br/> analysis.json"]

        subgraph Pipeline["Report Pipeline"]
            direction TB
            LOAD["result_normalizer <br/> log_parser"]
            PROMPT["Analysis input <br/> test_prompt or default_prompt <br/> Source diff: Optional"]
            LLM["Ollama, Local LLM <br/> Test, Log, Warning analysis <br/> Source review"]
            FALLBACK["Rule-based analysis"]
            ESC["codex_escalation <br/> Confidence, Repeated failure"]
            CODEX["Codex <br/> Complex failure <br/> Flag only, no call"]
            REPORTER["mkdocs_reporter <br/> Markdown generation"]
            LOAD -->|pytest| PROMPT --> LLM --> ESC
            LLM -->|offline| FALLBACK --> ESC
            ESC --> REPORTER
            ESC -.->|escalation flag| CODEX
            LOAD -->|unittest| REPORTER
        end

        MD["Canonical Markdown <br/> test_reports/markdown <br/> pytest, unittest"]

        subgraph Outputs["Report Files"]
            direction TB
            DOCS["MkDocs <br/> docs/tests, Result index"]
            PANDOC["pandoc_reporter <br/> HTML, DOCX, PDF"]
        end
    end

    subgraph Target["DUT (HIL)"]
        BOARD["Target Board <br/> Real hardware, Firmware"]
    end

    subgraph Publish["GitHub"]
        direction TB
        PAGES["GitHub Pages <br/> version tag <br/> Issue results"]
        COMMENT["github_reporter <br/> Issue comment"]
        ARTIFACT["Workflow artifact <br/> Evidence, Coverage"]
    end

    VSCode --> LOCAL
    Agent --> LOCAL
    GitHub --> HOSTED
    GitHub --> SELF
    LOCAL --> Env
    HOSTED --> Env
    SELF --> Env
    Env --> Tests
    Env -->|Task or CLI| Tiered
    Tests --> Results
    Tests -->|mock| MockBench
    Tests -->|hil, equipment check| Hardware
    Hardware -.-|signal, measure, power| Target
    Tiered -->|Tier 2| Hardware
    Tiered --> TREP
    Results --> Pipeline
    Pipeline --> MD
    MD --> Outputs
    Outputs --> Publish

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    classDef target fill:#f3f0ff,stroke:#7048e8,stroke-width:2px,color:#3b2a8c
    class RD,TESTING,TTEST,TREPORT,HOST,RULES,MCP,MRUN,FORM,PARSER,LOCAL,HOSTED,SELF entry
    class PJSON,UJSON,LOG,TREP,DOCS,PAGES,PANDOC,COMMENT,ARTIFACT result
    class LLM,MD focus
    class EQUIP,VISA,ADAPT,BOARD target
    style VSCode fill:#1c7ed611,stroke:#1c7ed6,stroke-dasharray:5 5
    style Agent fill:#1c7ed611,stroke:#1c7ed6,stroke-dasharray:5 5
    style GitHub fill:#1c7ed611,stroke:#1c7ed6,stroke-dasharray:5 5
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
    style Publish fill:#2f9e4411,stroke:#2f9e44,stroke-dasharray:5 5
    style Env fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
    style Tests fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
    style Tiered fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
    style MockBench fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
    style Target fill:#7048e811,stroke:#7048e8,stroke-width:3px
    style Hardware fill:#7048e811,stroke:#7048e8,stroke-dasharray:5 5
    style Results fill:#2f9e4411,stroke:#2f9e44,stroke-dasharray:5 5
    style Pipeline fill:#f08c0011,stroke:#f08c00,stroke-dasharray:5 5
    style Outputs fill:#2f9e4411,stroke:#2f9e44,stroke-dasharray:5 5
```

## Architecture by Area

<br/>

Each diagram below shows one area of the full diagram on its own.

| Area | What it shows |
| --- | --- |
| [VS Code](#vs-code) | What each VS Code entry runs on the local PC |
| [AI Agent](#ai-agent) | How an agent request becomes a test and a report |
| [GitHub Actions](#github-actions) | From an Issue to the runner and back to the Issue |
| [Mock and HIL](#mock-and-hil) | Which path reaches the simulated target and which reaches the real board |
| [Tiered Runner](#tiered-runner) | The order of firmware stages and the recovery path |
| [Report and Analysis](#report-and-analysis) | How a result becomes Markdown, web pages, and files |

### VS Code

Each VS Code entry starts one job on the local PC. Tests and reports are separate steps: run a test first, then a report Task.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    subgraph Host["Local PC"]
        direction LR
        SETUP["**Setup, Check** <br/> Tasks, Run and Debug"] --> ENV[".venv, Ollama <br/> test_envs/configs"]
        TEST["**Testing, Test Tasks** <br/> ALL or TEST ID"] --> RUN["pytest <br/> unittest"]
        TIER["**CT: Tier 1** <br/> Task"] --> TRUN["Tiered Runner"]
        REPORT["**REPORT** <br/> Tasks, Run and Debug"] --> PIPE["Report Pipeline <br/> Pandoc"]
        SERVE["**MkDocs** <br/> Serve, Build"] --> SITE["Documentation site"]
        RUN --> JSON["Result JSON <br/> Test Log"]
        TRUN --> TREP["Tiered Report"]
        PIPE --> MD["Markdown <br/> HTML, DOCX"]
    end

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class SETUP,TEST,TIER,REPORT,SERVE entry
    class ENV,JSON,TREP result
    class MD,SITE focus
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

How to use: [Test Operation: VS Code](../test-operation/vscode.md)

### AI Agent

An agent selects tests only from the allowlist. One call runs the test, creates the report, and returns the result. The Ollama workflow uses the same runner without the MCP server.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    AGENT["**AI Agent** <br/> MCP host"]
    subgraph Host["Local PC"]
        SERVER["Local MCP server <br/> stdio"]
        RULE["**Ollama workflow** <br/> test_rules"]
        CHECK["Validation <br/> Allowlist, HIL permission"]
        RUN["pytest <br/> unittest"]
        PIPE["Report Pipeline <br/> Ollama analysis"]
        OUT["Status, Execution ID <br/> Report paths"]
        SERVER --> CHECK
        RULE --> CHECK
        CHECK --> RUN --> PIPE --> OUT
    end
    AGENT -->|request| SERVER

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class AGENT,RULE entry
    class PIPE result
    class OUT focus
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

Details: [AI Agent & MCP](ai-agent-mcp.md) · How to use: [Test Operation: AI Agent](../test-operation/ai-agent.md)

### GitHub Actions

An Issue Form selects the test, the host, and the operating system. The result returns to the same Issue. A test check only detects the environment, so it skips the Report Pipeline.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    ISSUE["**Issue Form** <br/> pytest, unittest, <br/> test check"]
    PARSER["Request job <br/> issue_parser"]
    subgraph Host["Selected Runner"]
        HOSTED["GitHub-hosted <br/> Mock only"]
        SELF["Self-hosted <br/> Mock, HIL"]
        TEST["Run test <br/> or check environment"]
        PIPE["Report Pipeline <br/> HTML, DOCX"]
        HOSTED --> TEST
        SELF --> TEST
        TEST --> PIPE
    end
    COMMENT["**Issue comment**"]
    ART["Workflow artifact <br/> Kept for 1 day"]
    ISSUE --> PARSER
    PARSER --> HOSTED
    PARSER --> SELF
    PIPE --> ART
    ART --> PUB["Publish job <br/> ct-result branches"]
    PUB --> COMMENT
    PUB --> SITE["**Result page** <br/> GitHub Pages"]
    COMMENT -.->|link| SITE

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class ISSUE entry
    class PIPE,ART,PUB result
    class COMMENT,SITE focus
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

A version tag deploys the documentation site in a separate workflow. The site shows the results committed to `docs/tests/` and the results of the Issue requests. An Issue request deploys the documentation of the latest version tag again with its new result, so unreleased documentation stays off the site. See [Site branches](../test-operation/github-actions.md#site-branches).

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    TESTS["Committed results <br/> docs/tests"] --> BUILD
    ISSUES[("Test Results <br/> ct-result branches")] --> BUILD
    TAG["**Version tag** <br/> or manual run"] --> BUILD["mkdocs build <br/> strict"] --> PAGES["**GitHub Pages**"]
    BUILD --> REL["GitHub Release <br/> Site ZIP, tag only"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TAG,TESTS,ISSUES entry
    class BUILD,REL result
    class PAGES focus
```

How to use: [Test Operation: GitHub](../test-operation/github-actions.md)

### Mock and HIL

All CT cases run in Mock mode. In `hil` mode, `FIXTURE-011` and `FIXTURE-012` check the connected equipment without a target. Only Tier 2 of the Tiered Runner reaches a real board today.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    subgraph Host["Execution Host"]
        CASE["**Test case** <br/> TEST ID"] --> FIX["Fixture <br/> fixture_mode"]
        FIX -->|mock| MTOOL["Mock Interface <br/> Mock Equipment"]
        FIX -->|hil| PLAN["Fixture 011, 012 <br/> Digilent, FTDI check <br/> Others: Planned"]
        MTOOL --- MDUT["DUT (Mock) <br/> Simulated in software"]
        TIER["**Tiered Runner** <br/> Tier 2"] --> HTOOL["Saleae, Digilent <br/> VISA, Power"]
    end
    HTOOL -.-|signal, measure| BOARD["**DUT (HIL)** <br/> Target Board"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    classDef target fill:#f3f0ff,stroke:#7048e8,stroke-width:2px,color:#3b2a8c
    class CASE,TIER entry
    class MTOOL,MDUT result
    class HTOOL,BOARD target
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

Details: [Test Interface](../test-framework/test-interface.md) · [Test Equipment](../test-framework/test-equipment.md) · [Fixtures](../test-framework/fixtures.md)

### Tiered Runner

Tier 1 always runs unittest and Mock CT. The firmware image and QEMU stages run only when the profile configures them. Tier 2 starts only after Tier 1 passes, and needs the firmware image, QEMU, `--hil`, and HIL permission.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    subgraph Host["Execution Host"]
        IMG["**Firmware image** <br/> If configured"] --> T1["Tier 1 <br/> unittest, Mock CT"]
        T1 -->|pass| QEMU["Tier 1 <br/> QEMU, if configured"]
        QEMU -->|pass| FLASH["Tier 2 <br/> Flash"]
        FLASH -->|pass| MEAS["Tier 2 <br/> Measure, limits"]
        FLASH -->|failure| REC["Recovery <br/> Power cycle or Reset"]
        MEAS -->|session failure| REC
    end
    FLASH -.- BOARD["**DUT (HIL)** <br/> Target Board"]
    MEAS -.- BOARD

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    classDef target fill:#f3f0ff,stroke:#7048e8,stroke-width:2px,color:#3b2a8c
    class IMG entry
    class T1,QEMU result
    class FLASH,MEAS,BOARD target
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

Details: [Mock / QEMU / HIL](mock-qemu-hil.md)

### Report and Analysis

Only pytest results use the Local LLM. Unittest results go directly to Markdown. The escalation check records a flag; it does not call Codex.

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart LR
    subgraph Host["Execution Host"]
        RES["**Result JSON** <br/> Test Log"] -->|pytest| LLM["Ollama <br/> Local LLM"]
        LLM -->|offline| RULE["Rule-based <br/> analysis"]
        LLM --> ESC["Escalation check"]
        RULE --> ESC
        ESC --> MD["Markdown"]
        RES -->|unittest| MD
        MD --> DOCS["MkDocs pages"]
        MD --> PANDOC["HTML, DOCX, PDF"]
    end
    ESC -.->|flag| CODEX["Codex <br/> Complex failure"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class RES entry
    class LLM,RULE,DOCS,PANDOC result
    class MD focus
    style Host fill:#ffffff00,stroke:#343a40,stroke-width:3px
```

Details: [Report Pipeline](report-pipeline.md)

## Components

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

