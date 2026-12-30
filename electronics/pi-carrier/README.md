# Roller 300 · Pi sensor carrier R03

**Design review · 27 December 2026 · Unpowered.** For the owned USB thermal camera, use the original Pixracer and a Pi Zero 2 W. Plug one assembled carrier onto the Pi and fit **one forward depth head** first. Keep a second socket available until wheel-edge tests settle coverage. This is an editable PCB prototype. Purchasing, fabrication, chassis changes, programming and energized testing remain on hold.

[KiCad 10 project](RollerPi.kicad_pro) · [PCB](RollerPi.kicad_pcb) · [Schematic](RollerPi.kicad_sch) · [Schematic plot](RollerPi.svg) · [Underside](bottom.png) · [Populated STEP](RollerPi.step) · [All pins](pin-map.csv) · [BOM](bom.csv)

[Flip the board and check wheel-edge coverage](review.html)

![KiCad render of the carrier showing two range ports and the Pixracer serial port](top.png)

## What assembly becomes

| Item | Four bare TOF400C heads in the earlier proposal | R03 with one head |
|---|---|---|
| Forward optics | Four modules to terminate, align and secure | One plug-in 8×8 depth module on one adjustable mount |
| Head leads | Four branches and up to 16 wire-to-pad terminations for four-wire I²C | One preterminated four-way cable including power |
| Sensor distribution | Separate switch board, supply branch and wiring split | Switch and two local regulators on the carrier |
| Pi connection | Hand-built GPIO breakout with separate serial and range legs | Underside 40-pin female socket and one straight six-way serial cable |

These counts cover **range and serial only**. The Pi power lead, thermal USB chain, Pixracer POWER, drive cutoff, two protected servo feeds and controls remain. Have the assembler fit the 14 surface-mount parts and solder J1 underneath. Otherwise the 40 through-hole joints are a bench assembly step. The board carries no servo current. Mount the Pixracer separately to retain its supports, alignment and service access. No Sense board, separate ESP radio, duplicate IMU, battery divider or new user interface in this version.

A single USB-free I²C breakout connected directly to a Pi loom would suffice for a one-head bench test. A dedicated single-head PCB could omit U2, U3, J3, R1–R3 and C3–C5, leaving six parts after rerouting. R03 keeps all 15 to allow another head with the same address without modifying the loom. Omitting U3 on this artwork would disconnect the sensor. Placing the optical chip on the Pi board itself would point it up under the hood. A second custom front PCB saves no cables over a ready-made head.

## What to keep and what is missing

