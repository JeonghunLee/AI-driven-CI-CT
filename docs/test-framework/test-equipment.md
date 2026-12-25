# Test Equipment

<br/>

!!! abstract "Test Equipment"
    Test equipment **measures** signals from the device under test (DUT) or **controls** the test setup.
    For `CT-UART-001`, the UART interface sends data and the Saleae instrument measures its timing.
    [Test Interface](test-interface.md)

```mermaid
flowchart LR
    IF["UART interface <br/> sends data"] --> DUT["DUT <br/> or mock"]
    DUT --> EQ["**Saleae** <br/> measures timing"]
    EQ --> REC["**ct_result.metrics** <br/> ct_result.statistics"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class IF entry
    class EQ result
    class REC focus
```

## Fixture equipment

<br/>

Equipment implementations live in the `mock/` and `hil/` folders under
`test_programs/pytest/test_equipments/<equipment>/`.

| Equipment | Mock behavior | Fixture | Source | Reference |
| --- | --- | --- | --- | --- |
| [Saleae](#saleae) | Calculates baud-rate error and jitter from a UART transmission. | `FIXTURE-001` | [`saleae/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/saleae) | [Logic 2 Automation](https://docs.saleae.com/automation/guides/getting-started) |
| [Digilent](#digilent) | Provides USB byte and packet counts, voltage, and integrity data; simulates the Analog Discovery 2 functions for the [equipment check](#equipment-check). | `FIXTURE-002`, `007`, `008`, `010`, `011` | [`digilent/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/digilent) | [WaveForms SDK Manual](https://digilent.com/reference/_media/waveforms_sdk_reference_manual.pdf) |
| [FPGA](#fpga) | Records connection state and the programmed image name. | `FIXTURE-004`, `009`, `010` | [`fpga/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/fpga) | No vendor SDK connected yet |
| [FTDI](#ftdi) | Interprets the MPSSE commands like the chip and returns the loopback data. | `FIXTURE-012` | [`ftdi/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/ftdi) | [PyFtdi](https://eblot.github.io/pyftdi/) · [Blog: FT2232 OpenOCD](https://ahyuo79.blogspot.com/2020/02/openocd-ftdi-jtag.html) |
| [Wireshark](#wireshark-planned) (Planned) | Replays a saved Network or USB capture file and reports packet statistics. | `FIXTURE-006` planned | `wireshark/` planned | [tshark](https://www.wireshark.org/docs/man-pages/tshark.html) · [tcpdump](https://www.tcpdump.org/manpages/tcpdump.1.html) |

!!! info "Where measurements go"
    The fixture supplies the instrument objects.
    Tests assert against the measurements and record selected values in `ct_result.metrics` and `ct_result.statistics`.
    [Fixtures](fixtures.md)

### Saleae

<br/>

!!! info "Saleae logic analyzer"
    Measures UART timing for `CT-UART-001` (`FIXTURE-001`). On a physical bench, captures come from the **Logic 2 automation server**.

    | Link | Purpose |
    | --- | --- |
    | [`test_equipments/saleae/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/saleae) | `mock/` and `hil/` implementations |
    | [Saleae Automation Guide](https://docs.saleae.com/automation/guides/getting-started) | Logic 2 automation setup |
    | [Blog: Logic Analyzer](https://ahyuo79.blogspot.com/2020/02/logic-analyzer.html) | Logic analyzer basics |

### Digilent

<br/>

!!! info "Digilent instrument"
    Measures the USB transfer for `CT-USB-001` (`FIXTURE-002`). On a physical bench, digital I/O goes through the **WaveForms SDK**.
    For a host-side view of the same transfers, see [USB capture](#usb-capture) (Planned).

    | Link | Purpose |
    | --- | --- |
    | [`test_equipments/digilent/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/digilent) | `mock/` and `hil/` implementations |
    | [WaveForms SDK Manual](https://digilent.com/reference/_media/waveforms_sdk_reference_manual.pdf) | SDK reference |
    | [Blog: Analog Discovery 2 기본 기능 확인](https://ahyuo79.blogspot.com/2022/07/analog-discovery-2.html) | Analog Discovery 2 functions |
    | [Blog: Analog Discovery2 - 기본 Scope 사용법](https://ahyuo79.blogspot.com/2023/01/analog-discovery2-scope.html) | Oscilloscope use |
    | [Blog: Analog Discovery Studio - Logic Analyzer 사용후기](https://ahyuo79.blogspot.com/2023/01/analog-discovery-studio-logic-analyzer.html) | Logic analyzer use |

### Equipment check

<br/>

These tests check the connected equipment itself. **No target board is needed.**

| TEST ID | Checks | Output and wiring |
| --- | --- | --- |
| `CT-DIGILENT-001` | USB voltage, current, and temperature | None |
| `CT-DIGILENT-002` | Offset and noise of both oscilloscope channels | Leave the inputs open |
| `CT-DIGILENT-003` | Capture of the 16 digital inputs | None |
| `CT-DIGILENT-004` | 10 kHz pattern on DIO 0, read back on the same pin | Output. Leave DIO 0 open |
| `CT-DIGILENT-005` | 1 kHz sine wave on W1, measured on channel 1 | Output. W1 to 1+, GND to 1- |
| `CT-DIGILENT-006` | V+ at 3.3 V, measured on channel 2 | Output. V+ to 2+, GND to 2- |
| `CT-DIGILENT-007` | DC, AC RMS, and true RMS of a known signal | Output. W1 to 1+, GND to 1- |
| `CT-DIGILENT-008` | Level and harmonic distortion of a 1 kHz sine wave | Output. W1 to 1+, GND to 1- |
| `CT-DIGILENT-009` | Capture that starts on a rising edge at 0.5 V | Output. W1 to 1+, GND to 1- |
| `CT-DIGILENT-010` | UART at 115200 baud | Output. DIO 1 to DIO 2 |
| `CT-DIGILENT-011` | Impedance of a 1 kOhm resistor | Output. W1 and 1+ → 1 kOhm DUT → 2+ → 1 kOhm reference → GND; GND to 1- and 2-. Remove V+ from 2+ first |
| `CT-DIGILENT-012` | 8-pin pattern on DIO 8 to 15, read back on the same pins | Output. Leave DIO 8 to 15 open |
| `CT-DIGILENT-013` | Sine, square, and triangle waves on W1 | Output. W1 to 1+, GND to 1- |
| `CT-DIGILENT-014` | W1 and W2 with a 90 degree phase | Output. W1 to 1+, W2 to 2+, GND to 1- and 2- |
| `CT-DIGILENT-015` | Frequency response from 100 Hz to 100 kHz | Output. W1 to 1+ and 2+, GND to 1- and 2- |
| `CT-DIGILENT-016` | SPI at 1 MHz | Output. DIO 1 to DIO 2. DIO 3 and 4 are outputs |
| `CT-DIGILENT-017` | I2C bus state and device scan | Output. DIO 5 and DIO 6, each with 4.7 kOhm to V+ |
| `CT-DIGILENT-018` | V- at -3.3 V, measured on channel 2 | Output. V- to 2+, GND to 2- |
| `CT-DIGILENT-019` | Read the channels and buffer sizes of the Digilent device | None |
| `CT-DIGILENT-020` | Drive each digital pin and read the level of all pins back | Output. Leave all DIO pins open |
| `CT-DIGILENT-021` | Generate four duty cycles and measure them on the same pins | Output. Leave DIO 0 to 3 open |
| `CT-DIGILENT-022` | Generate two signals with a 90 degree phase and measure the shift | Output. Leave DIO 0 and 1 open |
| `CT-DIGILENT-023` | Generate 1 MHz and sample it at 100 MHz | Output. Leave DIO 0 open |
| `CT-DIGILENT-024` | Generate 100 Hz and sample it at 50 kHz | Output. Leave DIO 0 open |
| `CT-DIGILENT-025` | Measure one 100 kHz pattern at four logic sample rates | Output. Leave DIO 0 open |
| `CT-DIGILENT-026` | Trigger the logic analyzer on a rising edge of DIO 0 | Output. Leave DIO 0 open |
| `CT-DIGILENT-027` | Capture both open oscilloscope channels at four sample rates | Leave the inputs open |
| `CT-DIGILENT-028` | Compare the resolution of the 5 V and 50 V oscilloscope ranges | Leave the inputs open |
| `CT-FTDI-001` | Both FT2232H channels, with the loopback inside the chip | None. All pins stay inputs |
| `CT-FTDI-002` | Check that the MPSSE engine of both channels answers invalid commands | None. All pins stay inputs |
| `CT-FTDI-003` | Loop back transfers around the USB packet limits | None. All pins stay inputs |
| `CT-FTDI-004` | Loop back fixed and random bit patterns | None. All pins stay inputs |
| `CT-FTDI-005` | Loop back 1 to 8 single bits | None. All pins stay inputs |
| `CT-FTDI-006` | Measure the MPSSE shift clock from the transfer time | None. All pins stay inputs |
| `CT-FTDI-007` | Loop back data from 10 kHz to the 30 MHz maximum clock | None. All pins stay inputs |
| `CT-FTDI-008` | Measure the loopback throughput at the maximum clock | None. All pins stay inputs |
| `CT-FTDI-009` | Measure the round trip time of one byte | None. All pins stay inputs |
| `CT-FTDI-010` | Use channels A and B at the same time with different data | None. All pins stay inputs |
| `CT-FTDI-011` | Open and close each channel 10 times | None. All pins stay inputs |
| `CT-FTDI-012` | GPIO: check that no open pin is low, then drive the free pins of both channels and read them back | Output. Leave all pins open |
| `CT-FTDI-013` | SPI: transfers from 100 kHz to 30 MHz, with the loopback inside the chip | Output. Leave ADBUS0 to 3 open |
| `CT-FTDI-014` | I2C: line levels and device scan | Output. Leave the pins open. [ESP-Prog](#esp-prog-board) cannot connect I2C devices to channel A |
| `CT-FTDI-015` | JTAG: data through the TAP states, with the loopback inside the chip | Output. Leave ADBUS0 to 3 open |
| `CT-FTDI-016` | UART: 9600 to 3000000 baud | Output. BDBUS0 (TXD) to BDBUS1 (RXD) of channel B |

| Permission | Allows |
| --- | --- |
| `PYTEST_HIL_ALLOW=true` | Opening the real equipment |
| `EQUIPMENT_OUTPUT_ALLOW=true` | Driving a pin or a supply: `CT-DIGILENT-004` to `018`, `020` to `026`, and `CT-FTDI-012` to `016` |

```powershell
$env:PYTEST_HIL_ALLOW = "true"
python -m pytest test_programs/pytest/test_cases --test-id CT-DIGILENT-001 --fixture-mode=hil -m ct
```

To check one equipment completely, use a group. In `hil` mode it runs only the tests without wires:

```powershell
$env:EQUIPMENT_OUTPUT_ALLOW = "true"
python -m pytest test_programs/pytest/test_cases --test-id "CT-FTDI-*" --fixture-mode=hil -m ct
```

!!! tip "Change only the 2+ wire"
    Keep `W1` to `1+`, `GND` to `1-` and `2-`, and `DIO 1` to `DIO 2`. Then move only the wire on `2+`.

    | Wire on 2+ | TEST ID |
    | --- | --- |
    | `V+` | `CT-DIGILENT-005` to `010`, `013`, `016` |
    | `V-` | `CT-DIGILENT-018` |
    | `W2` | `CT-DIGILENT-014` |
    | `W1` | `CT-DIGILENT-015` |
    | Resistor circuit | `CT-DIGILENT-011` |

!!! warning "Before an output test"
    Disconnect everything except the listed wires. A wrong connection can damage the equipment or a board.

The name and USB ID of each device are in `test_envs/configs/test_equipments.toml`, for Windows and Linux.
The report shows the USB ID of the device that the test used.

```toml
[digilent]
name = "Analog Discovery 2"
usb_id = "0403:6014"

[ft2232]
name = "FT2232H"
usb_id = "0403:6010"
board = "ESP-Prog"

# Pins that the board drives. The checks never use them as outputs.
[ft2232.input_only_pins]
ADBUS2 = "The TDO buffer of the ESP-Prog drives this pin"
```

!!! note "Two devices with an FTDI chip"
    Analog Discovery 2 also contains an FTDI chip. The FTDI check opens only the FT2232H (`0403:6010`).
    Close WaveForms and serial terminals first, because only one program can open a device.
    The check uses the D2XX driver on Windows and `pyusb` on Linux.

### FPGA

<br/>

!!! note "FPGA target"
    Tracks the connection and programmed image for `CT-FPGA-001` (`FIXTURE-004`), `CT-SOFTCORE-001` (`FIXTURE-009`), and `CT-SYSTEM-001` (`FIXTURE-010`).
    The `hil/` class is a generic `HILEquipmentController`; no vendor SDK is connected.

    | Link | Purpose |
    | --- | --- |
    | [`test_equipments/fpga/`](https://github.com/JeonghunLee/AI-driven-CI-CT/tree/main/test_programs/pytest/test_equipments/fpga) | `mock/` and `hil/` implementations |

#### FPGA waveform with GTKWave (Planned)

<br/>

!!! tip "Planned: FPGA simulation waveform"
    Not implemented yet. GTKWave belongs to the FPGA equipment, not to a separate instrument:
    in `mock` mode the FPGA runs as an RTL simulation that writes a waveform,
    Python judges the waveform, and GTKWave is only for viewing it.

| FPGA mode | Target | Evidence |
| --- | --- | --- |
| `mock` | RTL simulation (cocotb + Icarus Verilog or Verilator) | VCD/FST waveform, checked in Python, viewed in GTKWave |
| `hil` | Physical FPGA board programmed over JTAG (for example an FTDI JTAG cable), controlled over UART and FTDI | Programmed image, UART responses, and measurements from bench equipment |

```mermaid
flowchart LR
    SIM["**FPGA mock** <br/> RTL simulation <br/> cocotb + Icarus / Verilator"] --> WAVE["Waveform file <br/> VCD or FST"]
    WAVE --> PARSE["Python VCD parser <br/> edges, period, timing"]
    PARSE --> REC["**ct_result** <br/> metrics · statistics <br/> PASS / FAIL"]
    WAVE --> GTKW["view.gtkw <br/> generated by pyvcd"]
    GTKW -.->|on failure| VIEW["GTKWave <br/> manual review"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class SIM entry
    class WAVE,GTKW result
    class REC focus
```

The whole FPGA flow can stay in Python:

| Library | Role | FPGA mode | Reference |
| --- | --- | --- | --- |
| `pytest` | Runs and manages every test, including the FPGA CT case | `mock`, `hil` | [pytest](https://docs.pytest.org/) |
| `cocotb` | Python-based RTL testbench, with Icarus Verilog or Verilator as the simulator | `mock` | [cocotb](https://www.cocotb.org/) |
| `vcdvcd` | Analyzes the VCD waveform: edges, periods, timing | `mock` | [vcdvcd](https://github.com/cirosantilli/vcdvcd) |
| `pyvcd` | Writes and parses VCD files, and writes `.gtkw` view files (`vcd.gtkw`) | `mock` | [pyvcd](https://pyvcd.readthedocs.io/) |
| `matplotlib` | Plots the waveform as an image for the report | `mock` | [matplotlib](https://matplotlib.org/) |
| `pyserial` | Controls the physical FPGA over UART (already in `requirements.txt`) | `hil` | [pySerial](https://pyserial.readthedocs.io/) |
| FTDI equipment | Controls SPI, I2C, GPIO, and JTAG through an FT2232H. See [FTDI](#ftdi-bus-functions) | `hil` | - |
| GTKWave | Views the waveform; scripted with Tcl (`gtkwave -S script.tcl`), not a Python library | Manual review | [GTKWave](https://gtkwave.github.io/gtkwave/) |

!!! info "GTKWave has no Python API"
    Python controls GTKWave only by launching it with `subprocess`, a waveform file, a `.gtkw` view file, and an optional Tcl script.
    The PASS/FAIL decision therefore stays in Python, like the Saleae measurements.

!!! warning "Headless runners"
    GitHub-hosted runners have no display, so they cannot open the GTKWave window.
    Run only the Python waveform checks in CI, and store the VCD and `.gtkw` files as evidence for manual review.

!!! success "Waveform image in the report"
    `matplotlib` with the non-GUI `Agg` backend saves a PNG of the key signals without a display,
    so the waveform can appear in the Markdown report even on headless runners.

Planned layout. It reuses `FIXTURE-004` (JTAG + FPGA),
and follows the [Equipment Extension](../pytest_framework.md#equipment-extension) rules:

```text
test_programs/pytest/
├── test_equipments/fpga/
│   ├── mock/      # cocotb simulation, vcdvcd/pyvcd analysis, .gtkw and matplotlib output
│   └── hil/       # Physical FPGA over JTAG, pyserial UART, FTDI SPI/I2C/GPIO
├── fixtures/fixture_004_jtag_fpga.py          # existing fixture
└── test_cases/test_fixture_004_fpga_waveform.py   # planned CT case
```

### FTDI

<br/>

`FIXTURE-012` checks both channels of an FT2232H in `mock` and `hil` mode.
`CT-FTDI-001` to `011` keep the loopback inside the chip, so they need no wiring and every pin stays an input.
`CT-FTDI-012` to `016` check the bus functions and drive pins.

| Function | TEST ID |
| --- | --- |
| Loopback data, transfer sizes, bit patterns, single bits | `CT-FTDI-001`, `003`, `004`, `005` |
| MPSSE engine answer, opening the channels again | `CT-FTDI-002`, `011` |
| Shift clock from 10 kHz to 30 MHz | `CT-FTDI-006`, `007` |
| Throughput and round trip time | `CT-FTDI-008`, `009` |
| Both channels at the same time | `CT-FTDI-010` |
| [GPIO, SPI, I2C, JTAG, UART](#ftdi-bus-functions) | `CT-FTDI-012` to `016` |

| Source in `test_equipments/ftdi/` | Role |
| --- | --- |
| `mpsse.py` | MPSSE commands, used by both modes |
| `buses.py` | GPIO, SPI, I2C, and JTAG on the MPSSE pins, used by both modes |
| `hil/` | D2XX driver on Windows, `pyusb` on Linux |
| `mock/` | Simulated MPSSE engine |

#### Run the FTDI checks

<br/>

| Goal | GitHub Issue: TEST ID | Command |
| --- | --- | --- |
| **All checks without wires** | `CT-FTDI-*` | `--test-id "CT-FTDI-*"` |
| One check | `CT-FTDI-013` | `--test-id CT-FTDI-013` |
| UART, with the wire connected | `CT-FTDI-016` | `--test-id CT-FTDI-016` |

=== "GitHub Issue"

    1. Open a **Pytest Request** Issue and select the TEST ID.
    2. Select `hil`, `Self-hosted Runner`, Host `Windows`, and Runner OS `Same as Host`.
    3. Read the result in the Issue comment.

=== "Windows PowerShell"

    ```powershell
    $env:PYTEST_HIL_ALLOW = "true"
    $env:EQUIPMENT_OUTPUT_ALLOW = "true"
    python -m pytest test_programs/pytest/test_cases --test-id "CT-FTDI-*" --fixture-mode=hil -m ct
    ```

=== "Mock, no equipment"

    ```powershell
    python -m pytest test_programs/pytest/test_cases --test-id "CT-FTDI-*" --fixture-mode=mock -m ct
    ```

| TEST ID | `PYTEST_HIL_ALLOW` | `EQUIPMENT_OUTPUT_ALLOW` | Pins |
| --- | --- | --- | --- |
| `CT-FTDI-001` to `011` | Required | Not needed | Not used |
| `CT-FTDI-012` to `015` | Required | Required | Leave open |
| `CT-FTDI-016` | Required | Required | `BDBUS0` to `BDBUS1` |

!!! success "Measured on a real FT2232H"
    Values from the Windows self-hosted runner on 2026-12-25.

    | Check | Result | Limit | Issue |
    | --- | --- | --- | --- |
    | Shift clock at 50, 100, 200 kHz | 49.8, 98.5, 198.9 kHz | Within 20 % | [#45](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/45) |
    | Throughput, channel A | 1724 KiB/s | More than 50 KiB/s | [#47](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/47) |
    | Throughput, channel B | 2122 KiB/s | More than 50 KiB/s | [#47](https://github.com/JeonghunLee/AI-driven-CI-CT/issues/47) |

    The time includes USB and Python, so it is lower than the limit of the chip.

#### ESP-Prog board

<br/>

The FT2232H of the test bench is on an Espressif ESP-Prog, a debug adapter for the ESP32.
A buffer (74AHC125) between the chip and the JTAG header gives each JTAG pin one direction.

| Pin | Connection on the board | As output |
| --- | --- | --- |
| `ADBUS0`, `ADBUS1`, `ADBUS3` | Through the buffer to TCK, TDI, and TMS | Yes |
| **`ADBUS2`** | **From TDO: the buffer drives this pin** | **No** |
| `BDBUS0` (TXD), `BDBUS1` (RXD) | Directly to pins 5 and 3 of the Program header | Yes |
| `BDBUS2` (RTS), `BDBUS4` (DTR) | Reset and boot mode of the ESP32 | Yes, without an ESP32 |

`CT-FTDI-012` does not drive `ADBUS2` and shows the reason in the result.

!!! note "General FT2232H board"
    This limit comes from the buffer of the ESP-Prog, not from the FT2232H. A board that connects the chip pins directly to its headers does not have it.
    For such a board, change `board` and delete `[ft2232.input_only_pins]` in `test_equipments.toml`. `CT-FTDI-012` then drives all 32 pins.

!!! danger "Never connect TCK to TDI"
    On the JTAG header, TCK (`ADBUS0`) and TDI (`ADBUS1`) are both buffer outputs. A wire between them shorts two outputs.
    For the UART check, use only pins 3 and 5 of the 6-pin Program header.

!!! info "Schematic"
    [ESP32-PROG V2.1](https://dl.espressif.com/dl/schematics/SCH_ESP32-PROG_V2.1_20190709.pdf)

#### FTDI bus functions

<br/>

The MPSSE engine gives Python direct control of the DUT buses.
The functions use the FTDI driver of the equipment check; they need no `pyftdi`.

| Function | Call | Use |
| --- | --- | --- |
| GPIO | `ftdi.gpio(channel)`: `write(value, outputs)`, `read()` | Toggle DUT reset, select the boot mode, read a status pin |
| SPI | `ftdi.spi(channel, frequency)`: `transfer(data)` | Read an ID register, write SPI flash. Mode 0 only |
| I2C | `ftdi.i2c(channel)`: `scan()`, `write(address, data)`, `read(address, count)` | Read a sensor or EEPROM, scan the bus |
| JTAG | `ftdi.jtag(channel)`: `read_idcode()`, `scan_dr(data)`, `reset()` | Read the IDCODE of an FPGA or CPU |
| [UART](#ftdi-uart) | `ftdi.uart_loopback(channel, data, baudrate)` | Check the TXD and RXD pins. Windows only |

| Pin | GPIO | SPI | I2C | JTAG | UART |
| --- | --- | --- | --- | --- | --- |
| `ADBUS0` | Bit 0 | SCK | SCL | TCK | TXD |
| `ADBUS1` | Bit 1 | MOSI | SDA | TDI | RXD |
| `ADBUS2` | Bit 2 | MISO | - | TDO | - |
| `ADBUS3` | Bit 3 | CS | - | TMS | - |

Channel B uses `BDBUS` in the same way. On the ESP-Prog, use channel A for JTAG and channel B for the UART.

```python
ftdi = fixture_012.ftdi
with ftdi.gpio(ftdi.channels[0]) as gpio:
    gpio.write(0x0001, outputs=0x0001)  # Drive ADBUS0 only
    levels = gpio.read()
with ftdi.spi(ftdi.channels[0], 1_000_000) as spi:
    answer = spi.transfer(b"\x9f\x00\x00\x00")  # Read the ID of an SPI flash
with ftdi.i2c(ftdi.channels[0]) as i2c:
    addresses = i2c.scan()
with ftdi.jtag(ftdi.channels[0]) as jtag:
    idcode = jtag.read_idcode()
```

```mermaid
flowchart LR
    TEST["**Test case** <br/> CT-FTDI-001 to 016"] --> MODE{"Fixture mode"}
    MODE -->|mock| MOCK["Simulated FT2232H <br/> mock/"]
    MODE -->|hil| DRV["USB driver <br/> D2XX, pyusb"]
    DRV --> MPSSE["MPSSE engine <br/> mpsse.py, buses.py"]
    DRV --> UART["UART <br/> 016"]
    DRV -.->|Planned| FIFO["FIFO <br/> FPGA, CPLD"]
    MPSSE --> LOOP["Loopback inside the chip <br/> 001 to 011 <br/> SPI 013, JTAG 015"]
    MPSSE --> PINS["Real pins <br/> GPIO 012, I2C 014"]
    UART --> WIRE["Wire <br/> BDBUS0 to BDBUS1"]
    MOCK --> REC["**ct_result** <br/> Metrics, Sub Test Result"]
    LOOP --> REC
    PINS --> REC
    WIRE --> REC

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class TEST entry
    class MODE,MOCK,DRV,MPSSE,UART,FIFO,LOOP,PINS,WIRE result
    class REC focus
```

!!! info "What the checks prove without a target board"
    The SPI and JTAG checks keep the data inside the chip, so they do not check the pins or a device.
    The GPIO check reads the real level of its own pins. The I2C check reads the real line levels, and an empty bus gives no address.

!!! warning "Before you connect a device"
    The FT2232H uses 3.3 V levels. I2C needs pull-up resistors; the weak ones inside the chip are enough only for open pins.

!!! info "Blog: FTDI and JTAG"
    | Post | Topic |
    | --- | --- |
    | [FTDI기반의 OpenOCD 설정 (FT2232)](https://ahyuo79.blogspot.com/2020/02/openocd-ftdi-jtag.html) | FT2232 MPSSE as a JTAG adapter with OpenOCD |
    | [ESP32 OpenOCD 와 GDB 사용](https://ahyuo79.blogspot.com/2021/04/esp32-openocd.html) | OpenOCD and GDB over JTAG |
    | [ESP32 OpenOCD 설정 과 VS Code 설정](https://ahyuo79.blogspot.com/2021/08/esp32-openocd-gdb-on-window.html) | OpenOCD debugging from VS Code on Windows |
    | [Raspberry-Pi3 관련프로젝트 및 OpenOCD 자료수집](https://ahyuo79.blogspot.com/2018/04/raspberry-pi3-test.html) | JTAG and OpenOCD references |

#### FTDI UART

<br/>

Each channel of the FT2232H is also a normal serial port (`COM` port) while MPSSE is off.

| Use | Wires | How |
| --- | --- | --- |
| **Check the adapter**, `CT-FTDI-016` | `BDBUS0` (TXD) to `BDBUS1` (RXD): pins 5 and 3 of the ESP-Prog Program header | 256 bytes at 9600, 115200, 460800, 921600, and 3000000 baud |
| Console of a target board | `BDBUS0` to board RX, `BDBUS1` to board TX, GND to GND | Serial terminal or `pyserial` on the `COM` port |

| Rule | Detail |
| --- | --- |
| Frame | 8 data bits, no parity, 1 stop bit |
| Level | 3.3 V. Never connect a real RS-232 port (up to ±15 V) |
| One program | Close the serial terminal before a check |
| One function | A channel is a UART or MPSSE (GPIO, SPI, I2C, JTAG), not both. Use channel A for JTAG and channel B for the console |
| Group | `CT-FTDI-*` leaves `CT-FTDI-016` out in `hil` mode, because it needs the wire |
| Operating system | `CT-FTDI-016` runs in `hil` mode on Windows only |

!!! warning "Remove the wire after the UART check"
    The GPIO check drives both `BDBUS0` and `BDBUS1`. With the wire, two outputs work against each other.

#### FTDI FIFO for FPGA and CPLD (Planned)

<br/>

!!! tip "Planned: parallel data link"
    Not implemented yet. This work starts when an FPGA or CPLD board is connected to the FT2232H, because the FIFO needs logic on the other side.
    The FT2232H can act as an 8-bit parallel FIFO between the PC and an FPGA or CPLD.
    It moves test vectors and captured data much faster than SPI or UART.

| Mode | Channels | Maximum rate | Needs |
| --- | --- | --- | --- |
| Asynchronous 245 FIFO | A and B | About 8 MB/s | FIFO mode in the adapter EEPROM |
| Synchronous 245 FIFO | A only; channel B cannot be used at the same time | About 40 MB/s, 60 MHz clock from the FT2232H | FIFO mode in the adapter EEPROM |

| Pins in synchronous mode | Role |
| --- | --- |
| `ADBUS0` to `7` | 8-bit data |
| `ACBUS0` RXF#, `ACBUS1` TXE# | Data available, space available |
| `ACBUS2` RD#, `ACBUS3` WR#, `ACBUS6` OE# | Driven by the FPGA |
| `ACBUS5` CLKOUT | 60 MHz clock to the FPGA |

| Possible check | FPGA or CPLD logic | Result |
| --- | --- | --- |
| Loopback | Returns every byte | Byte errors, throughput |
| Test pattern | Counter or PRBS generator | Lost and wrong bytes |
| Test vectors | Applies the inputs and returns the outputs | Function check of the logic |
| Capture | Samples internal signals | Waveform as an SVG capture |

!!! warning "The EEPROM change stays in the adapter"
    FIFO mode is a setting in the EEPROM of the adapter. Save the original contents before a change.
    While it is set, the channel no longer works as a UART.

!!! info "Program an FPGA or debug a CPU"
    The JTAG function reads and shifts data. Use [OpenOCD](https://openocd.org/doc/html/Debug-Adapter-Configuration.html) or
    [openFPGALoader](https://github.com/trabucayre/openFPGALoader) with the same adapter to load a bitstream or to debug.
    Only one program can use a channel at a time.

### Wireshark (Planned)

<br/>

!!! tip "Planned: Network and USB capture equipment"
    Not implemented yet. Wireshark is **capture equipment** for the **Network** and **USB** interfaces, not a replacement for them:
    the interface sends and receives DUT traffic, and the capture observes that traffic and turns it into `ct_result.statistics`.
    Python drives it through **tshark** (the Wireshark command line), so it also works on headless CI runners.
    Captures can come from **dumpcap** or **tcpdump**; tshark reads both.

!!! info "Blog: Wireshark, tcpdump, and USB"
    | Post | Topic |
    | --- | --- |
    | [Wireshark를 이용하여 Window에서 USB 분석](https://ahyuo79.blogspot.com/2016/04/wireshark-usb.html) | USB capture on Windows |
    | [Linux USB Host URB 분석](https://ahyuo79.blogspot.com/2014/11/usb-host-gadget-debug-2.html) | Linux USB URB and usbmon |
    | [TCPDUMP 사용법](https://ahyuo79.blogspot.com/2015/09/tcpdump.html) | tcpdump usage |
    | [Android 의 TCPDUMP 설치 및 Linux Tool 설치(bash)](https://ahyuo79.blogspot.com/2015/03/httpsearchme.html) | tcpdump on an embedded/Android device |
    | [Wireshark로 RTSP 와 H.264 분석](https://ahyuo79.blogspot.com/2016/12/wireshark-rtsp-h264.html) | Protocol analysis example |

| Capture mode | Source of packets | Use |
| --- | --- | --- |
| `mock` | Saved `.pcap`/`.pcapng` file, or packets generated with Scapy | Repeatable checks without a network or USB device |
| `hil` | Live capture with `dumpcap` or `tcpdump` on the bench Network interface, or USBPcap / usbmon on the USB bus | Real DUT traffic |

```mermaid
flowchart LR
    NET["**Network interface** <br/> DUT traffic"] --> CAP["Live capture <br/> dumpcap · tcpdump"]
    USB["**USB interface** <br/> DUT transfers"] --> UCAP["USB capture <br/> USBPcap · usbmon"]
    PCAP["Saved .pcapng <br/> mock"] --> TS
    CAP --> FILE["Capture file <br/> .pcap · .pcapng"]
    UCAP --> FILE
    FILE --> TS["tshark / pyshark <br/> display filter · statistics"]
    TS --> REC["**ct_result.statistics** <br/> PASS / FAIL"]
    FILE -.->|on failure| VIEW["Wireshark GUI <br/> manual review"]

    classDef entry fill:#e7f5ff,stroke:#1c7ed6,stroke-width:2px,color:#0b3d6e
    classDef result fill:#ebfbee,stroke:#2f9e44,stroke-width:2px,color:#1b4d2a
    classDef focus fill:#fff3bf,stroke:#f08c00,stroke-width:4px,color:#5f3d00,font-weight:bold
    class NET,USB entry
    class FILE,TS result
    class REC focus
```

#### What Wireshark can check

<br/>

| Check | How (tshark) | Example `ct_result.statistics` |
| --- | --- | --- |
| Packet and byte count | `tshark -r cap.pcapng -q -z io,stat,0` | `capture_packets`, `capture_bytes` |
| Only the DUT traffic | Capture filter `-f "host 192.168.0.10 and port 9000"` | — |
| Protocol fields | Display filter `-Y "udp.port == 9000"` and `-T fields -e frame.time_relative -e udp.length` | `payload_bytes` |
| Latency / round-trip time | `tcp.analysis.ack_rtt`, or request/response time deltas | `rtt_ms_max`, `rtt_ms_avg` |
| Retransmission and loss | `-Y "tcp.analysis.retransmission"`, `tcp.analysis.lost_segment` | `retransmissions`, `lost_segments` |
| Malformed or unexpected packets | `-Y "_ws.malformed or _ws.expert.severity >= warning"` | `malformed_packets`, `expert_warnings` |
| Conversations and throughput | `-z conv,tcp`, `-z conv,udp`, `-z io,stat,1` | `throughput_bps` |
| Protocol mix | `-z io,phs` (protocol hierarchy) | `protocols` |
| Decode custom ports | `-d udp.port==9000,<protocol>` | — |

These checks extend the current `CT-NETWORK-001` metrics (`bytes_transferred`, `packet_count`, `latency_ms`, `integrity_error`)
with an independent view of the same traffic.

#### tcpdump

<br/>

`tcpdump` is a command-line capture tool on Linux and macOS. It writes `.pcap` files that tshark and Wireshark read, so it can replace `dumpcap` for `hil` capture.
[Blog: TCPDUMP 사용법](https://ahyuo79.blogspot.com/2015/09/tcpdump.html) · [Blog: Android 의 TCPDUMP 설치](https://ahyuo79.blogspot.com/2015/03/httpsearchme.html)

| Use | Command | Why |
| --- | --- | --- |
| Capture DUT traffic on a Linux bench | `tcpdump -i eth0 -w cap.pcap host 192.168.0.10 and port 9000` | Often preinstalled; no Wireshark package needed |
| Capture on an embedded Linux DUT itself | `tcpdump -i eth0 -w /tmp/dut.pcap`, then copy the file back | Sees traffic from inside the device |
| Limit the capture | `-c 1000` (packets), `-G 30 -W 1` (seconds), `-s 0` (full packets) | Keeps evidence files small |
| Quick text check | `tcpdump -r cap.pcap -nn` | Readable without tshark |
| Capture Linux USB | `tcpdump -i usbmon1 -w usb.pcap` | Same usbmon source as Wireshark |

!!! note "Analysis stays in tshark"
    tcpdump captures and prints packets, but it has no protocol statistics like `-z io,stat` or `tcp.analysis.*`.
    Capture with tcpdump, then run the checks above with tshark on the `.pcap` file.

#### USB capture

<br/>

Wireshark also captures USB traffic. This adds an independent view to `CT-USB-001`, next to the Digilent measurement.
[Blog: Wireshark USB 분석 (Windows)](https://ahyuo79.blogspot.com/2016/04/wireshark-usb.html) · [Blog: Linux USB Host URB 분석](https://ahyuo79.blogspot.com/2014/11/usb-host-gadget-debug-2.html)

| OS | Capture source | Setup |
| --- | --- | --- |
| Windows | **USBPcap** (`USBPcap1`, `USBPcap2`, …) | Install USBPcap with Wireshark, then capture on the root hub the DUT is attached to |
| Linux | **usbmon** (`usbmon0` for all buses, `usbmon1` for bus 1, …) | `sudo modprobe usbmon`, then capture with dumpcap or tcpdump |

| Check | How (tshark) | Example `ct_result.statistics` |
| --- | --- | --- |
| Only the DUT device | `-Y "usb.device_address == 5"` | — |
| Transfers per endpoint | `-Y "usb.endpoint_address == 0x81"` with `-T fields -e usb.endpoint_address -e usb.data_len` | `usb_in_bytes`, `usb_out_bytes` |
| Transfer type | `usb.transfer_type` (control, bulk, interrupt, isochronous) | `bulk_transfers` |
| Errors and stalls | `-Y "usb.urb_status != 0"` (usbmon) or `usbpcap.status` / `usb.usbd_status` (USBPcap) | `usb_errors` |
| Payload check | `-T fields -e usb.capdata` compared with the bytes the test wrote | `usb_payload_match` |
| Enumeration | `-Y "usb.bDescriptorType"` for device and configuration descriptors | `usb_vid_pid` |

!!! warning "USB capture limits"
    USBPcap and usbmon capture on the **host** side, so they see what the host stack sends and receives, not electrical signals.
    Field names differ between USBPcap and usbmon; check each filter on a sample capture from the runner's OS.

#### Tools

<br/>

| Role | Tool | Reference |
| --- | --- | --- |
| Capture live traffic | `dumpcap` | [dumpcap](https://www.wireshark.org/docs/man-pages/dumpcap.html) |
| Capture on Linux, macOS, or the DUT | `tcpdump` | [tcpdump](https://www.tcpdump.org/manpages/tcpdump.1.html) |
| Capture USB on Windows | USBPcap | [USBPcap](https://desowin.org/usbpcap/) |
| Capture USB on Linux | usbmon | [usbmon](https://docs.kernel.org/usb/usbmon.html) · [Wireshark USB capture](https://wiki.wireshark.org/CaptureSetup/USB) |
| Read captures and compute statistics | `tshark` from Python `subprocess` | [tshark](https://www.wireshark.org/docs/man-pages/tshark.html) |
| Python wrapper for tshark | `pyshark` | [pyshark](https://github.com/KimiNewt/pyshark) |
| Generate or edit packets for `mock` | `scapy` | [Scapy](https://scapy.net/) |
| Filter syntax | Display filter reference | [Display filters](https://www.wireshark.org/docs/dfref/) |
| Windows capture driver | Npcap | [Npcap](https://npcap.com/) |

!!! warning "Capture permissions"
    Live capture needs privileges: Npcap or USBPcap on Windows; on Linux, membership in the `wireshark` group (or `cap_net_raw` on `dumpcap`),
    `sudo` for tcpdump, and read access to `/dev/usbmon*` for USB.
    Run `hil` capture only on a self-hosted runner whose network interface or USB port reaches the DUT.

!!! info "Works on headless runners"
    Unlike GTKWave, tshark needs no display. `mock` checks on saved captures can run on GitHub-hosted runners;
    keep the `.pcapng` file as evidence and open it in the Wireshark GUI only for manual review.

Planned layout, matching the [Equipment Extension](../pytest_framework.md#equipment-extension) plan:

```text
test_programs/pytest/
├── test_equipments/wireshark/
│   ├── mock/      # Replay .pcap/.pcapng or Scapy packets, then run tshark statistics
│   └── hil/       # dumpcap or tcpdump on Network; USBPcap or usbmon on USB
├── fixtures/fixture_006_network_wireshark.py
└── test_cases/test_fixture_006_network_capture.py
```

## Physical bench equipment

<br/>

In the tiered pipeline, `HardwareBench` connects to the configured instruments and collects measurements.
`test_programs/pytest/hil_bench.py` checks each required value against the configured range.

| Profile field | Data or control |
| --- | --- |
| `power` | VISA/SCPI power control ([PyVISA](https://pyvisa.readthedocs.io/en/stable/introduction/resources.html)) |
| `visa` | SCPI query result `visa.<name>` ([PyVISA](https://pyvisa.readthedocs.io/en/stable/introduction/resources.html)) |
| `dwf` | Digital output and input `dwf.input_bits` through the [WaveForms SDK](https://digilent.com/reference/_media/waveforms_sdk_reference_manual.pdf) |
| `saleae` | Edge count and period from [Logic 2](https://docs.saleae.com/automation/guides/getting-started) captures, with optional analog range and decoded row count |
| `limits` | Inclusive `[minimum, maximum]` bounds for each reading. Missing required values fail the test. |

!!! warning "Physical runner requirements"
    A physical runner needs the VISA backend, WaveForms SDK, or Logic 2 automation server appropriate to the installed instruments.
    The local bench profile defines the instruments and measurement limits.

[Configuration](../developer-guide/configuration.md) · [Mock / QEMU / HIL](../architecture/mock-qemu-hil.md)
