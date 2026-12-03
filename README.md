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
| Design | [DESIGN.md](DESIGN.md) |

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
│       └── github_pages.yaml
├── docs/
│   ├── index.md
│   ├── python_environment.md
│   ├── local_llm_environment.md
│   ├── mcp_environment.md
│   ├── vscode_environment.md
│   ├── pytest_operation.md
│   ├── unittest_operation.md
│   ├── pytest_framework.md
│   ├── unittest_framework.md
│   └── tests/{pytest,unittest}/
├── test_envs/
│   ├── configs/
│   │   ├── config_env.json
│   │   ├── config_ollama.json
│   │   ├── check_envs.json
│   │   └── check_ollama.json
│   ├── tests/
│   ├── mcp_server/{runner.py,server.py}
│   ├── tool_github/{github_reporter,issue_parser.py}
│   ├── test_pipeline/{environment_setup.py,pipeline.py}
│   └── tools/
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
├── config_ollama.json
├── check_envs.json
└── check_ollama.json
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
    "max_timeout_s": 20,
    "max_retry": 3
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

### `test_envs/configs/check_envs.json` and `check_ollama.json`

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
| `fixture_004_jtag_fpga.py` | JTAG mock + FPGA mock |
| `fixture_005_full_hil.py` | Full HIL gate |

| Mode source | Priority |
|---|---:|
| CLI `--fixture-mode=mock|hil` | 1 |
| Marker `fixture_mode` | 2 |

| TEST Program | Interface Tool | Equipment Tool |
|---|---|---|
| `CT-UART-001` | `uart` | `saleae` |
| `CT-USB-001` | `usb` | `digilent` |
| `CT-NETWORK-001` | `network` | None |

## GitHub 자동화

| 항목 | 구성 |
|---|---|
| Pytest 요청 | `pytest_request.yml`: TEST ID, `marker`/`mock`/`hil`, Test Environment, OS, Revision, Coverage, Pandoc |
| Unittest 요청 | `unittest_request.yml`: All 또는 CT Framework, Test Environment, OS, Revision, Coverage, Pandoc |
| Unittest 제외 항목 | TEST ID, Fixture Mode, Target, Additional Evidence, Expected Result, MkDocs 선택 |
| 환경 확인 | `test_check.yml`: Test Environment와 OS를 선택하고 Host, OS, Python, Ollama 결과를 Issue에 자동 기록 |
| 통합 Workflow | `.github/workflows/continuous-test.yml` (`Test Request`) |
| Issue Trigger | `opened`, `edited`, `reopened`; `labeled` 이벤트는 중복 실행 방지를 위해 제외 |
| GitHub-hosted Runner + Ubuntu | `ubuntu-latest`: Mock CT, Unittest, TEST-CHECK |
| GitHub-hosted Runner + Windows | `windows-latest`: Mock CT, Unittest, TEST-CHECK |
| Self-hosted Runner + Ubuntu | `[self-hosted, linux, hw-test]` |
| Self-hosted Runner + Windows | `[self-hosted, windows, hw-test]` |
| Pytest HIL | GitHub-hosted Runner에서는 금지하며 Self-hosted Runner에서만 실행 |
| 분석 | Pytest만 Local LLM 사용; Unittest는 사용하지 않음 |
| Issue 결과 | 새 요약을 만들지 않고 기존 canonical Test Report Markdown 전체를 그대로 게시 |
| Node.js | 프로젝트 설치 및 실행 없음; 공식 GitHub Action 내부 런타임은 GitHub가 관리 |

<br/>

## 추가할 사항정리 

아직 미구현  

### 시스템 개요 및 핵심 철학
본 프레임워크는 **Python (`pytest`) 기반의 결정론적 테스트 자동화 파이프라인**에 **다중 계측기 제어(HIL)**, **가상 타겟 검증(QEMU)**, 그리고 **선택적 로컬 AI 분석(Ollama)**을 결합한 임베디드·하드웨어 연속 테스트(CT) 솔루션이다.

