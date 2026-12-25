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
| Check the documentation site | `python -m mkdocs build --strict` |

| Rule | Detail |
|---|---|
| Use the project `.venv` Python | [Python Environment Setup](docs/architecture/detailed-design.md#python-environment-setup) |
| Never enable HIL without the user's explicit request | HIL drives real hardware; `PYTEST_HIL_ALLOW` is `false` by default |
| Regenerate the catalog after changing `@pytest.mark.ct` | It also updates the VS Code, Issue Form, and workflow choices |
| Do not edit generated files by hand | `test_catalog.json`, `docs/tests/`, `test_reports/` |
| Read `RULE_MKDOCS.md` before editing `docs/` | Page layout, admonitions, Mermaid style |
| Keep this file short | `CLAUDE.md` loads it in every session; put details in the Detailed Design page |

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
flowchart TD
    subgraph Entry["Entry Points"]
        VS["VS Code <br/> Testing, Tasks, Run and Debug"]
        AGENT["AI Agent <br/> test_envs.mcp_server"]
        GH["GitHub Issue <br/> continuous-test.yml"]
    end

    subgraph Tests["Test Execution"]
        CT["pytest <br/> test_programs/pytest"]
        UNIT["unittest <br/> test_programs/unittest"]
    end

    TIER["Tiered Runner <br/> test_pipeline.tiered"]

    MOCK["Mock <br/> Interface, Equipment"]
    QEMU["QEMU <br/> Firmware boot"]

    subgraph Hardware["HIL Bench"]
        IFACE["Test Interface <br/> UART, USB, JTAG, Network"]
        EQUIP["Test Equipment <br/> FPGA, Saleae, Digilent"]
        BOARD["Target Board"]
    end

    DATA["Result JSON <br/> Test Log"]
    PIPE["Report Pipeline <br/> test_pipeline.pipeline"]

    subgraph Analysis["AI Analysis"]
        LLM["Ollama <br/> Local LLM"]
        CODEX["Codex <br/> Complex failure"]
    end

    MD["Markdown <br/> test_reports/markdown"]

    subgraph Outputs["Reports"]
        DOCS["MkDocs <br/> docs/tests"]
        PANDOC["Pandoc <br/> HTML, DOCX, PDF"]
        ISSUE["Issue Comment <br/> github_reporter"]
    end

    TREP["Tiered Report <br/> test_reports/tiered"]

    Entry --> Tests
    VS --> TIER
    TIER -->|Tier 1| Tests
    TIER -->|Tier 1| QEMU
    TIER -->|Tier 2| Hardware
    TIER --> TREP
    CT -->|mock| MOCK
    CT -->|hil| Hardware
    IFACE & EQUIP --- BOARD
    Tests --> DATA --> PIPE
    PIPE <-->|pytest only| Analysis
    LLM -.->|escalation flag| CODEX
    PIPE --> MD --> Outputs

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    classDef target fill:#f3f0ff,stroke:#7048e8,stroke-width:2px,color:#3b2a8c
    class VS,AGENT,GH entry
    class DATA,TREP,MD,DOCS,PANDOC,ISSUE result
    class PIPE,LLM focus
    class IFACE,EQUIP,BOARD target
    style Entry fill:#1c7ed611,stroke:#1c7ed6,stroke-dasharray:5 5
    style Hardware fill:#7048e811,stroke:#7048e8,stroke-dasharray:5 5
    style Outputs fill:#2f9e4411,stroke:#2f9e44,stroke-dasharray:5 5
    style Tests fill:#868e9611,stroke:#868e96,stroke-dasharray:5 5
    style Analysis fill:#f08c0011,stroke:#f08c00,stroke-dasharray:5 5
```

| Layer | Role | Detail |
|---|---|---|
| Entry Points | Select the test and environment | [Run and Debug](docs/architecture/detailed-design.md#vs-code-run-and-debug), [Testing](docs/architecture/detailed-design.md#vs-code-testing), [Tasks](docs/architecture/detailed-design.md#vs-code-tasks), [GitHub](docs/architecture/detailed-design.md#github-automation) |
| Test Execution | Run pytest CT and unittest in the project `.venv` | [Test Architecture](docs/architecture/detailed-design.md#test-architecture) |
| Tiered Runner | Run host tests, QEMU boot, then HIL with the same firmware image; writes its own report | [Mock / QEMU / HIL](docs/architecture/mock-qemu-hil.md) |
| HIL Bench | Connect to and measure the target board; explicit HIL permission required | [Equipment and Interface Separation](docs/architecture/detailed-design.md#equipment-and-interface-separation) |
| Report Pipeline | Convert the result JSON and log to canonical Markdown | [Execution Data](docs/architecture/detailed-design.md#test-execution-data), [Result Generation](docs/architecture/detailed-design.md#test-result-generation), [Report Schema](docs/architecture/detailed-design.md#markdown-report-schema) |
| AI Analysis | Analyze pytest results; rule-based fallback without Ollama; flag complex failures for Codex | [Local LLM](docs/architecture/detailed-design.md#local-llm-analysis), [Codex](docs/architecture/detailed-design.md#codex-escalation) |
| Reports | Publish or convert the canonical Markdown | [Documentation Outputs](docs/architecture/detailed-design.md#documentation-outputs) |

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

## Where to Look

| Topic | Page |
|---|---|
| Full contracts and schemas | [Detailed Design](docs/architecture/detailed-design.md) |
| Repository layout | [Repository Structure](docs/architecture/detailed-design.md#repository-structure) |
| Add a test, interface, or instrument | [Extension Guide](docs/developer-guide/extension-guide.md) |
| Configuration files | [Configuration](docs/developer-guide/configuration.md) |
| Documentation style | [RULE_MKDOCS.md](RULE_MKDOCS.md) |
