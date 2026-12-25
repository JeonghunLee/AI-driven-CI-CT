# GitHub Environment

<br/>

!!! abstract "GitHub in this project"
    Set up the repository once so that **GitHub Issues** and **GitHub Actions** can run tests and publish the documentation.
    To request and review tests, see [Test Operation: GitHub](test-operation/github-actions.md).

```mermaid
flowchart LR
    ISSUE["**GitHub Issue** <br/> or manual run"] --> ACTIONS["GitHub Actions <br/> Test Request"]
    ACTIONS --> HOSTED["GitHub-hosted <br/> Runner"]
    ACTIONS --> SELF["**Self-hosted Runner** <br/> Remote Test"]
    HOSTED --> COMMENT["**Issue comment** <br/> and artifact"]
    SELF --> COMMENT
    HOSTED --> DB[("DB Branch <br/> ct-result_NNNN")]
    SELF --> DB
    DB --> PAGES
    TAG["v* tag <br/> or manual run"] --> PAGES["**GitHub Pages** <br/> MkDocs site"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class ISSUE,TAG entry
    class HOSTED,SELF,DB result
    class COMMENT,PAGES focus
```

<br/>

## GitHub Files

<br/>

```text
.github/
├── ISSUE_TEMPLATE/
│   ├── pytest_request.yml      # Pytest Request form
│   ├── unittest_request.yml    # Unittest Request form
│   └── test_check.yml          # Test Environment Check form
└── workflows/
    ├── continuous-test.yml     # Test Request workflow
    ├── github_pages.yaml       # Deploy (mkdocs) to GitHub Pages
    └── result_branch.yml       # Add a DB Branch
```

<br/>

