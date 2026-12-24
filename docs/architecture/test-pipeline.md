# Test Pipeline

<br/>

!!! abstract "Test Pipeline"
    Tests start from VS Code, the CLI, local MCP, or GitHub Actions.
    Each entry point selects a test target and execution environment before running `pytest`.
    CT cases record results by **TEST ID**, while Unittest records results by **session**.

```mermaid
flowchart LR
    REG["**Register** <br/> test_catalog"] --> COL["Collect <br/> validate markers"]
    COL --> RUN["Run <br/> --test-id · --fixture-mode"]
    RUN --> REC["Record <br/> ct_result · result hook"]
    REC --> REP["**Report** <br/> Pipeline"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class REG entry
    class REC result
    class REP focus
```

## Standard test execution

<br/>

| Stage | Behavior |
| --- | --- |
| Register | `python -m test_envs.tools.test_catalog` reads `@pytest.mark.ct` definitions, builds the catalog, and refreshes TEST ID choices in VS Code and GitHub. MCP reads the same catalog. |
| Collect | Pytest checks for duplicate TEST IDs, required marker fields, fixture names, and supported modes. It collects unit tests under `test_programs/unittest/`. |
| Run | For CT cases, `--test-id` selects the case and `--fixture-mode` selects the fixture mode. For Unittest, select the full directory or a scope supported by the entry point. |
| Record | The CT `ct_result` records measurements and logs. The Unittest result hook collects each function's status and failure details for the session. |
| Report | The [Report Pipeline](report-pipeline.md) reads the normalized JSON and logs. |

!!! tip "Authoring rules"
    See [Pytest](../pytest_framework.md), [Unittest](../unittest_framework.md), and
    [Fixtures](../test-framework/fixtures.md) for test authoring rules and valid fixture combinations.

## Tiered firmware validation

<br/>

`python -m test_envs.test_pipeline.tiered` runs Unittest and Mock CT. With a
firmware profile, the pipeline first builds or copies the image. If host tests
pass, it verifies that the image boots in QEMU. When hardware measurements are
explicitly requested, the runner verifies the earlier stages and image
integrity before flashing the same firmware onto the device.

!!! note "Evidence"
    The runner records the outcome and evidence for each stage under `test_reports/tiered/ct-*/`.
    See [Mock / QEMU / HIL](mock-qemu-hil.md) for configuration and pass criteria.

