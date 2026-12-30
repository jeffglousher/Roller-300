# Roller 300 · E04 Rev G power board

**Working design for review. Hold fabrication and power-up.** This is the successor to [Rev F](../rev-f/README.md). It keeps the 86 × 56 mm four-layer board, all 49 connector pin assignments and positions, four mounts and top-side factory assembly. The changes affect current calibration, Pi compensation, fault recovery, RUN signaling and manufacturing details. No hardware or vehicle software has been changed.

[Cost and audit](../review-f/README.md) · [Annotated top view and price](../review-f/cost.html) · [Load study](review.html) · [KiCad project](Power.kicad_pro) · [Schematic PDF](Power.pdf) · [Schematic](Power.kicad_sch) · [PCB](Power.kicad_pcb) · [KiCad render](top.png) · [BOM](bom.csv) · [Placement](placement.csv) · [Pins](pins.csv)

## One input, three branches

| Connection | Purpose and constraint |
|---|---|
| A110B C1 → 5 A e-marked lead → J2 | U5 requests 14 V, 5 A PPS. F5, Q1 and U1 precede BUS_ALL. Verify the actual negotiated contract and reject unsupported sources. A PPS indication alone is insufficient. Do not apply a fixed 20 V input. |
| J9 → external programming fixture | U5 service I²C. The fixture must supply the pull-ups to a compatible 3.3 V domain with common ground. Verify pin order, power sequencing and absence of injection before connecting. No NVM image has been qualified. |
| U3 channel 1 → F1 → J1 | Pixracer POWER, 6-pin GH. Pins 1/2 supply, 3 current, 4 voltage, 5/6 ground. Keep the 0.75 A branch allocation. |
| U3 channel 2 → U6 → J3 | Power-only USB-A to Pi Zero 2 W PWR IN with the shortest qualified removable lead. Pi feeds the R09 carrier and its thermal camera path. The 2.5 A branch allocation includes reserve. Check the [load and cable sensitivity](pi-window.csv). |
| BUS_ALL → J4 → DR_IN → U4/L3 | External latching drive cutoff with **two positive wires**. Keep reachable. Use a DC-rated device and reconnect only with input de-energized. |
| J7/J8 → J5/J6 | Left and right controller PWM pass through to pin 1. U11/U12 feed pin 2 independently. Pin 3 is ground. No center supply on controller inputs. Verify PWM cannot power an unpowered servo. |
| Dedicated controller GPIO → J10 | Pin 1 RUN, 3 return, center unused. Boot low. Qualify on each controller. Never use a servo PWM waveform here. |

### Controller configuration change

U1 is now [INA250A2](https://www.ti.com/lit/ds/symlink/ina250.pdf). Its 500 mV/A output is divided by two. J1 pin 3 ideally reads 1.250 V at 5 A. Pin 4 reads 1.363 V at 14 V. Start with **`BATT_AMP_PERVLT = 4.00`** and **`BATT_VOLT_MULT = 10.27273`**. The former 10 A/V setting would over-report current by 2.5×. Verify zero, gain, reference and ground shift against a meter on each unit. Voltage/current ADC selections are [2/3 on the original](https://github.com/ArduPilot/ardupilot/blob/master/libraries/AP_HAL_ChibiOS/hwdef/Pixracer/hwdef.dat) and [14/15 on the M10064C Pro](https://github.com/ArduPilot/ardupilot/blob/master/libraries/AP_HAL_ChibiOS/hwdef/mRoPixracerPro/hwdef.dat). Confirm the exact firmware target. These readings describe the regulated bus downstream of the bank. They cannot resolve individual wheels, pack state of charge or dock charging.

### Power and stall behavior

Keep the [Rev F operating mix](../rev-f/README.md) and the 1.25 current factor for [normal estimates](loads.csv). The Pro case averages 16.2 W, rises to 21.0 W with margin and reaches 35.7 W on a factored hard pull. [Jam calculations](scenarios.csv) use full controller allocations. With **3 A assumed per stalled wheel**, two jams demand about 59 W at the source. U4 and the 3 A servo contacts have zero current reserve in this case. The servo maker does not specify stall current. No sustained jam operation is intended.

- Two TPS259474L devices monitor separate branches. The nominal threshold is 2.03 A. The modeled uninterrupted post-start overload delay is 84 ms, with a 41–174 ms sensitivity range. Startup, fast shorts and pulsed loads behave differently. Only 48 mA separates the modeled low threshold from a factored hard pull. See [screens](screen.json) and [logic cases](fault-sequences.csv).
- A detected fault clears U7 and removes both drive enables. U13 conditions RUN. U9 supervises the controller rail. A maintained high cannot deliberately re-arm a cleared latch. The hardware cannot prove human intent or detect a frozen controller that keeps RUN high. Retain the physical cutoff.
- In the [offline policy](guard.py), command neutral, hold RUN low for at least 200 ms, require a full second of healthy conditions and a new deliberate arm after clearing the obstruction. No automatic retry. Require wheel data younger than 150 ms. Count commanded time without a qualified wheel edge separately for each wheel, even across neutral gaps. At 24 marks/rev and 15 rpm minimum, three periods equal 500 ms. In a 40 ms drive / 20 ms idle test, [RUN fell after 740 ms](guard.json). That is a model result. Motion, unloading and braking time have not been measured.
- R09 J5/J6 are empty optical sensor provisions. The Pi would report edges via the existing telemetry connection. Pixracer owns RUN. Sensors, controller logic, stale-data handling and dock inhibition remain to be implemented and tested. A controller task failure still needs independent containment.

## Verification and next work

[ERC](erc.rpt) · [DRC and parity](drc.rpt) · [Verification manifest](audit.json) · [Release conditions](../review-f/README.md#release-conditions). KiCad 10 native checks pass on this draft. The render uses envelope models for some parts, including U3, U4, J3 and U11/U12. Use the pad drawings for assembly review and the exact connector and plug geometry for clearance.

From this directory, KiCad 10 Python with `-B build.py verify` checks the saved design. `-B build.py render` rebuilds the native files from the Python sources and refreshes the image. Preserve independent edits first. The next layout pass should address the source protection and CC routing before commissioning, then repeat both reviews. No fabrication, external uploads, programming or powered tests are authorized by this record.
