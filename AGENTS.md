# AI-driven Continuous Testing Architecture

## Agent Guide

Read this section first. This file holds only the core rules. Open the [Detailed Design](docs/architecture/detailed-design.md) section that covers your change.

| Task | Command |
|---|---|
| Run all tests | `python -m pytest` |
| Run CT in Mock mode | `python -m pytest test_programs/pytest/test_cases --fixture-mode=mock` |
| Run unit tests | `python -m pytest test_programs/unittest` |
| Run Tier 1 host tests | `python -m test_envs.test_pipeline.tiered` |
| Regenerate the TEST ID catalog | `python -m test_envs.tools.test_catalog` |
| Generate the latest report | `python -m test_envs.tools.test_result` |
| Check the documentation site | `python -m mkdocs build --strict` and `python scripts/check_docs.py` |

| Rule | Detail |
|---|---|
| Use the project `.venv` Python | [Python Environment Setup](docs/architecture/detailed-design.md#python-environment-setup) |
| Never enable HIL without the user's explicit request | HIL drives real hardware; `PYTEST_HIL_ALLOW` is `false` by default |
| Regenerate the catalog after changing `@pytest.mark.ct` | It also updates the VS Code, Issue Form, and workflow choices |
| Do not edit generated files by hand | `test_catalog.json`, `docs/tests/`, `test_reports/` |
| Read `docs/SKILL.md` before editing `docs/` | Skill `write-docs`: page layout, headings, boxes, tabs, tables, Mermaid, links |
| Keep the full architecture diagram identical in three files | `AGENTS.md`, `README.md`, `docs/architecture/system-architecture.md` (Overall Architecture) |
| Keep this file short | `CLAUDE.md` loads it in every session; put details in the Detailed Design page |

## Skills

A skill is a file `SKILL.md`: the steps and rules for one kind of work. Claude Code and Codex read the whole file before they start such work.

| Skill | Read it before you | File |
|---|---|---|
| `write-docs`: how to write a page of the site | add, change, rename, or split a page in `docs/` | [docs/SKILL.md](docs/SKILL.md) |

The entries for the agents are `.claude/skills/write-docs/SKILL.md` and `.agents/skills/write-docs/SKILL.md`; the text is only in `docs/SKILL.md`.

## Core Principles

| Item | Definition |
|---|---|
| Development front-end | VS Code |
| Python runtime | Project-local `.venv` |
| Unit test | `unittest` |
| Continuous test | `pytest` |
| Local LLM runtime | Ollama |
| Primary model | Configurable Ollama model |
| Escalation agent | Codex |
| Human-readable result | Markdown |
| Web documentation | MkDocs |
| Document conversion | Pandoc |
| External test control | Local MCP `stdio` server with allowlisted tools |
| General automation | GitHub-hosted runner |
| Special environment | Optional self-hosted runner |

```text
CT = Test + Analysis + Documentation
```

## Overall Architecture

<br/>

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

| Layer | Role | Detail |
|---|---|---|
| VS Code, AI Agent, GitHub | Select the test and environment | [Run and Debug](docs/architecture/detailed-design.md#vs-code-run-and-debug), [Testing](docs/architecture/detailed-design.md#vs-code-testing), [Tasks](docs/architecture/detailed-design.md#vs-code-tasks), [GitHub](docs/architecture/detailed-design.md#github-automation) |
| Test Execution | Run pytest CT and unittest in the project `.venv`; only the equipment checks (`FIXTURE-011`, `012`) implement `hil`, the other CT fixtures fail in that mode | [Test Architecture](docs/architecture/detailed-design.md#test-architecture) |
| Tiered Runner | Run host tests, QEMU boot, then HIL with the same firmware image; writes its own report | [Mock / QEMU / HIL](docs/architecture/mock-qemu-hil.md) |
| Mock Bench | Simulate the interface, equipment, and DUT in software | [Mock / QEMU / HIL](docs/architecture/mock-qemu-hil.md) |
| HIL Bench and DUT (HIL) | Equipment checks reach the instruments only; Tier 2 of the Tiered Runner also measures the real target board; both need explicit HIL permission | [Equipment and Interface Separation](docs/architecture/detailed-design.md#equipment-and-interface-separation) |
| Report Pipeline | Convert the result JSON and log to canonical Markdown | [Execution Data](docs/architecture/detailed-design.md#test-execution-data), [Result Generation](docs/architecture/detailed-design.md#test-result-generation), [Report Schema](docs/architecture/detailed-design.md#markdown-report-schema) |
| Ollama and Codex | Analyze pytest results; rule-based fallback without Ollama; flag complex failures for Codex | [Local LLM](docs/architecture/detailed-design.md#local-llm-analysis), [Codex](docs/architecture/detailed-design.md#codex-escalation) |
| Documentation and Reports | Publish or convert the canonical Markdown; GitHub Pages shows the committed `docs/tests/` results and the Issue results from the `ct-result_NNNN` branches | [Documentation Outputs](docs/architecture/detailed-design.md#documentation-outputs) |

## Key Contracts

| Contract | Rule |
|---|---|
| TEST ID | pytest only: `CT-<TARGET>-<NNN>`, unique, defined in `@pytest.mark.ct` |
| Execution ID | pytest and unittest: `YYYYMMDD_HHMMSS_ffffff`; every artifact of one run reuses it |
| Required marker fields | `test_id`, `category`, `fixture_id`, `fixture_mode` |
| Fixture naming | `test_fixture_<NNN>_*.py` uses `fixture_<NNN>` and `FIXTURE-<NNN>` |
| Fixture mode priority | CLI `--fixture-mode`, then the marker |
| Canonical report | Markdown in `test_reports/markdown/`; report generation never runs the test again |
| Local LLM | pytest results only; never used for unittest |
| GitHub HIL | Self-hosted runner only; never falls back to Mock |

## Commits

**No AI agent names itself in a commit or a pull request:** no `Co-Authored-By:` line and no "Generated with" line, neither Claude Code nor Codex, also when its own settings ask for it. GitHub would list it as a contributor.

## Where to Look

| Topic | Page |
|---|---|
| Full contracts and schemas | [Detailed Design](docs/architecture/detailed-design.md) |
| Repository layout | [Repository Structure](docs/architecture/detailed-design.md#repository-structure) |
| Add a test, interface, or instrument | [Extension Guide](docs/developer-guide/extension-guide.md) |
| Configuration files | [Configuration](docs/developer-guide/configuration.md) |
| Documentation style | [docs/SKILL.md](docs/SKILL.md) |
