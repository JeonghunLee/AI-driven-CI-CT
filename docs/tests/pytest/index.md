# Pytest Results Index

<br/>

!!! warning "This page mixes the results of several DB Branches"
    The tables show the results of `main` (Local) and of `ct-result_NNNN` (Remote) together, the newest first.
    The **DB Branch** column shows where each result is stored. It is not the source branch of the test.
    To see the results of one DB Branch, select it in the
    [Test Results Overview](../../test-results/overview.md#results-by-db-branch).

## Remote Test

<br/>

!!! info "Remote Test based on GitHub"
    A **Pytest Request** issue runs this test on the selected GitHub-hosted or self-hosted runner.
    The workflow posts the result as a comment on the same issue and uploads the `test-request-<run-id>` artifact.
    This page lists the published Markdown results; open each issue for its GitHub result.

    | Link | Purpose |
    |---|---|
    | [All Pytest Request issues](https://github.com/JeonghunLee/AI-driven-CI-CT/issues?q=is%3Aissue+in%3Atitle+%22%5BPYTEST-REQUEST%5D%22) | Each request and its result comment |
    | [Example #52](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/52) | **Digilent ALL** (`CT-DIGILENT-*`): 15 of 15 passed |
    | [Example #54](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/54) | **FTDI ALL** (`CT-FTDI-*`): 15 of 15 passed |
    | [New request](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/new/choose) | Open a new Pytest Request |


## Local Test

<br/>

* **VSCode-Task**
     * REPORT-Mkdocs: Generate Markdown to Pytest/Unittest 

<br/>

### Continuous Tests

<br/>

Find **Test ID** History for the test results below .

<br/>

| Category | Test ID | Mode | Latest | Execution Count |
|---|---|---|---|---:|
| communication | [`CT-NETWORK-001`](CT-NETWORK-001.md) | mock | 2026-10-25 | 105 |
| timing | [`CT-UART-001`](CT-UART-001.md) | mock | 2026-10-25 | 118 |
| communication | [`CT-USB-001`](CT-USB-001.md) | mock | 2026-10-25 | 102 |

### Recent Executions

!!! note "Why show only 20 executions?"
    This page lists the latest 20 executions of all DB Branches together.
    The site keeps the latest 20 executions of `main` and all results of GitHub requests.
    The full Markdown archive of `main` is in `docs/tests/` in the repository.


| Execution ID | Category | Test ID |
|---|---|---|
| [`20261025_010029_430349`](CT-NETWORK-001__20261025_010029_430349.md) | communication | `CT-NETWORK-001` |
| [`20261025_010029_323019`](CT-USB-001__20261025_010029_323019.md) | communication | `CT-USB-001` |
| [`20261025_010029_209658`](CT-UART-001__20261025_010029_209658.md) | timing | `CT-UART-001` |
| [`20261025_010014_870452`](CT-NETWORK-001__20261025_010014_870452.md) | communication | `CT-NETWORK-001` |
| [`20261025_010014_764765`](CT-USB-001__20261025_010014_764765.md) | communication | `CT-USB-001` |
| [`20261025_010014_651893`](CT-UART-001__20261025_010014_651893.md) | timing | `CT-UART-001` |
| [`20261025_005546_555188`](CT-NETWORK-001__20261025_005546_555188.md) | communication | `CT-NETWORK-001` |
| [`20261025_005424_766618`](CT-USB-001__20261025_005424_766618.md) | communication | `CT-USB-001` |
| [`20261025_005302_885490`](CT-UART-001__20261025_005302_885490.md) | timing | `CT-UART-001` |
| [`20261025_005035_778552`](CT-NETWORK-001__20261025_005035_778552.md) | communication | `CT-NETWORK-001` |
| [`20261025_004913_844235`](CT-USB-001__20261025_004913_844235.md) | communication | `CT-USB-001` |
| [`20261025_004833_793812`](CT-NETWORK-001__20261025_004833_793812.md) | communication | `CT-NETWORK-001` |
| [`20261025_004833_615965`](CT-USB-001__20261025_004833_615965.md) | communication | `CT-USB-001` |
| [`20261025_004833_436612`](CT-UART-001__20261025_004833_436612.md) | timing | `CT-UART-001` |
| [`20261025_004751_835587`](CT-UART-001__20261025_004751_835587.md) | timing | `CT-UART-001` |
| [`20261025_004028_507196`](CT-UART-001__20261025_004028_507196.md) | timing | `CT-UART-001` |
| [`20261025_004016_465123`](CT-NETWORK-001__20261025_004016_465123.md) | communication | `CT-NETWORK-001` |
| [`20261025_004016_376705`](CT-USB-001__20261025_004016_376705.md) | communication | `CT-USB-001` |
| [`20261025_004016_280252`](CT-UART-001__20261025_004016_280252.md) | timing | `CT-UART-001` |
| [`20261024_202320_099505`](CT-NETWORK-001__20261024_202320_099505.md) | communication | `CT-NETWORK-001` |