* **결정론적 실행 보장:** 빌드, 하드웨어 제어, 신호 계측, Pass/Fail 판정, 리포트 생성은 100% 결정론적 코드로 수행한다.
* **AI 역할 격리 (옵션화):** 로컬 LLM(Ollama)은 실패 로그 요약, 원인 후보 분류, 테스트 케이스 확장을 돕는 **선택적 보조 모듈**로 분리하여, AI 장애가 파이프라인 전체의 단일 장애점(SPOF)이 되지 않도록 설계한다.
* **하드웨어 추상화 계층 (HAL):** 상위 테스트 시나리오가 개별 장비 SDK나 통신 규약에 종속되지 않도록 공통 인터페이스를 제공한다.


###  계층별 기술 스택 및 통합 구조

*  계측기 및 타겟 제어 계층 (Python 통합)  
모든 제어 계층은 Python 환경 아래 공통 인터페이스(Protocol / ABC)로 캡슐화하여 실장비와 Mock/시뮬레이션 환경 간 전환을 지원한다.

| 계층 / 도구 | 제어 방식 / 패키지 | 주요 역할 | 설계 시 핵심 통제 항목 |
| :--- | :--- | :--- | :--- |
| **PyVISA** | `pyvisa` (USB-TMC, LAN, Serial, GPIB) | 오실로스코프, 파워서플라이, 신호발생기 등 SCPI 계측기 제어 | 제조사별 SCPI 방언 추상화, `*OPC?` 동기화, 버퍼 초기화 |
| **Digilent (`dwf`)** | `ctypes` + WaveForms SDK (`dwf.dll`/`libdwf.so`) | FPGA/타겟 보드 연동, 디지털 패턴 인가, 아날로그/로직 계측 | 로직 전압 레벨(1.8V/3.3V) 일치, 공통 GND 확보, 장비 점유 직렬화 |
| **Saleae** | `logic2-automation` (`saleae.automation`, gRPC) | 고속 디지털/아날로그 캡처, SPI/I2C/UART 프로토콜 디코딩 | Logic 2 프로세스·gRPC 세션 수명 관리, 캡처 후 Python 측 정밀 판정 |
| **QEMU** | CLI / QMP (QEMU Machine Protocol) | 실물 장비 점유 전 펌웨어 부팅, 커널/드라이버 로직 1차 필터링 | 실물 타이밍·FPGA 커스텀 IP와의 괴리(Fidelity Gap) 인지 및 범위 제한 |

* 다계층 검증 파이프라인 (Tiered Verification)  
물리 계측 장비의 병목과 점유 충돌을 최소화하기 위해 검증 단계를 계층화한다.

1. **Tier 1 — 가상 및 단위 검증 (QEMU + Mock HAL)**
   * 실물 보드·계측기 없이 호스트 자원으로 병렬/고속 실행.
   * 부팅 시퀀스, 상태 머신, 네트워크·프로토콜 스택 등 전기적 계측이 불필요한 로직 회귀 검증.
2. **Tier 2 — 실물 HIL 검증 (PyVISA + `dwf` + Saleae + FPGA/Target)**
   * Tier 1을 통과한 빌드에 한해 물리 장비 세션을 할당(직렬화 큐).
   * 실제 전원 인가, 파형/타이밍 측정, 프로토콜 디코딩 및 스펙 임계값 자동 판정.

### 운영 환경 및 안정성 설계

* **리소스 수명 관리:** 모든 계측기 핸들, gRPC 세션, QEMU 인스턴스는 컨텍스트 매니저(`with`)와 `try...finally` 블록으로 강제 해제하여 테스트 중단 시 포트/장비 잠김을 방지한다.
* **하드 타임아웃 및 타겟 복구:** 타겟 행(Hang)이나 통신 두절에 대비해 전원 사이클링(PyVISA 파워서플라이 제어) 또는 리셋 핀 제어(`dwf`) 기반 자동 복구 루틴을 포함한다.
* **환경 격리 및 설정 일관성:** VS Code 프로필 및 프로젝트 단위 인터프리터 경로를 고정하고, 산출물 로그와 로컬 설정 파일의 Git 추적 범위를 `.gitignore`로 명확히 통제한다.