* **Keep** the [recorded hardware](../inventory.csv). Save the four bare sensors for experiments. The owned TOPDON TC002C Duo still needs [Linux and USB qualification](../thermal.md). Use the [Sense design](../carrier.md) instead if prioritizing its integrated visible camera. Those posts are shared.
* **Proposed new items** are one assembled [R03 board](bom.csv), one [Adafruit 6574 VL53L7CX](https://www.adafruit.com/product/6574) breakout (listed at US$19.95 when checked), one adjustable mount and two measured stack spacers with compatible M2.5 hardware. The breakout price excludes the carrier, cables, mounting and assembly. A second head and lead are conditional. No thermal or visible camera purchase proposed.
* **Check cable stock first.** One straight JST GH six-way female cable, GHR-06V-S at both ends. One SH four-way STEMMA QT lead per head, SHR-04V-S at both ends. [Adafruit 4210](https://www.adafruit.com/product/4210) is a 100 mm example. Check the actual bend and withdrawal path before specifying length. Do not assume a telemetry cable is straight or use wire colour as proof.
* **Vehicle gaps persist.** Only one matching INJS035-360 is recorded. Confirm the second drive, actual 3S pack, E04 regulators, monitor, protection, interlock, leads and boots. Retain the [power and drive review](../installation.md). The separate [inline trial](../../work/DS12-6007-inline-2026-12-05/REPORT.md) does not establish a drive installation in the current belt chassis.

## Connector-to-connector schedule

R03 replaces **L04 and L07** of the [earlier Pi loom](../wiring.csv). Remove C_GPIO10, C_I2C4, JP1, the external range power feed and split. The pin numbers are electrical designations. Verify mating orientation with power isolated.

| Carrier end | Other end | Connection |
|---|---|---|
| J1 underside | [Pi Zero 2 W header](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio) | 2 and 4 **draw** 5 V from the Pi. Pin 17 feeds switch logic at 3.3 V. Grounds 6, 9, 14, 20, 25, 30, 34 and 39. Pins 3/5 SDA1/SCL1 and 11 GPIO17 active-low switch reset. No ID EEPROM. |
| J4.1…6 | [Pixracer TELEM2](https://ardupilot.org/rover/docs/common-pixracer-overview.html) 1…6 straight | 2 FC TX → J1.10 Pi RX, 3 FC RX ← J1.8 Pi TX, 6 common ground. Pins 1/4/5 terminate on isolated pads. **Pin 1 can carry live +5 V.** No flow control. Key and label against POWER and GPS. |
| J2 → head A, J3 → optional head B | Either QT socket on the respective breakout | 1 GND, 2 local 3.3 V, 3 SDA, 4 SCL. One dedicated lead per head. Never bridge the heads with another cable or tie the rails together. No hot plugging. |
| Pi PWR IN and OTG | Separate protected Pi regulator and TOPDON respectively | Keep the data port free for a verified USB host lead. Leave CSI unused and its latch serviceable. |
| Pixracer POWER, OUT1/2 | Independent regulated POWER and two L05 signal/return paths | Motor supply goes through the drive cutoff and BEC to the JR power leads. No power sourced from TELEM2 or the carrier. Verify direction, neutral, signal thresholds and real connector order before motion. |

The [vendor Rev B CAD](https://github.com/adafruit/Adafruit-VL53L7CX-Time-of-Flight-PCB/blob/main/Adafruit%20VL53L7CX%20rev%20B.brd) has CONN3 and CONN4 ordered GND, VCC, SDA, SCL. Outline 25.40 × 17.78 mm, four mounting centres on 20.32 × 12.70 mm spacing. From the lower left, X1 package origin is (12.70, 10.795) mm and connector centres are (3.175, 8.89) and (22.225, 8.89). Allow a lateral plug exit. Confirm actual optical centres and mounting bores before designing the bracket. Board XML SHA-256 `74c518143ef990b078f5b5067fec5650935575cd21e55c17f1ac6ab25885cb8f`.

## Power, software and faults

* The [Zero 2 W brief](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf) gives 5 V DC, 2.5 A. Use that as the starting **whole branch** allowance. Count the Pi, Wi-Fi, OTG camera, carrier and heads together. Verify the Pi header path, cable drop, ripple, simultaneous cold start and available E04 output before accepting it. Pixracer POWER remains 5–5.5 V and the INJS035-360 range is 4.8–6.0 V. Their required peak currents remain unknown.
* [ST Table 14](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf) gives active maxima of 50 and 80 mA plus 10 mA peak allowance each. Screen the IC at 150 mA. Provisionally allow **200 mA per complete head**, 400 mA for two, plus logic and regulator overhead. Measure the actual breakout. Check VIN at the far end, its onboard AP2127 regulator and sensor rails during upload and ranging. No direct load on Pi 3.3 V except U3, its reset and bus bias.
* Each [AP2112K](https://www.diodes.com/assets/Datasheets/AP2112.pdf) is enabled by the common 5 V input. A continuous 200 mA would dissipate (5 − 3.3) × 0.2 = **0.34 W per regulator**. The datasheet SOT25 example of 184 °C/W implies ~63 °C rise at that load. Do not assign the nominal 600 mA rating to a port. Verify enclosure temperature, copper, transient response, effective capacitance and short behavior. A shared upstream dip can still reboot both heads and the Pi. No individual power switching or galvanic isolation.
* Pi → [TCA9543A](https://www.ti.com/lit/ds/symlink/tca9543a.pdf) at seven-bit 0x70. One bus owner. Select A with 0x01, B with 0x02 and neither with 0x00. Never select both 0x29 devices. R1/R2 bias unused interrupt inputs. R3 pulls RESET high. Use GPIO17 low or released. Retain the Pi pull-ups and [breakout 10 kΩ pull-ups](https://learn.adafruit.com/adafruit-vl53l7cx-time-of-flight-distance-8x8-pixel-camera?view=all). Measure rise time and bus capacitance with real leads. Stay within 400 kHz. Check 3.3 V sequencing and backfeed, including one board off and both USB programming paths.
* Evaluate [ST's Linux driver](https://www.st.com/en/embedded-software/stsw-img038.html) in userspace. ST cites a Pi 3. Zero 2 W compatibility and simultaneous USB capture remain open. Select one channel through its entire firmware upload and each complete transaction. Expect seconds at startup. Poll with a deadline. On timeout drop old data, reset the switch to isolate the bus, retry once and mark a failed head unavailable. Resetting U3 does not power-cycle a head. Verify true cold recovery. Serializing bus reads does not stagger laser emissions. Test optical crosstalk separately.
* Reuse the [Studio control contract](../control.md). Studio presently simulates. A future authenticated live path sends fresh operator intent via Pi Wi-Fi and MAVLink 2 on TELEM2. The **Pixracer** owns custom motion logic, arming, mixing, expiry and stopping. Return FC attitude, faults and calibrated pack data when fitted. The Pi supplies independently timestamped thermal previews and depth grids with head ID, valid zones, range in mm, status and age. Never treat missing data as clear space or let a camera callback renew intent. Keep imagery off the UART. Enforce a stop and deliberate rearm on loss of control or required operator view. Range is advisory until coverage and stopping tests pass.
* Keep the independent physical drive cut. For service, isolate all power, separate J4 and actuator power before programming, and preserve known-good FC firmware, parameters and a recoverable Pi card image. Retain direct FC USB and Pi microSD access. The carrier has no MCU or field firmware of its own.

## The two fit decisions

**1 · Vertical stack.** A two-layer 65 × 21 × 1.6 mm board follows the header edge of the [65 × 30 mm Pi](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf). R3 corners. H1/H2 are 2.7 mm NPTH centred 3.5 mm from their adjacent edges, 58 mm apart. J1 pin 1 is (8.37, 4.77) from the top-left in board view. Align pin 1 at the SD end, keep both screws loose until all posts engage, reject offset or reversed seating. Use the two existing header-side support axes on P08. Verify standoffs against the seated socket before tightening. The other two Pi screw positions remain accessible in plan.

The [Limo report](fit.json) places the actual KiCad STEP at PCB underside Z171.25, top Z172.85 mm, above the Z158.5 support. The seating height is a trial. X forward, Y left, Z up. PCB X maps to +Y, board down to +X. The [S31 hood and P08 donor](../fit.md) are fixed. The connector, Pi and optical gauges are independent alternatives.

| Static trial | Result in mm |
|---|---|
| Populated carrier to hood / P08 / 25 mm Pixracer gauge | 21.25 / 4.17 / 11.00 clear |
| Carrier to either USB gauge / other screw corridor | 12.91 / 2.00 clear |
| Carrier to solid 5.2 mm Pi box | **Interference** where the header mates. A filled box cannot represent the socket. |
| Outside the 7 mm header strip / over assumed 1.6 mm GPIO PCB | 0.96 / 2.565 clear. Measure the real header, board parts and posts. |
| 18 mm plug and lead envelopes above board A / B / serial | 7.26 each to hood. Adjacent envelopes separated by 9.75 and 7.75. |
| 24 mm serial envelope / same envelope lifted by 2 | 1.34 clear / **interference** |
| Front head gauge to hood / P08 | 6.84 / 25.90 clear. Plug, fasteners and bracket still open. |
| 6 × 6 forward sightline through hood | **Blocked**, ~155 mm³ overlap with the uncut structural hood |

No installed fit established. Check the header's actual insulator, solder and insertion depth, antenna performance below copper, board temperature, SD, CSI, USB backshells, boots and cable sweep. With power isolated remove the hood, unplug the head lead(s), thermal and external loom, then lift P08 with its internal GH lead. Prove driver reach and full removal with physical plugs in place.

**2 · Optical opening and near coverage.** Try a removable front bracket with a repeatable centre stop and adjustable pitch before revising the hood. World trial X50…60, Y−13…13, Z139…157 mm. A level lens at (60, 0, 150) looks directly into the single-piece P03 hood. Check an open temporary fixture first. P10 is retired. An eventual opening needs approval, full emitter and receiver cone checks, strength and ingress review. Keep the thermal path separate. No shared window assumed.

[ST](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf) specifies 60° horizontal × 60° vertical. The 90° diagonal is unsuitable for width calculations. For a level head the ideal projected width is 2 × distance × tan(30°). At 100, 200 and 300 mm that is 115, 231 and 346 mm respectively. The [302 mm shaft envelope](../../parameters.json) fits at 262 mm from the lens, ~199 mm beyond the nominal 246 mm wheels' leading plane. At that leading plane the view spans only ~73 mm. At Z150 the lowest ideal ray meets the floor at 260 mm from the lens. Optical zones, occlusion and pitch further limit detection.

Map a low target across centre and both wheel edges at rest and expected pitch extremes, including dark surfaces and daylight. Test the stopping distance plus processing latency before assigning any protective function. If either edge is missed, try two laterally separated, outward-aimed heads with centre overlap. Check centre seam, synchronization, crosstalk and blind spots again. Add no second head by default.

## Evidence and next action

[Native ERC](erc.rpt) · [Full DRC](drc.rpt) · [Offline checker](verify.py) · [Independent Limo trial](fit.py). From project root, run `py -B electronics/pi-carrier/verify.py --kicad` and `py -B electronics/check.py --kicad`. The first checks source hashes, all 20 retained pairs including three expected interferences, field geometry, pin map, BOM footprints, ERC and DRC with refill and schematic parity on a temporary copy. Inspect the reports for default ignored tests. For a fresh geometry check, export STEP with KiCad user origin `100x70mm` and run `py -B electronics/pi-carrier/fit.py electronics/pi-carrier/RollerPi.step`. It prints JSON from an isolated session. Preserve prior evidence and review any changed bounds before updating records.

**Next decision** is whether to qualify the one-head bracket and Pi stack. Record actual header and lead heights, front sightlines and thermal host results before ordering. The current PCB and generic library models are review assets. No changes to S31, shared software, hardware or release status.
