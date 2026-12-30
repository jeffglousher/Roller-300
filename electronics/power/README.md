# Roller 300 · Battery monitor draft A

**Historical circuit.** Use [E04 Rev G](rev-g/README.md#controller-configuration-change) for the current board. Its INA250A2 circuit starts at 4.00 A/V. Applying the older 10 A/V below to G would overstate current by 2.5×. This measures the bank output bus and cannot indicate remaining cell charge.

[KiCad project](Monitor.kicad_pro) · [Schematic PDF](Monitor.pdf) · [Signal calculator](review.html) · [Parts list](bom.csv) · [Electrical checks](checks.json) · [Vehicle wiring](../hub-r09/power-trace.html)

**The [E04 revision C power PCB](board/README.md) now integrates this circuit.** Its [full schematic](board/Power.pdf), [routed board](board/Power.kicad_pcb) and [assembly cost](board/cost.csv) supersede this sheet for vehicle layout and pricing. Keep this sheet for the measurement circuit and calibration record. Use the same [six-wire POWER cable](../hub-r09/cables.md#two-six-pin-plugs-with-different-jobs) on both builds. No second module, harness, firmware service or R09 copper changes. The factory fits 15 additional surface-mount components across five part numbers. J1 is the planned POWER header. X1 is a drawing boundary with no physical part. All references here are local to this sheet.

**Status** · Editable circuit draft. See the full board for input protection, converters and the external cutoff connection. The check results are analytical. Keep fabrication and connection on hold pending the checks below.

## What the measurements mean

Place U1 after the pack fuse, main disconnect and input protection. Feed every regulator from BUS_ALL, downstream of U1. This captures total discharge into the Pi, carrier, controller and both wheels, including conversion loss. With the drive cut, the electronics still draw current. Upstream protection consumption is excluded. Voltage is the battery bus available to the converters, slightly below cell-stack voltage under load. There is no individual cell, wheel, charge-current or state-of-charge measurement.

| POWER | Source on this sheet | Destination on both controllers |
|---|---|---|
| 1 and 2 | FC_5V3 | Both regulated supply contacts |
| 3 | U1 → R1/R2 → U2 channel 1 → R8 | Total discharge current, nominal 100 mV/A |
| 4 | BUS_ALL → R3–R6 → U2 channel 2 → R9 | Voltage, nominal 97.35 mV/V |
| 5 and 6 | GND | Both power returns and analog reference |

Use the common 0–3.3 V measurement range on the [original Pixracer](https://ardupilot.org/rover/docs/common-pixracer-overview.html) and [Pro](https://ardupilot.org/rover/docs/common-pixracer-pro.html). The POWER and TELEM2 cables must remain physically separated. Verify pin 1 and every conductor before mating.

## Five added part numbers

- **U1** · [INA250A1](https://www.ti.com/lit/ds/symlink/ina250.pdf) integrates the high-side shunt and 200 mV/A amplifier. All three IN+ and all three IN− pins carry load. Join 13–12 and 4–5 locally. Keep the heavy copper off these Kelvin connections. REF goes to ground. Near zero, offset and output swing limit accuracy. Establish the usable lower bound on each build.
- **U2** · [TMUX2821](https://www.ti.com/lit/ds/symlink/tmux2821.pdf) opens both paths at zero supply. Power it and U1 from protected FC_5V3. Connect both selects to the actual controller converter's open-drain power-good pin. R7 supplies the only pull-up. An unconnected PG wire would enable sensing. Check that net on the parent. Ground pad 9. Check the tentative DFN land pattern against TI DSG0008A and the assembler's stencil rules.
- **Two resistor values** · 5.1 kΩ for R1–R4 and R7, 2.2 kΩ for R5, R6, R8 and R9. R1/R2 halve the current signal. R3 and R4 add in series above R5 and R6 in parallel. Splitting both arms bounds a single open or short in this voltage divider. R8 and R9 limit injection into the receiver. They cannot guarantee safe partial power.
- **One capacitor value** · 100 nF X7R, already used on R09. C1 and C2 filter upstream of the switch. C3 and C4 sit at the supply pins of U1 and U2. Keep analog returns by the controller connector, away from servo and converter switching currents.

## Rover settings

These are review values for the first battery monitor. Confirm the installed board target and version, back up the parameters and qualify the analog source before any separately authorized configuration. The linked definitions are pinned to the [project's Rover baseline](../control.md#original-controller-candidate).

| Parameter | [Pixracer](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_HAL_ChibiOS/hwdef/Pixracer/hwdef.dat#L180-L183) | [mRo Pixracer Pro M10064C](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_HAL_ChibiOS/hwdef/mRoPixracerPro/hwdef.dat#L223-L226) |
|---|---:|---:|
| BATT_MONITOR | 4 | 4 |
| BATT_VOLT_PIN | 2 | 14 |
| BATT_CURR_PIN | 3 | 15 |
| BATT_VOLT_MULT | 10.27273 | 10.27273 |
| BATT_AMP_PERVLT | 10.000 | 10.000 |
| BATT_VLT_OFFSET, BATT_AMP_OFFSET | Start at 0 V | Start at 0 V |

The [monitor selection](https://ardupilot.org/rover/docs/parameters.html#batt-monitor-battery-monitoring) requires a reboot after changing it. The pin parameters identify internal ADC channels. Keep the wire positions fixed. Both firmware definitions default to 10.1 and 17.0 for scaling. Those defaults would overstate the ideal current by 70%.

**Calibration** · [Rover subtracts the offset before scaling](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_BattMonitor/AP_BattMonitor_Analog.cpp#L145-L160). For each channel, record two steady ADC voltages x and corresponding reference readings y. Use a calibrated meter at BUS_ALL and a current reference in the same series path. Fit scale = (y2 − y1) / (x2 − x1) and offset = x1 − y1 / scale. If using displayed readings, recover x from the old scale and offset first. Use two nonzero discharge currents above the low-end dead band. A parked robot still powers both computers. Verify extra points including idle and repeat under hot load.

**Telemetry** · Use [MAVLink BATTERY_STATUS](https://mavlink.io/en/messages/common.html#BATTERY_STATUS) for the selected pack on T2 → Pi. For aggregate reporting, voltages[0] gives mV and current_battery gives centiamps. Reject 65535 for voltage, −1 for current, stale frames and the wrong battery ID. Physical Robot Studio transport is still pending. Preserve the independent pack protection and physical drive cutoff. Open analog leads can give plausible values.

## Before release

1. **Qualify the input path.** Check the exact pack, usable range, fusing, surge limits and combined sustained and peak loads. U1 is in the entire load path. TI specifies 15 A continuous under stated conditions with thermal derating. At 10 A the typical 4.5 mΩ package path drops 45 mV and dissipates 0.45 W, including the shunt. These values do not establish a vehicle current rating.
2. **Verify range and power transitions.** At 12.6 V on BUS_ALL and 5 A the unloaded outputs are 1.227 V on pin 4 and 0.500 V on pin 3. The [calculation](checks.json) checks a hypothetical 16 V bus and 1% resistors. It bounds pin 4 at 2.886 V for one R3–R6 open or short and pin 3 at 2.778 V with intact R1/R2 and 5.5 V at U1 OUT. This excludes current-divider faults, transient overshoot and broken grounds. The [candidate regulator's PG](https://www.ti.com/lit/ds/symlink/tps54394.pdf) has a wide tolerance. It cannot detect a broken power lead or prove the Pixracer ADC is ready. Verify startup, loss, brownout, unplugged receiver, switch leakage and backfeed against each receiver's limits on an isolated fixture first. No hot plugging.
3. **Check measurement accuracy.** Source resistances are about 4.75 kΩ for current and 3.19 kΩ for voltage. Verify ADC acquisition and loading with each installed cable. Just 10 mV of return shift changes the inferred readings by about 0.10 A and 0.103 V. Verify the full [acceptance register](../hub-r09/power-tests.csv), including P14–P16, before using low-voltage actions. Leave pack capacity and failsafe thresholds unassigned pending pack identification.

Run `python -B check.py` with KiCad 10 on PATH or pass `--cli` and its path. The script checks ERC, regenerated connectivity and BOM values against this sheet. Use `--write` to refresh the calculation record after reviewing changes. Replot the PDF separately. The next design step is to merge the five X1 nets into the parent schematic once the protected input, controller PG and measured load envelope are known.