| File | Responsibility | How to use |
|---|---|---|
| `ISSUE_TEMPLATE/pytest_request.yml` | Issue form for one Pytest CT case, or a group such as `CT-FTDI-*`, by Test ID and Fixture Mode. Title prefix `[PYTEST-REQUEST]` | [GitHub Issues](test-operation/github-actions.md#github-issues) |
| `ISSUE_TEMPLATE/unittest_request.yml` | Issue form for a Unittest scope. Title prefix `[UNITTEST-REQUEST]` | [GitHub Issues](test-operation/github-actions.md#github-issues) |
| `ISSUE_TEMPLATE/test_check.yml` | Issue form for a runner environment check. Title prefix `[TEST-ENV-CHECK]` | [Check the remote environment](test-operation/github-actions.md#check-the-remote-environment) |
| `workflows/continuous-test.yml` | Parses the issue or manual input, runs the test on the selected runner, saves the result in the DB Branch, deploys the site, comments the result, and uploads artifacts | [GitHub Actions](test-operation/github-actions.md#github-actions) |
| `workflows/github_pages.yaml` | Builds MkDocs with `--strict`, deploys to GitHub Pages, and attaches the site ZIP to a tag release | [Deploy the documentation](test-operation/github-actions.md#deploy-the-documentation) |
| `workflows/result_branch.yml` | Creates the next DB Branch (`ct-result_NNNN`) for the Test Results. Started by hand | [Test Results Overview](test-results/overview.md#add-a-db-branch) |

<br/>

## Repository Settings

<br/>

| Setting | Location | Value |
|---|---|---|
| Actions | **Settings → Actions → General** | Allow GitHub Actions to run in this repository |
| Issues | **Settings → General → Features** | Enable Issues so the issue forms appear |
| Pages source | **Settings → Pages** | Deploy from a branch: `gh-pages`, `/ (root)` |
| `PYTEST_HIL_ALLOW` | **Settings → Secrets and variables → Actions → Variables** | `true` only when a self-hosted runner may run HIL. Unset means `false` |
| `EQUIPMENT_OUTPUT_ALLOW` | **Settings → Secrets and variables → Actions → Variables** | `true` only when an equipment check may drive pins or a supply. Unset means `false` |

!!! warning "Pages source"
    The deploy workflow runs `mkdocs gh-deploy`, which pushes the site to the `gh-pages` branch.
    Pages must serve that branch.

<br/>

!!! info "No secret required"
    The workflows request their own `GITHUB_TOKEN` permissions.

| Workflow | `GITHUB_TOKEN` permissions | Used for |
|---|---|---|
| Test Request | `contents: read`, `issues: write` | Creating labels, labeling issues, and running the test |
| Test Request, `publish` job only | `contents: write`, `issues: write`, `actions: read` | Saving the result in the DB Branch, deploying the site, and writing the result comment |
| Deploy (mkdocs) to GitHub Pages | `contents: write` | Pushing the `gh-pages` branch and creating the release |
| Add a DB Branch | `contents: write` | Creating the next `ct-result_NNNN` branch |

<br/>

### Issue labels

<br/>

!!! tip "Labels are created automatically"
    The Test Request workflow creates both labels when a change to the issue forms or the workflow is pushed to `main`.
    It also creates and adds the label when an issue title starts with a request prefix, so no manual setup is needed.

| Label | Issue forms |
|---|---|
| `test-request-runner` | Pytest Request, Unittest Request |
| `test-check-runner` | Test Environment Check |

<br/>

## Runners

<br/>

GitHub-hosted runners need no setup.

!!! success "Self-hosted Runner = Remote Test"
    A GitHub Issue or a manual workflow run sends the test to a registered machine,
    such as a lab PC with attached test equipment, and the result returns to the issue.
    The requester does not need access to that machine.

| Test environment | Purpose | Ubuntu labels | Windows labels |
|---|---|---|---|
| GitHub-hosted Runner | Mock CT, Unittest, and environment checks on a fresh GitHub virtual machine | `ubuntu-latest` | `windows-latest` |
| Self-hosted Runner | Remote testing on a registered machine with its drivers, devices, and test equipment, including HIL | `self-hosted`, `linux`, `hw-test` | `self-hosted`, `windows`, `hw-test` |

<br/>

### Register a self-hosted runner

<br/>

Register each machine that should accept remote tests.

1. Open **Settings → Actions → Runners → New self-hosted runner** and follow the steps for the machine's OS.
2. Add the custom label `hw-test`. The `self-hosted` and OS labels are added automatically.
3. Install PowerShell 7 (`pwsh`). Windows includes only Windows PowerShell 5.1.
4. Keep the runner application online. A job stays queued until a runner with all the labels is available.
5. Open a **Test Environment Check** issue to confirm the runner's OS, Python, and Ollama status.

!!! tip "Where to install the runner"
    Install it outside any Git repository, for example `D:\actions-runner\AI-driven-CI-CT`, and run it as a service.
    A runner inside a repository folder is lost when the repository is cloned again, and GitHub removes a runner that stays offline for more than 14 days.

!!! warning "Windows service: administrator rights"
    Windows shows a UAC prompt for the steps marked **Yes**. Tests never ask for administrator rights.

    | Step | UAC prompt | Reason |
    | --- | --- | --- |
    | Install the runner as a service | **Yes** | Registers a Windows service |
    | Restart the service after a change to `.env` | **Yes** | The runner reads `.env` only at startup |
    | Add Python to the runner tool cache | No | Copies files into `_work\_tool` |
    | Run a test on the runner | No | Runs as `NETWORK SERVICE` |

!!! tip "Windows service: PowerShell and Python"
    The service account does not see programs installed for one user, such as PowerShell 7 from the Microsoft Store.
    Set these lines in `.env` in the runner folder, then restart the service:

    ```text
    PSExecutionPolicyPreference=RemoteSigned
    PATH=<PowerShell 7 folder>;<machine PATH>
    ```

    `actions/setup-python` cannot run the Python installer under this account.
    Copy the `tools` folder of the official [NuGet `python` package](https://www.nuget.org/packages/python)
    to `_work\_tool\Python\<version>\x64`, and create an empty file `x64.complete` next to that folder.

!!! warning "Linux runner in WSL: not recommended"
    On Windows, use the Windows runner. For real equipment on Linux, register a separate Linux PC.
    A Windows PC can also host a Linux runner in WSL 2, with limits. Give it the `wsl` label, **not** `hw-test`: it does not test real equipment.

    | Part | Setup |
    | --- | --- |
    | Runner | A separate Linux account in the `plugdev` and `dialout` groups, started with `svc.sh` |
    | Ollama | Its own service. Set `OLLAMA_URL` and `OLLAMA_MODEL` in the runner `.env`. Without a GPU, use a small model such as `qwen2.5:3b` |
    | USB equipment | [usbipd-win](https://learn.microsoft.com/windows/wsl/connect-usb): `usbipd bind` once as administrator, then `usbipd attach --wsl` |
    | Analog Discovery 2 | Install the Linux packages of Adept Runtime and WaveForms |

    **Do not use `usbipd` on a PC with USBPcap** (installed with Wireshark). `usbipd` reports the two as incompatible,
    and the bench PC stopped with a blue screen (`0x139`) around a `usbipd detach`.
    An attached device is not available in Windows until `usbipd detach`. WSL must be running for the runner to be online.

!!! warning "PowerShell on Ubuntu"
    Every test step uses `shell: pwsh`, so an Ubuntu self-hosted runner also needs PowerShell.

[Self-hosted runners](https://docs.github.com/en/actions/reference/runners/self-hosted-runners) · [Assigning runner labels](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/apply-labels)

<br/>

## Local Git

<br/>

The VS Code tasks `Git: Show Local Config` and `Git: Show Remotes` show the local Git settings.
[Blog: VSCode Github 의 계정 2개 설정 (Window)](https://ahyuo79.blogspot.com/2025/09/vscode-github-2-window.html)
[VS Code Tasks](test-operation/vscode.md#tasks)

<br/>

## Next Steps

<br/>

| Goal | Page |
|---|---|
| Request a test from an issue or a manual run | [Test Operation: GitHub](test-operation/github-actions.md) |
| Choose between Mock, QEMU, and HIL | [Mock / QEMU / HIL](architecture/mock-qemu-hil.md) |
| Understand the generated reports and artifacts | [Report Pipeline](architecture/report-pipeline.md) |

!!! info "Blog: GitHub, Actions, and Pages"
    | Post | Topic |
    | --- | --- |
    | [Github Action 기본사용법](https://ahyuo79.blogspot.com/2023/11/github-action.html) | GitHub Actions basics |
    | [Github Action 확장사용](https://ahyuo79.blogspot.com/2023/11/github-action_22.html) | GitHub Actions advanced use |
    | [Mkdoc 와 Github 문서정리](https://ahyuo79.blogspot.com/2023/08/mkdoc-github.html) | MkDocs with GitHub |
    | [Github Pages/Mkdocs/ReadMe 정리2](https://ahyuo79.blogspot.com/2026/01/github-pagesmkdocsreadme-2.html) | GitHub Pages and MkDocs |
    | [VSCode Github 의 계정 2개 설정 (Window)](https://ahyuo79.blogspot.com/2025/09/vscode-github-2-window.html) | Two GitHub accounts in VS Code |
