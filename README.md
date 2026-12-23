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

## 단계별 연속 테스트

Tier 1에서 `unittest`와 기존 Mock HAL 회귀 테스트를 실행합니다. 펌웨어 설정이 있으면 빌드하거나 기존 이미지를 복사한 뒤 QEMU 시리얼 콘솔에서 준비 메시지를 확인합니다. Tier 2는 Tier 1 전체가 통과한 실행에서만 장비를 잠그고, 동일한 펌웨어 파일을 플래시한 뒤 pytest로 계측값의 허용 범위를 검사합니다.

### 실행

프로젝트의 `.venv`를 활성화하거나 VS Code의 `CT: Run Tier 1 Host Tests` 작업을 사용합니다.

```powershell
# 호스트 단위 테스트와 Mock HAL
python -m test_envs.test_pipeline.tiered

# 펌웨어 빌드 또는 준비, 호스트 테스트, QEMU 부팅 확인
Copy-Item test_envs/configs/ct.example.json test_envs/configs/ct.local.json
# 타겟의 펌웨어, QEMU 머신, 플래시 도구와 계측기 설정으로 예시를 수정합니다.
python -m test_envs.test_pipeline.tiered --config test_envs/configs/ct.local.json

# 검증된 펌웨어로 실물 벤치까지 실행
$env:PYTEST_HIL_ALLOW = 'true'
python -m test_envs.test_pipeline.tiered --config test_envs/configs/ct.local.json --hil
```

벤치 설정은 [JSON 예시](test_envs/configs/ct.example.json)를 사용합니다. 실행 파일과 인수는 배열로 지정하고, 플래시 도구는 `{firmware}` 인수로 받은 이미지를 실제 타겟에 써야 합니다. 최상위 `build` 배열을 추가하면 빌드 도구가 `{firmware}` 위치에 이미지를 직접 생성합니다. `build`가 없으면 `firmware` 위치의 기존 이미지를 복사합니다. 각 실행에서 사본의 SHA-256을 기록하고 QEMU 검증 후와 플래시 전후에 확인합니다.

QEMU 명령의 표준 출력에 펌웨어의 시리얼 콘솔을 연결하고 모니터 출력을 끕니다. 부팅 및 가상 환경 자체 점검이 끝난 펌웨어가 `qemu.ready_line`과 동일한 한 줄을 출력해야 통과합니다. QEMU 단계의 범위는 펌웨어와 가상 머신이 제공하는 동작이며, 전기적 타이밍이나 보드 전용 FPGA IP는 실물에서 검증합니다. [QEMU CLI 문서](https://www.qemu.org/docs/master/system/invocation.html)

### 벤치 및 복구

장비를 사용하는 러너에만 해당 SDK와 Python 패키지를 설치합니다. PyVISA는 장비에 맞는 VISA 백엔드가 필요하며, Saleae는 실행 중인 Logic 2 자동화 서버와 실제 장비의 시리얼을 사용합니다. Digilent는 WaveForms SDK를 설치하고 라이브러리 경로와 장비 인덱스를 설정합니다. 실제 배선과 로직 레벨은 장비 및 타겟 사양에 맞게 확인합니다. [PyVISA 리소스 설정](https://pyvisa.readthedocs.io/en/stable/introduction/resources.html) · [Saleae 자동화 가이드](https://docs.saleae.com/automation/guides/getting-started) · [WaveForms SDK 매뉴얼](https://digilent.com/reference/_media/waveforms_sdk_reference_manual.pdf)

```powershell
python -m pip install pyvisa "logic2-automation>=2.4.51,<3"
```

| 벤치 설정 | pytest 판정에 사용할 수 있는 값 |
|---|---|
| `visa` | 모델별 SCPI 쿼리의 수치 결과 `visa.<이름>`. `setup`, `clear`, 종결 문자 및 타임아웃을 계측기별로 설정 |
| `dwf` | 디지털 출력 마스크와 정적 패턴 인가 후 읽은 `dwf.input_bits`. 복구용 핀과 극성은 별도로 설정 |
| `saleae` | 디지털 에지 수, 평균 주기, 선택적 아날로그 최솟값·최댓값, SPI/I2C/UART 등 설정한 분석기의 디코딩 행 수 |
| `limits` | 측정 항목별 `[최솟값, 최댓값]`. 경계를 포함하며 필수 측정값이 누락되면 실패 |

`hil.lock_path`가 같으면 같은 호스트의 모든 실행이 장비를 한 번에 하나씩 사용합니다. 플래시 실패, 벤치 프로세스 타임아웃 또는 계측 세션 실패 시 잠금을 유지한 채 전원 사이클 또는 리셋 펄스를 한 번 시도합니다. 정상 종료 시 전원 프로필의 `off`를 실행하고, 복구 후에도 전원을 끈 상태로 반환합니다. 임계값 실패는 계측 세션을 정상 정리한 뒤 기록하며 복구로 판정을 바꾸지 않습니다.

### 산출물과 선택적 AI 분석

각 실행의 `test_reports/tiered/ct-*/`에 `result.json`, `report.md`, 단계별 로그와 JUnit XML이 생성됩니다. HIL 실행은 계측 JSON과 활성화한 Saleae CSV도 저장합니다. CLI 종료 코드가 최종 판정을 전달합니다. `--analyze`를 지정한 실패 실행만 Ollama를 별도 프로세스로 호출하며, 분석 결과는 `analysis.json`에 저장합니다. 로컬 프로필인 `test_envs/configs/ct.local.json`과 실행 산출물은 Git에서 제외됩니다.

