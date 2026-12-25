# Mock / QEMU / HIL

<br/>

!!! abstract "Mock / QEMU / HIL"
    Validation starts with repeatable host tests, then extends to firmware boot and hardware measurements.
    Use a local profile for stages that require firmware or physical equipment.

```mermaid
flowchart LR
    T1["**Tier 1** <br/> Unittest / Mock HAL"] -->|pass| QEMU["**Tier 1** <br/> QEMU boot"]
    QEMU -->|pass, --hil| HIL["**Tier 2** <br/> HIL flash and measure"]
    HIL --> EVID["Evidence <br/> test_reports/tiered/ct-*/"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class T1 entry
    class QEMU result
    class HIL focus
```

<br/>

| Stage | Scope | Pass criteria |
| --- | --- | --- |
| Tier 1 · Unittest / Mock HAL | Function behavior and mock regression tests for UART, USB, and networking. | Each test run succeeds and its JUnit XML contains passing tests. |
| Tier 1 · QEMU | Firmware boot and initialization on the machine configured in the profile. | Serial output contains a complete line matching `qemu.ready_line` before the timeout. |
| Tier 2 · HIL | Flash a physical board and verify its signals with instrumentation. | Flash the image that passed Tier 1 and confirm that every required measurement is within the configured limits. |

## Firmware and bench profiles

<br/>

Use `test_envs/test_pipeline/ct.example.json` as a starting point for
`ct.local.json`. Set the firmware path, QEMU machine and console options,
instrument addresses, flash commands, and measurement limits for the target
board. Supply the build, QEMU, and flash commands as argument arrays. Use
`{firmware}` as the argument where the runner should insert the firmware path.

```sh
python -m test_envs.test_pipeline.tiered
python -m test_envs.test_pipeline.tiered --config test_envs/test_pipeline/ct.local.json
```

!!! warning "Running the hardware bench"
    Prepare the instruments and supply the profile with `--hil` and `PYTEST_HIL_ALLOW=true`.

| Safeguard | Behavior |
| --- | --- |
| Image integrity | Records the prepared image's SHA-256 and checks it after QEMU and before and after flashing |
| Bench lock | `hil.lock_path` prevents concurrent use of a shared bench |
| Recovery logs | Logs capture the outcome of recovery attempts if flashing or a measurement session is interrupted |

!!! info "Pytest CT on hardware"
    A Pytest CT case can use physical hardware only when its fixture implements `hil`. Only the equipment checks, `FIXTURE-011` and `FIXTURE-012`, do.
    The tiered runner's `--hil` option uses the image that passed Tier 1 for the bench tests.
    See [Test Equipment](../test-framework/test-equipment.md) and [Fixtures](../test-framework/fixtures.md) for equipment roles and modes.

