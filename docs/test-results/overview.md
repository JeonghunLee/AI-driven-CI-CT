# Test Results Overview

<br/>

!!! abstract "Test Results"
    GitHub is the database for the results of the GitHub requests. New results go to their own branch, separate from the source. Older results are on `main`.
    This site shows the results of all branches together. [How the site is built](../test-operation/github-actions.md#site-branches)

## Results by branch

<br/>

Select an ID to see its results.

<!-- result-tabs -->

## Result pages

<br/>

| Page | Shows |
|---|---|
| [Group Results](../tests/groups/index.md) | One page for each request that checks a whole equipment, such as `CT-FTDI-*` |
| [Pytest Results](../tests/pytest/index.md) | Every CT result and the history of each TEST ID |
| [Unittest Results](../tests/unittest/index.md) | Every unit test run |

## Result branches

<br/>

Each branch is the **ID** of one result store. Update this table when a branch is added.

| ID (branch) | Remote / Local | Runner | Stores | Saved by | Since | Until | State | On this site |
|---|---|---|---|---|---|---|---|---|
| [`main`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/docs/tests) | Local | - (developer PC, VS Code) | Older results, committed with the source | Developer, with `git push` | 2026-08-18 | 2026-10-25 | **In use** | Latest 20 runs per test type |
| [`ct-result_0000`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/ct-result_0000/docs/tests) | **Remote** | **Self-hosted Runner** `jhlee-hw-01`, Windows | All GitHub requests: Pytest, Unittest, groups | GitHub Actions | 2026-12-25 | - | **Active** | All |
| `ct-result_0001` | Remote | Self-hosted Runner | The requests after `ct-result_0000` | GitHub Actions | - | - | Next | - |

| Remote / Local | Meaning |
|---|---|
| Local | The developer ran the test directly on a PC, without GitHub |
| **Remote** | A GitHub request ran the test on a runner. The Runner column shows which one |

| State | Meaning |
|---|---|
| **In use** | The site shows these results, but GitHub Actions adds none |
| **Active** | The branch with the highest number. GitHub Actions saves new results here |
| Archived | An older `ct-result` branch. Keep it: the site shows its results, and the Issue comments link to its captures |
| Next | Does not exist yet |

### Add a result branch

Start the workflow [Add a Test Results branch](https://github.com/JeonghunLee/AI-driven-CI-CT/actions/workflows/result_branch.yml) with **Run workflow**. GitHub Actions does the rest:

| Step | Done by |
|---|---|
| Start the workflow | Developer, from any browser |
| Create the next ID, such as `ct-result_0001` | GitHub Actions |
| Save new results to the branch with the highest number | GitHub Actions |
| Show the results of all `ct-result` branches on this site | GitHub Actions |
| Update the table above | Developer, in this page |

### Manage the branches remotely

These commands work from any PC with a clone of the repository:

| Goal | Command |
|---|---|
| List the result branches | `git ls-remote --heads origin "ct-result_*"` |
| Get the latest results | `git fetch origin ct-result_0000` |
| Show the last 10 results | `git log --oneline -10 origin/ct-result_0000` |
| List the stored files | `git ls-tree -r --name-only origin/ct-result_0000` |
