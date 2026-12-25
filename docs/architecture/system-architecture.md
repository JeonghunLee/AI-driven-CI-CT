# System Architecture

<br/>

!!! abstract "System Architecture"
    AI-driven CI/CT connects **test execution**, **result analysis**, and **documentation**.
    Every entry point uses the same repository tests and result format. The TEST ID lets you compare runs of the same scenario.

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

```mermaid
---
config:
  flowchart:
    curve: step
---
flowchart TD
    subgraph VSCode["VS Code"]
        direction TB
        RD["Run and Debug <br/> Setup 1 to 4, Check 1 <br/> Extension module <br/> Python, pytest debug"]
        TESTING["Testing <br/> pytest adapter <br/> Test discovery"]
        TTEST["Test Tasks <br/> TEST CASE: ALL, TEST ID <br/> CT: Tier 1 <br/> TEST AI Agent"]
        TREPORT["Report Tasks <br/> REPORT-Mkdocs <br/> REPORT-Pandoc <br/> MkDocs serve, build"]
    end

    subgraph Agent["AI Agent"]
        direction TB
        HOST["MCP Host"]
        RULES["Ollama workflow <br/> test_rules"]
        MCP["Local MCP server, stdio <br/> Test list, Run, Report tools <br/> Allowlist, Permission flags"]
        HOST --> MCP
        RULES --> MCP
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
            F4["Fixture 004, 005 <br/> JTAG and FPGA, Full HIL"]
            UNIT["unittest <br/> CT framework, Python <br/> C/C++, Firmware"]
            CATALOG --> C1 --> F1
            CATALOG --> C2 --> F2
            CATALOG --> C3 --> F3
        end

        subgraph Tiered["Tiered Runner"]
            direction TB
            STAGE["Firmware build or copy <br/> SHA-256"]
            HOSTT["Tier 1 <br/> unittest, Mock CT"]
            QEMU["Tier 1 <br/> QEMU boot, ready_line"]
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
            IFACE["Test Interface <br/> UART, USB <br/> JTAG, Network"]
            EQUIP["Test Equipment <br/> FPGA, Saleae Logic 2 <br/> Digilent WaveForms"]
            VISA["VISA instrument <br/> PyVISA, Power"]
        end

        TREP["Tiered Report <br/> test_reports/tiered <br/> result.json, report.md <br/> JUnit XML, Saleae CSV <br/> analysis.json"]

        subgraph Pipeline["Report Pipeline"]
            direction TB
            LOAD["result_normalizer <br/> log_parser"]
            PROMPT["Analysis input <br/> test_prompt or default_prompt <br/> Source diff"]
            LLM["Ollama, Local LLM <br/> Test, Log, Warning analysis <br/> Source review"]
            FALLBACK["Rule-based analysis"]
            ESC["codex_escalation <br/> Confidence, Repeated failure"]
            CODEX["Codex <br/> Complex failure"]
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
        PAGES["GitHub Pages <br/> version tag"]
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
    Tests -->|hil| Hardware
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
    class RD,TESTING,TTEST,TREPORT,HOST,RULES,MCP,FORM,PARSER,LOCAL,HOSTED,SELF entry
    class PJSON,UJSON,LOG,TREP,DOCS,PAGES,PANDOC,COMMENT,ARTIFACT result
    class LLM,MD focus
    class IFACE,EQUIP,VISA,BOARD target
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

