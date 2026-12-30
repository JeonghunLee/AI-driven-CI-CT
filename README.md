# AI-driven Continuous Testing

| 항목 | 구성 |
|---|---|
| Development | VS Code |
| Python | Project-local `.venv` |
| Unit Test | `unittest` |
| Continuous Test | `pytest` |
| Local LLM | Ollama |
| Result source | Markdown |
| Web documentation | MkDocs |
| Document conversion | Pandoc |
| External test control | Local MCP `stdio` server |
| Architecture / Agent guide | [AGENTS.md](AGENTS.md) |
| Documentation rules | [docs/SKILL.md](docs/SKILL.md) |

## 전체 아키텍처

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

### 핵심 규칙

| 항목 | 내용 |
|---|---|
| TEST ID | pytest 전용, `CT-<TARGET>-<NNN>` |
| Execution ID | pytest / unittest 공통, `YYYYMMDD_HHMMSS_ffffff` |
| Fixture mode 우선순위 | CLI `--fixture-mode` → Marker |
| 원본 리포트 | `test_reports/markdown/`의 Markdown |
| Local LLM | pytest 결과만 분석 |
| GitHub HIL | Self-hosted Runner에서만 실행 |

전체 규칙과 명령: [AGENTS.md](AGENTS.md)

### 상세 설계 보기

