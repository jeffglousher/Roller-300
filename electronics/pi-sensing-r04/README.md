# Roller 300 · Pi instruments R04

**Unpowered design option · 27 December 2026.** The Pi reads three sensors soldered onto this PCB. The original Pixracer still runs the vehicle. This alternative to [R03](../pi-carrier/README.md) uses the same 65 × 21 mm outline, two P08 support axes, four connectors and cable pinouts. Fit one carrier at a time.

[Open KiCad](RollerPi.kicad_pro) · [PCB](RollerPi.kicad_pcb) · [Schematic](RollerPi.kicad_sch) · [Zoomable plot](RollerPi.svg) · [Populated STEP](RollerPi.step) · [131 contacts](pin-map.csv) · [Parts list](bom.csv) · [Limo trials](fit.json)

![Front of R04. Voltage and current on the left, acceleration in the middle and humidity and temperature at the right edge.](top.png)

[Explore the sensor positions](review.html)

## What the Pi can learn locally

| Location | Part and seven-bit address | Useful observation | Limits |
|---|---|---|---|
| Left, V / A | U5 [INA219AIDCNR](https://www.ti.com/lit/ds/symlink/ina219.pdf), 0x41. R4 senses the input to both head regulators. | Did the sensor supply sag or the combined current change as ranging started? | One reading for both heads. Pi, USB camera, logic, pack and servo currents bypass R4. |
| Centre, ACC | U6 [LIS2DW12TR](https://www.st.com/resource/en/datasheet/lis2dw12.pdf), 0x19 | Does the Pi cassette see a shock or vibration when the wheels turn or an image blurs? | Three-axis acceleration at the carrier. The FC already senses motion. Keep U6 for local comparisons only. It cannot establish wheel speed, gyro rate or camera pose. |
| Right edge, RH / T | U4 [HDC2080DMBR](https://www.ti.com/lit/ds/symlink/hdc2080.pdf), 0x40 | Is the enclosed electronics bay getting warmer or more humid? | Heat from the Pi and regulators biases the reading. Use a trend and compare to a reference. No water detection, external ambient claim or thermal image. |

**What changes for assembly.** Add three ICs, four capacitors and a shunt. The fully populated board has 22 surface-mount parts and one through-hole socket, up from 15 parts total. No additional cable, crimp, breakout, screw or Pi signal pin. Have the assembly house fit the small leadless parts. If Pixracer motion telemetry already answers the vibration question, omit U6, C8 and C9 as a group. The layout then needs only five extra placements over R03. Keep R4 fitted on either R04 build.

## Interfaces and boundaries

1. J1 plugs underneath onto the owned Pi Zero 2 W. Align pin 1 toward the microSD end. The Pi receives regulated 5 V at **PWR IN**. Header pins 2/4 supply R4 and pin 17 powers U3–U6 at 3.3 V. GPIO2/3 on pins 3/5 carry I²C. GPIO17 on pin 11 resets only the bus switch. The existing Pi pull-ups serve the upstream bus.
2. J4 uses a single straight 1:1 GH6 lead to [Pixracer TELEM2](https://ardupilot.org/rover/docs/common-pixracer-overview.html), mapped to [SERIAL2](https://ardupilot.org/rover/docs/common-pixracer-serial-names.html). Pin 2 FC TX → Pi pin 10 RX. Pin 3 FC RX ← Pi pin 8 TX. Pin 6 is common ground. 3.3 V UART. No hardware flow control. Pads 1/4/5 are isolated. **Cable pin 1 can be live at 5 V.** Check straight continuity, keying and both power orders before connecting. Keep FC POWER, fuse, physical drive cutoff, BEC and OUT1/2 separate.
3. J2 and J3 each use a preterminated SH4 cable with GND, 3.3 V, SDA and SCL in that order. Begin with one forward [8×8 module](https://www.adafruit.com/product/6574). The Pi board faces the roof. The depth head needs a forward sightline, the [TOPDON](../thermal.md) needs its own thermal opening and USB OTG host, and any future wheel sensors need wheel-side targets. Preserve access to the CSI latch, SD and both USB sockets. Do not bridge the separate J2/J3 supplies.
4. Robot Studio remains the selected UI and currently simulates. In the proposed [live path](../control.md), the Pi passes authenticated fresh operator intent to Rover using MAVLink 2 and returns FC state over Wi-Fi. The Pi timestamps and publishes its own readings separately, including units, sample age, validity and gaps. Keep raw sensor streams off TELEM2. The Pixracer retains custom controls, arming, mixing, limits, command expiry and stop behavior. No new firmware or operator UI installed.

## Electrical and software checks before use

* **Supply measurement.** SYS_5V → R4 (0.100 Ω, 1%, 250 mW) → OPT_5V → U1 and U2 → separate V3A/V3B. U5 senses IN+ and IN− at the two R4 pads. The bus register reads the downstream node. Estimate the upstream voltage by adding the signed shunt drop. For the provisional 0.4 A two-head load, expect 40 mV drop and 16 mW at R4. Use ±160 mV or wider as an initial measurement range. Check zero offset, polarity, actually fitted resistance and a known load. This sampled monitor cannot catch every brownout. It provides no overcurrent protection. Check shunt pulse rating, fault clearing and LDO temperatures independently.
* **Logic budget.** U5 lists 1 mA maximum quiescent. TI gives U4 up to 890 µA in RH conversion at the stated 1.8 V test condition. U6 lists 90 µA typical in high performance at its test point. Use a provisional 5 mA allowance for the three new devices with heater off, plus pull-ups, U3 and inrush. Measure at 3.3 V. Keep the U4 heater disabled (TI lists 90 mA at 3.3 V). Retain the [whole-branch power checks](../installation.md) including simultaneous Wi-Fi, USB and both heads. Check backfeed before programming with J4 and drive power disconnected.
* **Addressing.** U4 ADDR low, U5 A1 low and A0 high, U6 CS and SA0 high. The chips remain accessible with both switch ports disconnected. Run U3 at 0x70, selecting none, A or B with 0x00, 0x01 or 0x02. Never enable both matching 0x29 devices together. Verify pull-ups and rise time up to 400 kHz with the real leads.
* **Proposed first observations.** Use a single coordinated bus owner. Check U4 device ID 0x07D0 and U6 WHO_AM_I 0x44. Check U5 configuration and readings against an external meter. Start enclosure samples at 1 Hz, supply trend at 10 Hz and acceleration at 100 Hz with FIFO polling. These are test targets. Check for FIFO overrun during range firmware upload and USB capture. Record gaps. Compare FC data only after aligning axes and time. Check [Linux HDC20xx](https://github.com/torvalds/linux/blob/master/drivers/iio/humidity/hdc2010.c), [ina2xx](https://docs.kernel.org/hwmon/ina2xx.html) and [ST’s register driver](https://github.com/STMicroelectronics/lis2dw12-pid) against the installed Pi image. Avoid a kernel driver and user process owning the same device.
* **Fault isolation.** A faulty downstream branch can be disconnected by resetting U3. An upstream chip holding SDA low can affect every range and local reading. Apply deadlines, invalidate stale data and report the fault. Keep control transport independently scheduled. No sensor event renews a drive command. For persistent upstream faults isolate drive energy and recover the companion separately. This board has no sensor power switches.

## Packaging and validation

[Native ERC](erc.rpt) and [DRC](drc.rpt) pass with schematic parity. Two-layer board, 1.6 mm nominal. U5 and U6 use **0.15 mm local pad clearance** for fine pitch. Default clearance remains 0.20 mm. Confirm fabrication capability, mask webs, LGA land/stencil and solder inspection. Check C9 ceramic effective capacitance and supply behavior against ST's aluminum bulk example. U4 has a floating exposed pad and local plane keepouts. Leave the top vent clear of plugs, coating and residue. No thermal slots in this trial. Check temperature offset with the Pi running.

The [isolated Limo check](fit.py) used the R04 KiCad STEP and the retained P08 reference and S31 hood. With the assumed stack, the assembly clears the hood by 21.25 mm. The 18 mm plug envelopes leave 7.26 mm. The five deliberately retained interferences in 26 pairs matter for assembly.

* The full Pi box includes the GPIO mating space. The separate header strip and body gauges clear. Actual socket engagement and support height remain open.
* A 24 mm GH lead envelope has only 1.34 mm margin. Raising that stack by 2 mm intersects the hood. A 2 × 2 mm air column above U4 clears the proposed GH envelope by only 0.40 mm. Route the cable away from U4 and check airflow.
* The two SH lead volumes extending all the way to the PCB overlap U5 and U6 respectively. When the wider lead envelope starts 2 mm above the board they clear by 0.55 and 1.20 mm. Check real [SH](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) and [GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) parts, boot flare, pull access and strain relief.
* The trial forward sightline still intersects the solid hood. Prove coverage on a removable open fixture before approving a change to P03.

**Repeat from the project root** with `py -B electronics/pi-sensing-r04/verify.py --kicad`. This checks the original 54 connector contacts, all R04 nets, address straps, BOM, source hashes and retained trial outcomes. To remeasure the current STEP use `py -B electronics/pi-sensing-r04/fit.py electronics/pi-sensing-r04/RollerPi.step` with the installed native helper. The KiCad export origin is `100x70mm`.

**Decision pending.** Retain local acceleration if cassette vibration matters. Verify stack and mated leads, 3.3 V behavior, the forward opening and USB host capture before releasing the design. No hardware test, purchase, fabrication or mechanical change is authorized by this study.
