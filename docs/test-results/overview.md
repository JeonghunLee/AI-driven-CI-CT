# Test Results Overview

<br/>

!!! abstract "Test Results"
    GitHub is the database for the results of the GitHub requests. New results go to a **DB Branch**, separate from the source. [Why?](#why-use-a-db-branch) Older results are in the DB Branch `main`.
    This site shows the results of all DB Branches together. [How the site is built](../test-operation/github-actions.md#site-branches)

## Results by DB Branch

<br/>

Select an **ID (DB Branch)** to see its results.

<!-- result-tabs -->

## Result pages

<br/>

| Page | Shows |
|---|---|
| [Group Results](../tests/groups/index.md) | One page for each request that checks a whole equipment, such as `CT-FTDI-*` |
| [Pytest Results](../tests/pytest/index.md) | Every CT result and the history of each TEST ID |
| [Unittest Results](../tests/unittest/index.md) | Every unit test run |

## DB Branches

<br/>

A **DB Branch** is a Git branch that stores Test Results, like a database. Its name is the ID of the store. Update this table when a DB Branch is added.

!!! note "DB Branch and Branch"
    | Name | Meaning | Example |
    |---|---|---|
    | **DB Branch** | Where the result is stored | `ct-result_0000` |
    | Branch | Source that was tested, shown under **Test Source** in a result | `main` |


| ID (DB Branch) | Remote / Local | Runner | Stores | Period | State |
|---|---|---|---|---|---|
| [main](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/docs/tests) | Local | - | Older results from VS Code | 2026-08-18 to 2026-10-25 | **In use** |
| [ct-result_0000](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/ct-result_0000/docs/tests) | **Remote** | **Self-hosted Runner** `jhlee-hw-01`, Windows | All GitHub requests | From 2026-12-25 | **Active** |
| ct-result_0001 | Remote | Self-hosted Runner | Later GitHub requests | - | Next |

| Remote / Local | Test runs on | Saved by | On this site |
|---|---|---|---|
| Local | The PC of the developer, without GitHub | Developer, with `git push` | Latest 20 runs per test type |
| **Remote** | The runner in the Runner column, started by a GitHub request | GitHub Actions | All |

| State | Meaning |
|---|---|
| **In use** | The site shows these results, but GitHub Actions adds none |
| **Active** | The DB Branch with the highest number. GitHub Actions saves new results here |
| Archived | An older `ct-result` DB Branch. Keep it: the site shows its results, and the Issue comments link to its captures |
| Next | Does not exist yet |

### Why use a DB Branch

GitHub Actions saves a result after every request. A DB Branch keeps these automatic commits away from the source.

| Reason | With a DB Branch | If every result went to `main` |
|---|---|---|
| **Source history** | Only source commits on `main` | One more commit for each request between the source commits |
| **Daily work** | `git push` works as usual | `git pull` before almost every push |
| **Size** | Close a full DB Branch and start the next one | The working folder grows with every result |
| **No server** | GitHub stores the results, with their history | The same |
| **Remote access** | Any PC or browser reads the results on GitHub | The same |

!!! info "What it costs"
    The results of the DB Branches `ct-result_NNNN` are not in the working folder, so `mkdocs serve` does not show them.
    The deployment adds them to the site: [Site branches](../test-operation/github-actions.md#site-branches).

### Add a DB Branch

Start the workflow [Add a DB Branch](https://github.com/JeonghunLee/AI-driven-CI-CT/actions/workflows/result_branch.yml) with **Run workflow**. GitHub Actions does the rest:

| Step | Done by |
|---|---|
| Start the workflow | Developer, from any browser |
| Create the next ID (DB Branch), such as `ct-result_0001` | GitHub Actions |
| Save new results to the DB Branch with the highest number | GitHub Actions |
| Show the results of all `ct-result` DB Branches on this site | GitHub Actions |
| Update the table above | Developer, in this page |

### Manage the DB Branches remotely

These commands work from any PC with a clone of the repository:

| Goal | Command |
|---|---|
| List the DB Branches | `git ls-remote --heads origin "ct-result_*"` |
| Get the latest results | `git fetch origin ct-result_0000` |
| Show the last 10 results | `git log --oneline -10 origin/ct-result_0000` |
| List the stored files | `git ls-tree -r --name-only origin/ct-result_0000` |
