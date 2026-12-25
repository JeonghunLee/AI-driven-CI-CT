# GitHub

<br/>

!!! abstract "GitHub"
    Use **GitHub Issues** to request a test or check a runner.
    **GitHub Actions** executes the request and provides job logs and artifacts.
    [GitHub setup](../github_environment.md)

!!! success "GitHub = Remote Test through a self-hosted runner"
    Open a GitHub Issue from anywhere; GitHub sends the test to a **registered self-hosted runner**, such as a lab PC with test equipment,
    and the result comes back as an **Issue comment**. The requester does not need access to that machine.
    GitHub-hosted runners also run remotely, but only on a fresh virtual machine without your equipment.
    [Self-hosted runners](#self-hosted-runners) · [Register a runner](../github_environment.md#register-a-self-hosted-runner)

!!! info "One pipeline for every entry point"
    VS Code, AI Agent, and GitHub run the same allowlisted Pytest CT or Unittest pipeline.
    Each run creates **result JSON and log** files, canonical Markdown, published test history, and optional **Pandoc HTML/DOCX**.
    Tests come from the catalog or a scope; a run creates results and reports, not new test code.

    | Entry point | Test type | How the test reaches the test machine |
    | --- | --- | --- |
    | VS Code | Local | The person runs it in the workspace |
    | AI Agent | **Remote** | Through **MCP** over SSH (or HTTP, planned): the agent requests and runs the test |
    | GitHub | **Remote** | Through a **self-hosted runner**: an Issue or manual run sends the test |

    Other entry points: [VS Code](vscode.md) · [AI Agent](ai-agent.md)

## Flow

```mermaid
flowchart TD
    ISSUE["**Issue form** <br/> Pytest, Unittest, <br/> or Environment Check"] --> REQUEST["request job <br/> on ubuntu-latest"]
    MANUAL["**Manual** <br/> Test Request workflow"] --> REQUEST
    REQUEST --> ROUTE{"Match <br/> runner labels"}
    ROUTE --> HOSTED["GitHub-hosted <br/> Ubuntu or Windows"]
    ROUTE --> SELF["**Self-hosted** <br/> Ubuntu or Windows <br/> Remote Test"]
    HOSTED --> SETUP["Checkout requested revision <br/> Set up Python 3.12"]
    SELF --> SETUP
    SETUP --> KIND{"Request kind"}
    KIND -->|Environment check| CHECK["Inspect runner, <br/> Python, and Ollama"]
    KIND -->|Test| RUN["Run Pytest CT or Unittest <br/> in the project environment"]
    CHECK --> COMMENT["**Issue comment**"]
    RUN --> RESULT["Result JSON, log, <br/> and optional coverage"]
    RESULT -->|Result available| REPORT["Generate Markdown <br/> and requested Pandoc reports"]
    REPORT -->|Issue linked| COMMENT
    REPORT -->|MkDocs output <br/> selected| MKDOCS["**Copy reports** <br/> to docs/tests"]
    RESULT --> ARTIFACT["**test-request** <br/> artifact"]
    REPORT --> ARTIFACT
    MKDOCS --> ARTIFACT

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class ISSUE,MANUAL entry
    class RESULT,REPORT result
    class COMMENT,MKDOCS,ARTIFACT focus
```

| Stage | GitHub operation |
| --- | --- |
| **Submit a request** | Open a Pytest Request, Unittest Request, or Test Environment Check Issue. Use `workflow_dispatch` to start a test manually. |
| **Route to a runner** | The `request` job reads the inputs and selects hosted or self-hosted Ubuntu or Windows runner labels. |
| **Review the run** | Open Actions for step logs and the `test-request-<run-id>` artifact. Read the result in the Issue comments when an Issue is linked. |
| **Publish docs** | Select MkDocs output to copy reports into the run’s `docs/tests/` and include them in the artifact. The separate GitHub Pages workflow deploys the site. |

## GitHub Issues

Track requests and read their result comments in the live issue list. [Open issues](https://github.com/JeonghunLee/AI-driven-CI-CT/issues?q=is%3Aissue+is%3Aopen)

| Issue form | Use it to | Existing request |
| --- | --- | --- |
| Pytest Request | Run a CT case by **Test ID** and **Fixture Mode**. | [Digilent ALL #52](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/52), [FTDI ALL #54](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/54) |
| Unittest Request | Run **All Unittest** or **CT Framework Python**. | [Unittest #53](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/53) |
| Test Environment Check | Inspect a runner’s OS, Python, and Ollama status. | [Environment check #17](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/17) |

### Request a test

1. Open the issue form chooser and select the form for your request. [New issue](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/new/choose)
2. Choose the runner, the host operating system, and the self-hosted runner OS. For a test run, also specify **Branch / Tag / Commit**, coverage, and report formats.
3. Submit the issue and check its comments for the outcome.

## GitHub Actions

The workflow starts when a matching issue is opened, edited, or reopened.
It routes the request to the selected runner and executes the test or environment check. [Test Request workflow](https://github.com/JeonghunLee/AI-driven-CI-CT/actions/workflows/continuous-test.yml)

### Run a test manually

To start a manual run, use **Actions → Test Request → Run workflow**.
For an individual Unittest file or function, select **One test file or function** and specify a pytest path or node ID under `test_programs/unittest`.
To leave results on an existing issue, enter `issue_number`.

### Select a runner

The Issue Form and the manual workflow run use the same three fields.

| Field | Meaning | Options |
| --- | --- | --- |
| Test Environment | Who provides the machine | GitHub-hosted Runner, Self-hosted Runner |
| **Host Operating System** | OS of the machine itself | Ubuntu, Windows |
| **Self-hosted Runner OS** | OS in which the runner works on that machine. Keep **Same as Host** for GitHub-hosted Runner | Same as Host, Ubuntu (WSL, not recommended) |

GitHub sends the test job to the selected runner, where the workflow checks out the requested revision and runs the tests.

| Test environment | Host | Runner OS | Runner labels | Mock, Unittest | Analysis | Real equipment (HIL) |
| --- | --- | --- | --- | --- | --- | --- |
| GitHub-hosted Runner | Ubuntu | Same as Host | `ubuntu-latest` | Yes | Rule-based | No |
| GitHub-hosted Runner | Windows | Same as Host | `windows-latest` | Yes | Rule-based | No |
| Self-hosted Runner | Windows | Same as Host | `self-hosted`, `windows`, `hw-test` | Yes | Ollama | **Yes** |
| Self-hosted Runner | Windows | Ubuntu (WSL, not recommended) | `self-hosted`, `linux`, `wsl` | Yes | Ollama, small model | **No**, rejected |
| Self-hosted Runner | Ubuntu | Same as Host | `self-hosted`, `linux`, `hw-test` | Not registered | Not registered | Not registered |

#### GitHub-hosted runners

GitHub starts a fresh Ubuntu or Windows virtual machine for the job.
Either OS supports Mock CT, Unittest, and the **Test Environment Check** issue.
[Using GitHub-hosted runners](https://docs.github.com/en/actions/how-tos/manage-runners/github-hosted-runners/use-github-hosted-runners)

#### Self-hosted runners

!!! warning "WSL is not recommended on Windows"
    On a Windows host, select **Same as Host**. The WSL runner is limited, and the workflow rejects a HIL request for it.
    For Mock CT and Unittest on Linux, the GitHub-hosted Ubuntu runner is enough.

    | Limit in WSL | Effect |
    | --- | --- |
    | No direct USB access | A device needs `usbipd`, which is not safe on this PC because USBPcap is installed |
    | Analog Discovery 2 | Not set up on Linux |
    | No GPU on this PC | Ollama uses the small `qwen2.5:3b` model |
    | WSL must be running | The runner is offline after a restart until WSL starts |

!!! tip "Real equipment on Linux"
    Register a separate Linux PC with the `hw-test` label, then select the **Ubuntu** host with **Same as Host**.
    The Issue Form needs no change. Install WaveForms for Linux on that PC before a Digilent test.

!!! success "Self-hosted Runner = Remote Test"
    The request from a GitHub Issue or a manual workflow run runs on a registered Ubuntu or Windows machine,
    such as a lab PC or a server on your network, and the result returns to the issue.

The job can use that machine’s installed drivers, reachable devices, and attached equipment.
Keep the runner application online and make the machine available to this repository.
GitHub selects any available runner with all the listed labels. Assign `hw-test` to a runner that works directly on its host, even for Mock CT, Unittest, and environment checks. Assign `wsl` instead to a WSL runner.
[Self-hosted runner requirements and routing](https://docs.github.com/en/actions/reference/runners/self-hosted-runners)

!!! danger "Only trusted authors can start a test"
    The repository is public, and a request runs code on the runner machine.
    The workflow ignores an Issue unless its author is the owner, a member, or a collaborator of the repository.

!!! warning "HIL"
    HIL requires a self-hosted runner with access to the hardware and a fixture that implements `hil`.
    The workflow passes the repository variable `PYTEST_HIL_ALLOW` to the runner; a HIL request fails unless it is `true`.
    Only `CT-DIGILENT-*` and `CT-FTDI-*` implement `hil`: they [check the equipment](../test-framework/test-equipment.md#equipment-check) connected to the runner.
    Use the separate tiered pipeline on the bench machine for physical testing.

[Mock / QEMU / HIL](../architecture/mock-qemu-hil.md) · [Fixtures](../test-framework/fixtures.md)

!!! info "The Python environment is installed once"
    A self-hosted runner keeps the environment outside the workspace, in `ai-ct-venv` of the runner tool folder.
    A new `requirements.txt` or Python version creates a new environment; delete old folders there when they are no longer needed.

#### Check the remote environment

Open a **Test Environment Check** issue with the same environment and OS before the first test on a runner.
The issue comment reports the actual runner name, OS, architecture, Python version, and Ollama status.
If a self-hosted job stays queued, check the runner’s status and labels under **Settings → Actions → Runners**.
[Assigning runner labels](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/apply-labels)

### Run all tests of one equipment

Select a group instead of one TEST ID. One request then runs all its tests, and one comment lists every result.
This is much faster than one Issue for each test, because the setup and the publication run only once.

| Test ID in the form | Runs |
|---|---|
| `CT-DIGILENT-*` | All Digilent tests |
| `CT-FTDI-*` | All FTDI tests |

In `hil` mode a group leaves out the tests that [need wires](../test-framework/test-equipment.md#equipment-check). Select those one by one.
A group uses Ollama only for failed tests; passed tests get the rule-based analysis.

### Review results

Read the result in the issue comments.
The comment shows the measured waveforms and links to the full result page on this site.

**Request Latency** above the Test Summary shows when GitHub received the request, when it was completed, and how long each stage took:

| Item | Meaning |
|---|---|
| Request received | Date and time when GitHub received the Issue request |
| Completed | Date and time when the runner finished the request |
| Request check | GitHub reads the request |
| Waiting for the runner | The runner is busy, offline, or starting |
| Setup | Source and Python environment |
| Test run | The test itself |
| Analysis and report | Local LLM and Markdown |
| Reason | Why the longest stage took its time |

A group request such as `CT-FTDI-*` also gets one page with all of its results in [Group Results](../tests/groups/index.md).

| Place | Contents | Kept |
|---|---|---|
| Issue comment | Report, Sub Test Results, SVG captures | With the Issue |
| Result page on this site | The same report, history of the TEST ID | Yes |
| [`ct-result_00` branch](#site-branches) | Markdown reports and SVG captures | Yes |
| Workflow artifact | Result JSON, logs, all reports | 1 day |

An Issue request always creates the result page. For a manual run, clear `report_mkdocs` to skip it.
The comment then has no waveforms; they are only in the artifact.

Open the run in **Actions** to see the step logs and the `test-request-<run-id>` artifact.
The artifact contains the outputs generated for the request, such as result JSON, test logs, reports, and HTML coverage.
[Report Pipeline](../architecture/report-pipeline.md)

### Site branches

The project uses GitHub as its database: the source and the test results stay in separate branches, so test runs do not fill the source history.
The site shows both branches as one. MkDocs reads only the `docs/` folder, so GitHub Actions puts the files of both branches there before the build.

```mermaid
flowchart LR
    MAIN["**main** <br/> Latest version tag"] -->|Documentation| DOCS["docs/ <br/> in GitHub Actions"]
    RESULTS[("**ct-result_00** <br/> Test Results")] -->|docs/tests| DOCS
    DOCS --> INDEX["Refresh the <br/> Test Results indexes"] --> BUILD["mkdocs build <br/> strict"]
    BUILD --> PAGES["gh-pages"] --> SITE["**GitHub Pages**"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class MAIN,RESULTS entry
    class DOCS,INDEX,BUILD,PAGES result
    class SITE focus
```

| Branch | Contents | Updated by |
|---|---|---|
| `main` | Source, documentation, and older Test Results | You |
| `ct-result_00` | **Test Results** database: reports and SVG captures of the GitHub requests | GitHub Actions, after each request with a result |
| `gh-pages` | The built site | GitHub Actions, at each deployment |

| Change | Appears on the site |
|---|---|
| New Test Result | Automatically, when the request ends |
| Documentation on `main` | With the next `v*` tag |

!!! warning "Keep `ct-result_00` and `gh-pages`"
    Do not merge, edit, or delete these branches. `ct-result_00` holds the only permanent copy of these Test Results, and the captures in the Issue comments link to it.

#### Test Results branches

This table lists every branch that stores Test Results. Update it when you add or close a branch.

| Branch | Stores | Tests | Since | State | On the site |
|---|---|---|---|---|---|
| [`ct-result_00`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/ct-result_00/docs/tests) | All GitHub requests | Pytest, Unittest, groups | 2026-12-25 | **Active** | Yes |
| `ct-result_01` | The next results, when `ct-result_00` becomes too large | Same | - | Planned | - |

| State | Meaning |
|---|---|
| **Active** | GitHub Actions saves new results here. Only one branch is active |
| Archived | Read only. Keep it, because Issue comments link to its captures |
| Planned | Does not exist yet |

Check the branches on GitHub from any PC:

| Goal | Command |
|---|---|
| List the branches | `git ls-remote --heads origin "ct-result_*"` |
| Show the latest results | `git fetch origin ct-result_00`, then `git log --oneline -10 origin/ct-result_00` |
| List the stored files | `git ls-tree -r --name-only origin/ct-result_00` |

!!! tip "Planned: more than one branch"
    Today `test_envs/tool_github/result_site.py` saves to and reads from `ct-result_00` only.
    Before `ct-result_01` can be used, it must save to the active branch and add the results of all branches to the site.

!!! note "Local preview"
    `mkdocs serve` shows only the files of your working folder. The Test Results of the GitHub requests are on this site: [Group](../tests/groups/index.md) · [Pytest](../tests/pytest/index.md) · [Unittest](../tests/unittest/index.md).

### Deploy the documentation

Use the separate deployment workflow to publish the site. [Deploy (mkdocs) to GitHub Pages](https://github.com/JeonghunLee/AI-driven-CI-CT/actions/workflows/github_pages.yaml)
Manual runs and `v*` tag pushes run `mkdocs build --strict` before deploying.
Tag runs also attach the documentation ZIP to the GitHub Release.
An Issue request deploys the latest `v*` tag again with the new result. It does not publish documentation changes that have no tag yet.
[Blog: Github Pages/Mkdocs/ReadMe 정리2](https://ahyuo79.blogspot.com/2026/01/github-pagesmkdocsreadme-2.html) · [Blog: Github Action 기본사용법](https://ahyuo79.blogspot.com/2023/11/github-action.html)

!!! success "Browse published test results"
    The website includes the latest 20 executions per test type and all results of GitHub requests.
    [Pytest Results](../tests/pytest/index.md) · [Unittest Results](../tests/unittest/index.md)
