# Extension Guide

<br/>

!!! abstract "Extension Guide"
    | Use | For |
    | --- | --- |
    | **Pytest CT** | Communication scenarios and instrument measurements |
    | **Unittest** | Framework and adapter behavior in isolation |

    Reuse an existing fixture when it provides the equipment and interfaces you need.
    [Pytest](../pytest_framework.md) · [Unittest](../unittest_framework.md)

## Add a CT test

<br/>

```mermaid
flowchart LR
    F["**Fixture** <br/> fixture_NNN <br/> FIXTURE_META"] --> T["Test case <br/> test_fixture_NNN_*.py <br/> @pytest.mark.ct"]
    T --> A["Assert and record <br/> ct_result"]
    A --> C["**Catalog** <br/> test_catalog"]
    C --> R["Run in <br/> **mock** mode"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class F entry
    class A,C result
    class R focus
```

1. Find a fixture that supplies the required interfaces and instruments.
   For a new combination, define `fixture_<NNN>` and `FIXTURE_META` under `test_programs/pytest/fixtures/`.
2. Add the test in `test_programs/pytest/test_cases/test_fixture_<NNN>_*.py` and accept the fixture with the same number.
   Set a unique `test_id`, a `category`, a `fixture_id`, and a default `fixture_mode` as literals in `@pytest.mark.ct`.
3. Assert the pass conditions in the test.
   Record report measurements in `ct_result.metrics` and `ct_result.statistics`.
4. Regenerate the catalog and collect the tests.
   Review changes to VS Code tasks, the Pytest Issue form, and GitHub Actions choices alongside the test change.

```bash
python -m test_envs.tools.test_catalog
python -m pytest --collect-only test_programs/pytest/test_cases -m ct
```

!!! tip "First run"
    Select the new case with `--test-id` and run it in Mock mode.
    [Fixtures](../test-framework/fixtures.md)

## Add interfaces and instruments

<br/>

Implement communication with the `TestInterface` contract.

| Folder | Contents |
| --- | --- |
| `hil/` | Physical communication or measurement handlers |
| `mock/` | Repeatable simulated behavior |

The fixture sets up and releases the objects for the selected mode.

!!! warning "Physical bench measurements"
    Check `HardwareBench`, measurement names, and range validation together.
    [Test Interface](../test-framework/test-interface.md) · [Test Equipment](../test-framework/test-equipment.md)

## Add a unit test

<br/>

Place framework and mock adapter tests in `test_*.py` under `test_programs/unittest/ct_framework/python/`.
Use `test_programs/unittest/python/` for product-specific Python tests.
Run through the project's pytest entry point to record session-level results.

```bash
python -m pytest test_programs/unittest/ct_framework/python
```

## Connect a standalone tool

<br/>

`test_envs.tools.extension_runner` can start a Python extension module that provides `main()`.
An integer returned by `main()` becomes the process exit code.

```bash
python -m test_envs.tools.extension_runner --module test_envs.tools.extensions.example
```

!!! note "VS Code"
    In `.vscode/launch.json`, select your module with `--module` in the extension launch configuration
    (`Run : Extension Module (Not Support Now)`).