| 주제 | 문서 |
|---|---|
| 전체 상세 설계 | [Detailed Design](docs/architecture/detailed-design.md) |
| VS Code | [Run and Debug](docs/architecture/detailed-design.md#vs-code-run-and-debug) · [Testing](docs/architecture/detailed-design.md#vs-code-testing) · [Tasks](docs/architecture/detailed-design.md#vs-code-tasks) |
| 테스트 구조 | [Test Architecture](docs/architecture/detailed-design.md#test-architecture) |
| 결과 데이터 | [Test Execution Data](docs/architecture/detailed-design.md#test-execution-data) · [Test Result Generation](docs/architecture/detailed-design.md#test-result-generation) |
| AI 분석 | [Local LLM Analysis](docs/architecture/detailed-design.md#local-llm-analysis) · [Codex Escalation](docs/architecture/detailed-design.md#codex-escalation) |
| GitHub 자동화 | [GitHub Automation](docs/architecture/detailed-design.md#github-automation) |
| 단계별 검증 | [Mock / QEMU / HIL](docs/architecture/mock-qemu-hil.md) |

## Setup Python venv  

```
python -m venv .venv
```

```
.\.venv\Scripts\Activate.ps1
```

or

```powershell 
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\.venv\Scripts\Activate.ps1
```


```
(.venv) PS D:\Works\git\AI-driven-CI-CT> pip install -r requirements.txt
```


## Repository Structure

```text
.
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── pytest_request.yml
│   │   ├── unittest_request.yml
│   │   └── test_check.yml
│   └── workflows/
│       ├── continuous-test.yml
│       ├── github_pages.yaml
│       └── result_branch.yml
├── AGENTS.md, CLAUDE.md
├── .claude/skills/, .agents/skills/
├── scripts/{check_docs.py,make_html_site.py,site_pages.py}
├── docs/
│   ├── SKILL.md
│   ├── index.md
│   ├── overview/core-features.md
│   ├── architecture/
│   │   ├── system-architecture.md
│   │   ├── detailed-design.md
│   │   ├── ai-agent-mcp.md
│   │   ├── test-pipeline.md
│   │   ├── mock-qemu-hil.md
│   │   └── report-pipeline.md
│   ├── getting-started/quick-start.md
│   ├── python_environment.md
│   ├── vscode_environment.md
│   ├── local_llm_environment.md
│   ├── mcp_environment.md
│   ├── github_environment.md
│   ├── pytest_framework.md
│   ├── unittest_framework.md
│   ├── test-framework/
│   │   ├── test-interface.md
│   │   ├── test-equipment.md
│   │   └── fixtures.md
│   ├── pytest_operation.md
│   ├── unittest_operation.md
│   ├── test-operation/
│   │   ├── vscode.md
│   │   ├── ai-agent.md
│   │   └── github-actions.md
│   ├── developer-guide/
│   │   ├── configuration.md
│   │   ├── repository-structure.md
│   │   └── extension-guide.md
│   ├── test-results/overview.md
│   └── tests/{groups,pytest,unittest}/
├── test_envs/
│   ├── configs/
│   │   ├── config_env.json
│   │   ├── test_equipments.toml
│   │   ├── test_interface.toml
│   │   ├── config_ollama.json
│   │   └── test_rules/
│   ├── mcp_server/{ollama_workflow.py,runner.py,server.py}
│   ├── tool_github/{github_reporter,issue_parser.py,latency.py,group_page.py,result_site.py}
│   ├── test_pipeline/{environment_setup.py,pipeline.py,tiered.py}
│   └── tools/
├── test_programs/{pytest,unittest}/
└── test_reports/
```

## 구성

- VS Code Testing / Run and Debug
- Python Unit Test
- C/C++ / Firmware extension structure
- Integration / Functional / Hardware CT
- Test Equipment / Test Interface separation
- Mock UART / Mock Saleae UART Timing CT
- Ollama Local LLM
- Markdown execution history
- GitHub-hosted runner
- Optional self-hosted hardware runner
- Codex escalation

## 환경 준비

| Platform | Bootstrap Python |
|---|---|
| Windows | `python` |
| Linux | `python3` |
| macOS | `python3` |

```text
python -m test_envs.test_pipeline.environment_setup python --platform config
```

### VS Code 실행 구분

| 영역 | 포함 항목 |
|---|---|
| Run and Debug | Setup, check, extension, report, current Python, current pytest |
| Tasks | Python setup, Ollama setup, environment check, foreground server |
| Launch background process | None |

| Run and Debug Setup | 실행 방식 |
|---|---|
| Setup 1 | OS selection → `test_envs/configs/config_env.json` |
| Setup 2 | `preLaunchTask` → Python setup Task |
| Setup 3 | `preLaunchTask` → Ollama setup Task |
| Setup 4 | `preLaunchTask` → Pytest catalog registration Task |
| Check 1 | `preLaunchTask` → Environment check Task |
| Launch completion | `test_envs.tools.configuration config` → immediate exit |

| Setup 1 runtime | 값 |
|---|---|
| Launch Python | `python` |
| Task Python | `python` |
| `.venv` detected | System Python re-exec |
| System Python detected | Direct execution |
| Resolution source | `sys._base_executable` |

| Setup 1 OS input | 값 |
|---|---|
| Default | `auto` |
| Options | `auto`, `windows`, `linux`, `macos` |
| Config source | `test_envs/configs/config_env.json` → `os` |
| Host mismatch | Setup stop |
| Setup 1·2 Python | `python` |
| Setup 3+ Python | `${config:python.defaultInterpreterPath}` |
| OS-specific path | `.vscode/settings.json` only |
| Testing interpreter sync | Setup 1 → `.vscode/settings.json` |
| Test discovery | Save-triggered automatic discovery |
| VS Code pytest cache | Disabled |

### VS Code Testing

| Adapter | Discovery path | Implementation |
|---|---|---|
| pytest | `test_programs/pytest` | pytest |
| pytest | `test_programs/unittest` | `unittest.TestCase` |
| CT framework unittest | `test_programs/unittest/ct_framework/python` | pytest |

| TEST Task | Scope | VS Code group |
|---|---|---|
| `TEST CASE: ALL` | All registered TEST cases | Default test |
| `TEST CASE: TEST ID` | Marker `test_id` picker | Test |

## 테스트와 리포트

| 작업 | 명령 |
|---|---|
| 전체 TEST | `python -m pytest` |
| CT | `python -m pytest test_programs/pytest -m ct -s` |
| Pytest catalog registration | `python -m test_envs.tools.test_catalog` |
| Latest Markdown | `python -m test_envs.tools.test_result` |
| Pending Markdown | `python -m test_envs.tools.test_result --pending` |
| MkDocs publish | `python -m test_envs.tools.test_result --pending --docs` |
| Source review | `python -m test_envs.tools.test_result --pending --docs --source-review` |

| Pending status | Output |
|---|---|
| Running | `[1/5] RUNNING 003s <TEST-ID> / <Execution-ID>` |
| Complete | `[1/5] COMPLETE 008s <TEST-ID> / <Execution-ID>` |
| Error | `[1/5] ERROR 008s <TEST-ID> / <Execution-ID>` |
| Interval | `1 second` |

## Configuration

```text
test_envs/configs/
├── config_env.json
├── test_equipments.toml
├── test_interface.toml
├── config_ollama.json
└── test_rules/
```

### `test_envs/configs/config_env.json` and `config_ollama.json`

```json
{
  "version": 1,
  "os": "auto",
  "time": {
    "timezone": "Asia/Seoul",
    "utc_offset_hours": 9
  },
  "ollama": {
    "url": "http://127.0.0.1:11434",
    "selected_model": "deepseek-r1:7b",
    "default_prompt": "analyze the test result and provide a detailed report with recommendations for improvement.",
    "max_timeout_s": 120,
    "max_retry": 1
  }
}
```

| Key | 값 |
|---|---|
| `os` | `auto`, `windows`, `linux`, `macos` |
| `time.timezone` | `Asia/Seoul` |
| `time.utc_offset_hours` | `9` |
| `ollama.url` | Local LLM endpoint |
| `ollama.selected_model` | Ollama model name |
| `ollama.default_prompt` | Default analysis instruction |
| `ollama.max_timeout_s` | Request timeout |
| `ollama.max_retry` | Retry count |

| Prompt priority | Rule |
|---:|---|
| 1 | `@pytest.mark.ct(test_prompt="...")` non-empty value |
| 2 | `ollama.default_prompt` |

| Model selection priority | Source |
|---:|---|
| 1 | CLI `--model` |
| 2 | `OLLAMA_MODEL` |
| 3 | `test_envs/configs/config_ollama.json` |
| Missing | Configuration error |

### `test_reports/checks/check_envs.json` and `check_ollama.json`

| Check | Field |
|---|---|
| OS configuration | `os.configured` |
| OS detection | `os.detected`, `os.name` |
| Python installation | `python.installed` |
| Python runtime | `python.executable`, `python.version` |
| Ollama installation | `ollama.installed` |
| Ollama runtime | `ollama.executable`, `ollama.version`, `ollama.available` |
| Selected model | `ollama.selected_model`, `ollama.selected_model_installed` |
| Installed models | `ollama.supported_models` |

| 작업 | 명령 |
|---|---|
| Environment check | `python -m test_envs.tools.configuration check` |
| Model pull/update | `python -m test_envs.test_pipeline.environment_setup ollama --platform config` |
| Foreground server | `python -m test_envs.test_pipeline.environment_setup serve --platform config` |
| Report model override | `python -m test_envs.tools.test_result --model "<ollama-model>:<tag>"` |

| Ollama server state | Setup behavior | Completion behavior |
|---|---|---|
| Existing server | Reuse | Preserve |
| Setup task | No server start | Foreground server required |
| VS Code foreground task | Explicit start | Task stop |
| Foreground task + existing server | Duplicate start blocked | Exit `0` |
| Ollama unavailable | Deterministic fallback | Markdown generation |

## 결과 구조

### ID 정의

| Identifier | 적용 대상 | 정의 위치·시점 | 용도 | 형식 |
|---|---|---|---|---|
| TEST ID | pytest only | `test_programs/pytest/test_cases` | Test case 식별 | `CT-<TARGET>-<NNN>` |
| Execution ID | pytest, unittest | Execution result 생성 시점 | Result 구분자 | `YYYYMMDD_HHMMSS_ffffff` |

| Runner | Primary key | TEST ID |
|---|---|---|
| pytest | `TEST ID + Execution ID` | Required |
| unittest | `Execution ID` | Prohibited |

```text
20260819_094832_960333
├── 20260819   # Asia/Seoul date
├── 094832     # Asia/Seoul time
└── 960333     # Microseconds
```

| Time field | 설정 | 처리 |
|---|---|---|
| Timezone | `config_env.json` → `time.timezone` | SeoulTime 이름 |
| UTC offset | `config_env.json` → `time.utc_offset_hours` | SeoulTime 보정값 |
| Date·Time | `configured_now()` | Config 값 적용 |
| Microseconds | `%f` | 6자리 |

| Artifact | ID 처리 | 검색 Key |
|---|---|---|
| Result JSON | Execution ID 생성 | Execution ID |
| Test log | Execution ID 재사용 | Execution ID |
| Local LLM log | Execution ID 재사용 | Execution ID |
| Markdown | Execution ID 재사용 | Execution ID |
| Pandoc | Execution ID 재사용 | Execution ID |

```text
Execution ID 검색
├── Result JSON
├── Test log
├── Local LLM log
├── Markdown
└── Pandoc
```

```text
docx/
└── reference.docx

test_reports/
├── results/
│   ├── pytest/test_cases/<test-id>/
│   │   ├── <execution-id>_result.json
│   │   └── <execution-id>_test.log
│   └── unittest/
│       ├── <execution-id>_result.json
│       └── <execution-id>_result.log
├── local_llm/
│   └── <execution-id>_local_llm.log
├── pandocs/
│   ├── pytest/test_cases/<test-id>/
│   │   └── <execution-id>_result.{html,pdf,docx}
│   └── unittest/
│       └── <execution-id>_result.{html,pdf,docx}
└── markdown/
    ├── pytest/test_cases/<test-id>/
    │   └── <execution-id>_result.md
    └── unittest/
        └── <execution-id>_result.md
```

| Artifact | 역할 |
|---|---|
| `test_reports/markdown/pytest/test_cases/<test-id>/<execution-id>_result.md` | Canonical human-readable result |
| `test_reports/markdown/unittest/<execution-id>_result.md` | unittest Execution Markdown |
| `<execution-id>_result.json` | Result, measurement, analysis, escalation |
| `<execution-id>_test.log` | Test, stdout, stderr, equipment, interface log |
| `<execution-id>_result.log` | unittest function status and failure detail |
| `docs/tests/pytest/<test-id>.md` | Latest pytest page |
| `docs/tests/pytest/<test-id>__<execution-id>.md` | pytest execution page |
| `docs/tests/unittest/<execution-id>.md` | unittest execution page |

## Pandoc 변환

| Format | 명령 | 추가 요구사항 |
|---|---|---|
| HTML | `python -m test_envs.tools.pandoc_reporter --latest --format html` | Pandoc PATH |
| DOCX | `python -m test_envs.tools.pandoc_reporter --latest --format docx` | Pandoc PATH + `docx/reference/reference.docx` |
| PDF | `python -m test_envs.tools.pandoc_reporter --latest --format pdf` | Pandoc PATH + PDF engine |

## 실제 장비 확장

| Layer | Path |
|---|---|
| Test Case | `test_programs/pytest/test_cases/` |
| Equipment Controller | `test_programs/pytest/test_equipments/` |
| DUT Interface | `test_programs/pytest/test_interfaces/` |
| Fixture composition | `test_programs/pytest/fixtures/` |
| Fixture registration / result lifecycle | `test_programs/pytest/conftest.py` |
| CT marker | `@pytest.mark.ct(...)` |
| Result fixture | `ct_result` |

| Fixture composition | Test case | TEST ID |
|---|---|---|
| UART + Saleae | `test_fixture_001_uart_timing.py` | `CT-UART-001` |
| USB + Digilent | `test_fixture_002_usb_loopback.py` | `CT-USB-001` |
| Network | `test_fixture_003_network_loopback.py` | `CT-NETWORK-001` |
| JTAG + FPGA | `test_fixture_004_fpga_program.py` | `CT-FPGA-001` |
| UART + USB + Saleae + Digilent | `test_fixture_007_usb_uart_bridge.py` | `CT-BRIDGE-001` |
| USB + Network + Digilent | `test_fixture_008_usb_network_gateway.py` | `CT-GATEWAY-001` |
| UART + FPGA + Saleae | `test_fixture_009_fpga_console_timing.py` | `CT-SOFTCORE-001` |
| UART + USB + Network + JTAG + FPGA + Saleae + Digilent | `test_fixture_010_system_loopback.py` | `CT-SYSTEM-001` |
| Digilent | `test_fixture_011_digilent_monitor.py` | `CT-DIGILENT-001` |
| Digilent | `test_fixture_011_digilent_scope.py` | `CT-DIGILENT-002` |
| Digilent | `test_fixture_011_digilent_logic.py` | `CT-DIGILENT-003` |
| Digilent | `test_fixture_011_digilent_pattern.py` | `CT-DIGILENT-004` |
| Digilent | `test_fixture_011_digilent_wavegen.py` | `CT-DIGILENT-005` |
| Digilent | `test_fixture_011_digilent_supply.py` | `CT-DIGILENT-006` |
| Digilent | `test_fixture_011_digilent_voltmeter.py` | `CT-DIGILENT-007` |
| Digilent | `test_fixture_011_digilent_spectrum.py` | `CT-DIGILENT-008` |
| Digilent | `test_fixture_011_digilent_trigger.py` | `CT-DIGILENT-009` |
| Digilent | `test_fixture_011_digilent_uart.py` | `CT-DIGILENT-010` |
| Digilent | `test_fixture_011_digilent_impedance.py` | `CT-DIGILENT-011` |
| Digilent | `test_fixture_011_digilent_pattern_bus.py` | `CT-DIGILENT-012` |
| Digilent | `test_fixture_011_digilent_shapes.py` | `CT-DIGILENT-013` |
| Digilent | `test_fixture_011_digilent_two_channels.py` | `CT-DIGILENT-014` |
| Digilent | `test_fixture_011_digilent_network.py` | `CT-DIGILENT-015` |
| Digilent | `test_fixture_011_digilent_spi.py` | `CT-DIGILENT-016` |
| Digilent | `test_fixture_011_digilent_i2c.py` | `CT-DIGILENT-017` |
| Digilent | `test_fixture_011_digilent_negative_supply.py` | `CT-DIGILENT-018` |
| Digilent | `test_fixture_011_digilent_info.py` | `CT-DIGILENT-019` |
| Digilent | `test_fixture_011_digilent_static_io.py` | `CT-DIGILENT-020` |
| Digilent | `test_fixture_011_digilent_pwm.py` | `CT-DIGILENT-021` |
| Digilent | `test_fixture_011_digilent_phase.py` | `CT-DIGILENT-022` |
| Digilent | `test_fixture_011_digilent_fast_pattern.py` | `CT-DIGILENT-023` |
| Digilent | `test_fixture_011_digilent_slow_pattern.py` | `CT-DIGILENT-024` |
| Digilent | `test_fixture_011_digilent_logic_rates.py` | `CT-DIGILENT-025` |
| Digilent | `test_fixture_011_digilent_logic_trigger.py` | `CT-DIGILENT-026` |
| Digilent | `test_fixture_011_digilent_scope_rates.py` | `CT-DIGILENT-027` |
| Digilent | `test_fixture_011_digilent_scope_ranges.py` | `CT-DIGILENT-028` |
| FTDI | `test_fixture_012_ftdi_loopback.py` | `CT-FTDI-001` |
| FTDI | `test_fixture_012_ftdi_engine.py` | `CT-FTDI-002` |
| FTDI | `test_fixture_012_ftdi_sizes.py` | `CT-FTDI-003` |
| FTDI | `test_fixture_012_ftdi_patterns.py` | `CT-FTDI-004` |
| FTDI | `test_fixture_012_ftdi_bits.py` | `CT-FTDI-005` |
| FTDI | `test_fixture_012_ftdi_clock.py` | `CT-FTDI-006` |
| FTDI | `test_fixture_012_ftdi_clock_range.py` | `CT-FTDI-007` |
| FTDI | `test_fixture_012_ftdi_throughput.py` | `CT-FTDI-008` |
| FTDI | `test_fixture_012_ftdi_latency.py` | `CT-FTDI-009` |
| FTDI | `test_fixture_012_ftdi_both_channels.py` | `CT-FTDI-010` |
| FTDI | `test_fixture_012_ftdi_reopen.py` | `CT-FTDI-011` |
| FTDI | `test_fixture_012_ftdi_gpio.py` | `CT-FTDI-012` |
| FTDI | `test_fixture_012_ftdi_spi.py` | `CT-FTDI-013` |
| FTDI | `test_fixture_012_ftdi_i2c.py` | `CT-FTDI-014` |
| FTDI | `test_fixture_012_ftdi_jtag.py` | `CT-FTDI-015` |
| FTDI | `test_fixture_012_ftdi_uart.py` | `CT-FTDI-016` |

| Interface | Mock implementation | unittest | CT |
|---|---|---|---|
| UART | `test_interfaces/uart/mock/mock_uart.py` | `test_mock_uart.py` | `CT-UART-001` |
| USB | `test_interfaces/usb/mock/mock_usb.py` | `test_mock_usb.py` | `CT-USB-001` |
| Network | `test_interfaces/network/mock/mock_network.py` | `test_mock_network.py` | `CT-NETWORK-001` |

| TEST CASE registration | 값 |
|---|---|
| Source | `@pytest.mark.ct` |
| Generated catalog | `test_programs/pytest/test_cases/test_catalog.json` |
| Catalog command | `python -m test_envs.tools.test_catalog` |
| Synchronized selection | VS Code Tasks, Pytest Issue Form, GitHub workflow dispatch, MCP, Issue parser, GitHub reporter |
| Validation | `pytest_collection_modifyitems` |
| Required fields | `test_id`, `category`, `fixture_id`, `fixture_mode` |
| Optional field | `test_prompt` |
| Fixture ID validation | `test_fixture_<NNN>_*.py` = `FIXTURE-<NNN>` |
| Fixture argument validation | Test case uses `fixture_<NNN>` |
| Fixture tool metadata | `FIXTURE_META.interfaces`, `FIXTURE_META.equipments` |
| Fixture mode metadata | `FIXTURE_META.modes.<mode>.enabled` |
| Duplicate TEST ID | Collection error |

| Tool implementation | Tool IDs |
|---|---|
| `test_interfaces/` | `uart`, `usb`, `jtag`, `network` |
| `test_equipments/` | `fpga`, `saleae`, `digilent` |

| Tool implementation | 구분 |
|---|---|
| `<tool>/mock/` | Mock |
| `<tool>/hil/` | Hardware-in-the-loop |

| Mode | Field | Source |
|---|---|---|
| TEST | `fixture_mode` | `@pytest.mark.ct` / CLI override |
| Interface list | `interfaces` | Fixture `FIXTURE_META` |
| Equipment list | `equipments` | Fixture `FIXTURE_META` |
| Interface | `interface_mode` | Effective fixture mode |
| Equipment | `equipment_mode` | Effective fixture mode / `none` |

| Fixture | Combination |
|---|---|
| `fixture_001_uart_saleae.py` | UART + Saleae |
| `fixture_002_usb_digilent.py` | USB + Digilent |
| `fixture_003_network.py` | Network |
| `fixture_004_jtag_fpga.py` | JTAG + FPGA |
| `fixture_005_full_hil.py` | Full HIL gate |
| `fixture_007_uart_usb_saleae_digilent.py` | UART + USB + Saleae + Digilent |
| `fixture_008_usb_network_digilent.py` | USB + Network + Digilent |
| `fixture_009_uart_fpga_saleae.py` | UART + FPGA + Saleae |
| `fixture_010_full_system.py` | UART + USB + Network + JTAG + FPGA + Saleae + Digilent |
| `fixture_011_digilent.py` | Digilent (Mock, HIL) |
| `fixture_012_ftdi.py` | FTDI (Mock, HIL) |

| Mode source | Priority |
|---|---:|
| CLI `--fixture-mode=mock|hil` | 1 |
| Marker `fixture_mode` | 2 |

| TEST Program | Interface Tool | Equipment Tool |
|---|---|---|
| `CT-UART-001` | `uart` | `saleae` |
| `CT-USB-001` | `usb` | `digilent` |
| `CT-NETWORK-001` | `network` | None |
| `CT-FPGA-001` | `jtag` | `fpga` |
| `CT-BRIDGE-001` | `uart`, `usb` | `saleae`, `digilent` |
| `CT-GATEWAY-001` | `usb`, `network` | `digilent` |
| `CT-SOFTCORE-001` | `uart` | `fpga`, `saleae` |
| `CT-SYSTEM-001` | `uart`, `usb`, `network`, `jtag` | `fpga`, `saleae`, `digilent` |
| `CT-DIGILENT-001` ~ `028` | None | `digilent` |
| `CT-FTDI-001` ~ `016` | None | `ftdi` |

## GitHub 자동화

| 항목 | 구성 |
|---|---|
| Pytest 요청 | `pytest_request.yml`: TEST ID, `mock`/`hil`, Test Environment, OS, Revision, Coverage, Pandoc |
| Unittest 요청 | `unittest_request.yml`: All 또는 CT Framework, Test Environment, OS, Revision, Coverage, Pandoc |
| Unittest 제외 항목 | TEST ID, Fixture Mode, Target, Additional Evidence, Expected Result, MkDocs 선택 |
| 환경 확인 | `test_check.yml`: Test Environment와 OS를 선택하고 Host, OS, Python, Ollama 결과를 Issue에 자동 기록 |
| 통합 Workflow | `.github/workflows/continuous-test.yml` (`Test Request`) |
| Issue Trigger | `opened`, `edited`, `reopened`; `labeled` 이벤트는 중복 실행 방지를 위해 제외 |
| GitHub-hosted Runner + Ubuntu | `ubuntu-latest`: Mock CT, Unittest, TEST-ENV-CHECK |
| GitHub-hosted Runner + Windows | `windows-latest`: Mock CT, Unittest, TEST-ENV-CHECK |
| Self-hosted Runner + Ubuntu | `[self-hosted, linux, hw-test]` |
| Self-hosted Runner + Windows | `[self-hosted, windows, hw-test]` |
| Pytest HIL | GitHub-hosted Runner에서는 금지하며 Self-hosted Runner에서만 실행 |
| 분석 | Pytest만 Local LLM 사용; Unittest는 사용하지 않음 |
| Issue 결과 | 새 요약을 만들지 않고 기존 canonical Test Report Markdown 전체를 그대로 게시 |
| Node.js | 프로젝트 설치 및 실행 없음; 공식 GitHub Action 내부 런타임은 GitHub가 관리 |

<br/>

## 단계별 연속 테스트 (Tiered Continuous Testing)

### 테스트 구성

| 단계 | 테스트 항목 | 검증 환경 |
|---|---|---|
| Tier 1 | Python unittest | Host |
| Tier 1 | Mock HAL 회귀 테스트 | Host |
| Tier 1 | Firmware Build/Copy 및 부팅 검증 | QEMU |
| Tier 2 | Firmware Flash | Target Board |
| Tier 2 | 계측 및 허용 범위 검증 | HIL / pytest |

* Tier 1 전체 통과 후 Tier 2 실행
* QEMU와 HIL에서 동일한 Firmware 이미지 사용
* SHA-256 기반 Firmware 무결성 검증

### 실행 방법

* 프로젝트의 `.venv` 활성화
* VS Code의 `CT: Run Tier 1 Host Tests` 실행 가능

#### Tier 1: Host Test

```powershell
python -m test_envs.test_pipeline.tiered
```

#### Tier 1: Host Test + QEMU

```powershell
Copy-Item test_envs/test_pipeline/ct.example.json `
          test_envs/test_pipeline/ct.local.json
```

* Firmware 및 Build 환경 설정
* QEMU Machine 설정
* Flash Tool 및 계측기 설정

```powershell
python -m test_envs.test_pipeline.tiered `
    --config test_envs/test_pipeline/ct.local.json
```

#### Tier 2: HIL Test

```powershell
$env:PYTEST_HIL_ALLOW = 'true'

python -m test_envs.test_pipeline.tiered `
    --config test_envs/test_pipeline/ct.local.json `
    --hil
```

### Firmware 관리

* 설정 파일: [ct.example.json](test_envs/test_pipeline/ct.example.json)
* 실행 명령과 인수는 JSON 배열로 구성
* `build` 설정
    * 설정 존재: `{firmware}` 경로에 이미지 생성
    * 설정 없음: 기존 `firmware` 이미지 복사
* Flash Tool: `{firmware}` 이미지 사용
* 실행별 Firmware SHA-256 기록
* QEMU 검증 후 및 Flash 전·후 무결성 확인

### QEMU 검증

* Firmware Serial Console을 표준 출력에 연결
* QEMU Monitor 출력 비활성화
* Firmware 부팅 및 가상 환경 Self-Test 수행
* `qemu.ready_line`과 일치하는 메시지 확인

| QEMU 검증 | HIL 검증 |
|---|---|
| Firmware 부팅 | 실제 Board 동작 |
| 가상 환경 Self-Test | 전기적 타이밍 |
| 가상 Peripheral 동작 | Board 전용 FPGA IP |

* [QEMU CLI Documentation](https://www.qemu.org/docs/master/system/invocation.html)

### HIL 벤치 환경

#### 라이브러리 설치

```powershell
python -m pip install -r requirements.txt
```

#### 계측기 구성

| 계측 환경 | 구성 요소 |
|---|---|
| VISA | PyVISA 및 VISA Backend |
| Saleae | Logic 2 Automation Server |
| Digilent | WaveForms SDK 및 Python ctypes |

* 실제 배선 및 Logic Level 확인
* Target 및 계측기별 설정 적용

#### 계측 및 판정 항목

| JSON 설정 | 검증 항목 |
|---|---|
| `visa` | SCPI Query 결과 (`visa.<이름>`) |
| `dwf` | Digital Input (`dwf.input_bits`) |
| `saleae` | Digital Edge Count, 평균 주기 |
| `saleae` | Analog Min/Max |
| `saleae` | SPI/I2C/UART 디코딩 행 수 |
| `limits` | 측정값 허용 범위 |

* `visa`
    * `setup`, `clear` 명령 설정
    * 종결 문자 및 Timeout 설정
* `dwf`
    * Digital Output Mask 및 정적 패턴 설정
    * 복구용 Pin 및 Polarity 설정
* `limits`
    * `[최솟값, 최댓값]` 범위 검사
    * 경계값 포함
    * 필수 계측값 누락 시 FAIL

#### 참고 문서

* [PyVISA Resource Configuration](https://pyvisa.readthedocs.io/en/stable/introduction/resources.html)
* [Saleae Automation Guide](https://docs.saleae.com/automation/guides/getting-started)
* [WaveForms SDK Manual](https://digilent.com/reference/_media/waveforms_sdk_reference_manual.pdf)

### 장비 동시 접근 제어 및 복구

#### Device Lock

* `hil.lock_path` 기반 장비 접근 제어
* 동일 Host 내 장비 동시 접근 방지
* Flash 및 계측 중 Lock 유지

#### Error Recovery

* 복구 조건
    * Firmware Flash 실패
    * Bench Process Timeout
    * 계측 Session 실패
* 복구 동작
    * Device Lock 유지
    * Power Cycle 또는 Reset Pulse 1회 수행
    * 복구 후 Power OFF

#### 종료 처리

* 계측 Session 정리
* 전원 프로필의 `off` 실행
* 허용 범위 초과 시 FAIL 기록
* 복구 동작에 의한 테스트 판정 변경 금지

### 테스트 산출물

* 저장 경로: `test_reports/tiered/ct-*/`

| 파일 | 내용 |
|---|---|
| `result.json` | 테스트 결과 |
| `report.md` | 테스트 보고서 |
| Log | 단계별 실행 로그 |
| JUnit XML | 테스트 판정 결과 |
| 계측 JSON | HIL 측정 결과 |
| Saleae CSV | 활성화된 계측 데이터 |
| `analysis.json` | 선택적 AI 분석 결과 |

* CLI Exit Code 기반 최종 PASS/FAIL 전달

### AI 기반 실패 분석 (Optional)

* `--analyze` 옵션으로 활성화
* 실패한 테스트만 분석
* Ollama 별도 프로세스 실행
* 분석 결과를 `analysis.json`에 저장

### Git 관리

* Git 추적 제외 항목
    * `test_envs/test_pipeline/ct.local.json`
    * `test_reports/tiered/` 실행 산출물

## License

**Copyright © 2026 Jeonghun Lee.** 이 프로젝트는 **[GNU General Public License v3.0](LICENSE)** (`GPL-3.0-only`)을 따르는 자유 소프트웨어입니다. 테스트 프레임워크, 도구, 스크립트, 문서가 모두 포함됩니다.

| 할 수 있는 일 | 조건 |
| :--- | :--- |
| **사용**: 회사와 상용 제품 개발에서도 가능 | 없음 |
| **수정**: 개인 또는 회사 내부 사용 | 없음. 수정한 내용을 공개할 의무도 없음 |
| **배포**: 원본 또는 수정본, 유료 배포도 가능 | **전체 소스**를 **같은 라이선스**로 제공하고, 저작권 표시와 라이선스 본문을 유지하며, 수정한 내용을 표시 |
| 이 프로젝트의 코드를 자신의 프로그램에 넣어 배포 | 그 프로그램도 GPL-3.0을 따라야 함 |

| 이 라이선스가 적용되지 않는 것 | 라이선스 |
| :--- | :--- |
| 이 프로젝트로 **테스트하는 펌웨어와 프로그램** | **사용자의 것.** 별개의 프로그램이므로 GPL-3.0이 적용되지 않음 |
| 직접 작성한 테스트 | 배포하지 않으면 조건 없음. 이 프로젝트와 함께 배포하면 GPL-3.0과 호환되는 라이선스가 필요 |
| Python 패키지와 외부 도구 | 각각의 라이선스 |

**보증 없음:** 프로그램은 있는 그대로 제공됩니다(라이선스 15조, 16조). 실제 하드웨어를 제어하므로 보드와 장비에 대한 책임은 사용자에게 있습니다.
