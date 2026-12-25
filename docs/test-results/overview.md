# Test Results Overview

<br/>

!!! abstract "Test Results"
    GitHub is the database for the results of the GitHub requests. New results go to their own branch, separate from the source. Older results are on `main`.
    This site shows the results of `main` and of the active branch together. [How the site is built](../test-operation/github-actions.md#site-branches)

## Result pages

<br/>

| Page | Shows |
|---|---|
| [Group Results](../tests/groups/index.md) | One page for each request that checks a whole equipment, such as `CT-FTDI-*` |
| [Pytest Results](../tests/pytest/index.md) | Every CT result and the history of each TEST ID |
| [Unittest Results](../tests/unittest/index.md) | Every unit test run |

## Result branches

<br/>

This table lists every branch that stores Test Results. Update it when a branch is added or closed.

| Branch | Stores | Saved by | Since | Until | State | On this site |
|---|---|---|---|---|---|---|
| [`main`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/docs/tests) | Older results, committed with the source | Developer, with `git push` | 2026-08-18 | 2026-10-25 | **In use** | Latest 20 runs per test type |
| [`ct-result_0000`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/ct-result_0000/docs/tests) | All GitHub requests: Pytest, Unittest, groups | GitHub Actions | 2026-12-25 | - | **Active** | All |
| `ct-result_0001` | The requests after `ct-result_0000` is closed | GitHub Actions | - | - | Planned | - |

| State | Meaning |
|---|---|
| **In use** | The site shows these results, but GitHub Actions adds none |
| **Active** | GitHub Actions saves new results here. Only one branch is active |
| Archived | Closed for new results. Keep it, because the Issue comments link to its captures |
| Planned | Does not exist yet |

### Add a result branch

The number at the end counts up: `ct-result_0000`, `ct-result_0001`, `ct-result_0002`.

| Step | Work |
|---|---|
| 1 | Create the next branch, such as `ct-result_0001` |
| 2 | Save new results to it: `BRANCH` in `test_envs/tool_github/result_site.py` |
| 3 | Set the old branch to **Archived** and the new one to **Active** in the table above |

!!! warning "Planned: results of several branches on the site"
    Today `result_site.py` saves to and reads from one branch only. If only `BRANCH` changes, the results of the old branch disappear from this site.
    Before the first extension, `result_site.py` must add the results of all `ct-result_*` branches.

### Manage the branches remotely

These commands work from any PC with a clone of the repository:

| Goal | Command |
|---|---|
| List the result branches | `git ls-remote --heads origin "ct-result_*"` |
| Get the latest results | `git fetch origin ct-result_0000` |
| Show the last 10 results | `git log --oneline -10 origin/ct-result_0000` |
| List the stored files | `git ls-tree -r --name-only origin/ct-result_0000` |
