# Two boards, one removable sensor connection

[Native system schematic](Roller.kicad_sch) · [KiCad plot](Roller.svg) · [Pin-by-pin schedule](carrier-pins.csv) · [Power limits](installation.md) · [Control and recovery](control.md) · [Mechanical trials](fit.md)

**System schematic, no fabrication release.** A replaces the Pi on P08. B stays with the fixed heads. The KiCad sheet shows continuity with the interboard jumper fitted. Its two halves are separate PCB candidates. It includes no footprints or external protection circuitry. The board cuts below govern placement. Do not import the whole netlist onto one board. Numbers refer to contact designation. Check both mating faces, cable continuity, strain relief and actual voltage before adopting any cable.

## Board A • required functions

| From | To | Wiring and ownership |
|---|---|---|
| Pack E01 → F0 → J0 → matched monitor if present | Fixed E04 | Retain L01 and L03 from the [circuit schedule](wiring.csv). Fuse and isolate near pack. Use separately protected regulated outputs. No raw 3S on A or B. Keep balance lead insulated. |
| E04 FC regulator or compatible monitor | Pixracer POWER GH6 | 1/2 FC5 (5.2 V target, 5–5.5 V allowed), 3 conditioned current, 4 conditioned voltage, 5/6 return. Keep 3/4 open without a calibrated monitor. No direct pack sense. Check both analog levels and calibration under load. |
| Pixracer TELEM2 | J1 GH6 1:1 | 2 FC TX → U1.8 RX, 3 FC RX ← U1.7 TX, 6 ground. J1.1/4/5 isolated. A straight cable can bring live +5 V to **J1.1**, so use an isolated pad and shrouded ends. No feed to the ESP. Protect against interchange with POWER. |
| E04 logic supply | J2.1/2 → D1 → U1.14/13 | 5 V nominal input and ground. D1 anode 2 toward J2.1, cathode 1 toward U1.14 VBUS per [Seeed](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/). Qualify diode drop, peak heat, ramp, reverse leakage and actual voltage after the diode. No battery on Sense. Keep USB isolated in vehicle. |
| E04 → branch protection FM → accessible latching disconnect KM → dedicated BEC | J3.1 ACT and J3.2 load return | Supply both servo center pins and separate local return paths. At both JR plugs require **4.8–6.0 V**, including simultaneous transients. BEC target near 5.5 V. Withstand current, connector family, copper and protection coordination remain open. |
| Pixracer OUT1 and OUT2 | J4 and J5 | Two short 1:1 receiver jumpers with matching ends. Logical 1 signal, 2 isolated, 3 reference. Prevent FC positive from reaching ACT, even with fully populated cables. Reject offsets, reversals and mixed input/output plugs. |
| J4.1 / J5.1 | J6.1 / J7.1 → left / right stock INJS035-360 | Independent Rover functions 73/74. Both JR sockets use 2 ACT, 3 dedicated return to J3.2. Verify actual JR contact order and signal thresholds. Keep both 300 mm leads uncut. Measure trim near 1500 µs and verify 330 Hz. |
| J8 at A | J9 at B | One preterminated SH5 straight cable. 1 reference, 2 SDA, 3 SCL, 4 active-low mux reset, 5 isolated at both ends. Keyed differently from powered SH4 heads. Replaces the provisional four-way PicoBlade boundary and loose GPIO loom. Make J8 accessible before either cassette screw. |

**Power risk.** Common GND in the schematic represents electrical reference, not permission to share thin returns. Join load paths locally at J3.2. Place both servo sockets by J3. Check normal ground-loop current and the loss of each BEC, J2 and J10 return. If any return fault routes load current through FC, SH or USB leads, require isolation or retain separate external drive injection. Check parasitic PWM powering a disconnected servo and serial/I²C backfeed with supply permutations. Keep drive energy off after loss and recovery. The [cutoff and voltage-drop tests](installation.md) govern even with PCB distribution.

**Sense loads.** Seeed reports roughly 140 mA average and 347 mA capture peak for its [5 V camera test](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/), about 0.70 W and 1.74 W. Screen for 1 A available at E04 on the logic branch. This is reserve, not guaranteed demand or a connector rating under enclosure heat. Verify coincident RF, boot, camera, SD, recovery and voltage after D1. Check the actual existing 5 V regulator before adding another. Never use a 5.5 V servo rail as a 5 V logic rail. No assumed spare capacity on the FC or radio socket.

## Sense pin budget

| U1 pad(s) | Assignment | Remaining options |
|---|---|---|
| 1 D0 GPIO1, 2 D1 GPIO2 | NC | Pair of movement counters, **or** contact and thermal sensing. Keep both available until feedback need is known. |
| 3 D2 GPIO3 | NC | Leave [strap pin](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/gpio.html) unloaded. |
| 4 D3 GPIO4 | RESET_N | Sink only, release high impedance. External pull-up on B. Verify boot and power-off injection. |
| 5 D4 GPIO5, 6 D5 GPIO6 | SDA, SCL | 3.3 V master, trial 100 kHz. R1/R2 to IO3V3. Check rise and sink limits with each selected branch and actual harness. |
| 7 D6 GPIO43, 8 D7 GPIO44 | TX, RX | Hardware serial to FC. Reserve USB for service. Check ROM boot traffic, default log output and safe startup. |
| 9–11 D8/D9/D10 GPIO7/8/9 | NC at carrier | Keep Sense SD SPI and GPIO21 select free. Retain camera and PDM pins, including 41/42. No drive PWM ownership here. |
| 12, 13, 14 | IO3V3 out, ground, protected 5 V in | IO3V3 supplies root pull-ups only. Keep clear of sensor load and ACT. |

## Board B • optional fixed distribution

**One supply and four identical ends.** A separately protected, regulated 3.3 V and return enter J10.1/2. This study assumes both VIN and logic on the actual heads accept 3.3 V. The [family reference](../knowledge/components/s01-tof.md) gives up to 400 mA per head, hence 1.6 A or 5.28 W for four before mux, pull-ups, tolerance and inrush. This is a screening case. Select J10 and copper after measuring. Do not use a single 1 A contact, Sense rail or the prior 500 mA breakout regulator for the combined load. Verify that a shorted branch is protected within individual lead ratings. Add branch protection if necessary.

* U2 [TCA9546A](https://www.ti.com/lit/ds/symlink/tca9546a.pdf) has A0/A1/A2 tied low, address 0x70, RESET_N pulled to SENS3V3. Fit C1 locally. Start with all channels off. Select one of masks 1, 2, 4, 8. Bound each transaction and recover from a stuck branch with reset. Mark faults per head. Keep drive servicing independent of sensor delays.
* J11/J12/J13/J14 correspond to channels 0/1/2/3. Each uses **1 GND, 2 SENS3V3, 3 SDn, 4 SCn**. VIN and return come directly from the protected B distribution. Pin 2 is live here. Never apply the separate VIN feed from the earlier breakout harness. The powered SH4 ends belong only on this variant.
* Identify one head and prove VIN, I/O levels, pull-ups, pad pitch/order, firmware, I²C frame format and persistent address before multiplying by four. Use the labelled VIN/GND/SDA/SCL pads only after verification. Leave RXD/TXD unused in this variant. No assumed XSHUT, raw VL53 register set or 0x29 address. Unique addresses surviving reset permit a simpler passive B with revised routing. UART-only heads invalidate this B. Avoid four software UARTs on the drive link.
* Keep four independent channel IDs, timestamps, validity and quality in Studio. The [Pixracer build list](https://firmware.ardupilot.org/Rover/stable/Pixracer/features.txt) includes MAVLink and VL53 family range drivers. This does not prove the seller modules implement either. Rover’s [MAVLink range driver](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_RangeFinder/AP_RangeFinder_MAVLink.cpp) filters by orientation. Separate IDs alone cannot distinguish several heads facing the same direction in that driver. No injection to navigation in the first build. Later qualify one observation per verified direction or a validated sector estimate.

## Wheel feedback before extra sensors

Use the [FC hardware definition](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_HAL_ChibiOS/hwdef/Pixracer/hwdef.dat) to investigate [two quadrature readers](https://ardupilot.org/rover/docs/wheel-encoder.html) first. OUT3/4/5/6 correspond to GPIO 52/53/54/55 on PE11/PE9/PD13/PD14. These are candidates only. Check actual WENC support, GPIO mode, timer grouping with OUT1/2, input thresholds, interrupts and the PD14 versus PC14 IMU interrupt line before assigning. Supply sensors separately. Avoid changes that compromise IMU sampling.

Alternatively use [ESP pulse counters](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/pcnt.html) on D0/D1 for two unsigned pulse rates. Four independent phases for two signed wheels require more pins. A command sign cannot establish actual reversal or rolling while disarmed. Measure counts per wheel turn on the selected mechanical drive. DS12 and the 24/48 belt differ.

## Wiring trade and provisional parts

| Architecture | Work eliminated | Remaining cost |
|---|---|---|
| Earlier Pi and off-the-shelf harness | No PCB design | Grouped 6-contact GPIO termination, 2 servo injection junctions, upstream mux pigtail, separate sensor power feeds and Pi boot |
| A only, motors and Sense | Both injection junctions become traces, the custom UART becomes one straight lead, no Pi wiring or second camera cable | One PCB, one rated BEC input, one logic input, two short receiver jumpers and two original servo plugs. No range heads required to drive. |
| All sensor sockets on A | Removes B and its signal jumper | Four head plugs cross the removal boundary and sensor power reaches A. More space and current at the removable board. |
| **A plus fixed B** | Moves four VIN branches onto B. Replaces the standalone breakout, upstream pigtail and per-head power joins. Four range signal disconnects become **one** at P08. | Two PCBs. One SH5 jumper, fixed J10 supply and four powered SH4 leads. Headerless heads still need up to 16 pad terminations for four signals each, or a repeated matched adapter after inspection. |

These are design counts. A stock bypass harness may already provide both servo joins without any hand splicing. The board’s additional benefit is positive isolation by layout and a replaceable group of leads. PCB distribution eliminates no firmware. If both boards are populated, six normal boundaries cross P08 for the described base system — POWER, J2, J3, J6, J7, J8 — plus any safety lead. Internal J1, J4 and J5 stay together.

| Candidate population | Qty | Selection condition |
|---|---:|---|
| U1 XIAO ESP32-S3 Sense, reference 113991115 | 1 | Use existing free unit, verify socket or castellated attachment, revision, RF, SD and camera service. Prefer removable sockets if height and retention allow. |
| J1 / J2 [JST GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf) SM06B-GHS-TB / SM02B-GHS-TB | 1 each | GHR-06V-S and GHR-02V-S mates. 1 A catalog at AWG26. Confirm measured derated margin or change J2. Check actual lead order. |
| D1 / R1–R2 | 1 / 2 | Qualify series diode in actual voltage and heat budget. 4.7 kΩ pull-ups are trial values for B only. |
| J3 / J4–J5 / J6–J7 | 1 / 2 / 2 | Rated keyed BEC input TBD, receiver inputs with center pads isolated, guarded JR outputs. Select by fault current, retention and mated geometry. |
| J8–J9 [JST SH](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) SM05B-SRSS-TB | 2 | One straight SHR-05V-S pair. Side entry at B. Leave both ends of cavity 5 electrically open. |
| U2 TCA9546APWR / C1 / R3 | 1 each | TSSOP-16, 100 nF ceramic, 10 kΩ trial reset pull-up. Only for verified common-address I²C heads. |
| J10 / J11–J14 SM04B-SRSS-TB | 1 / 4 | J10 higher-current keyed supply TBD. Four SHR-04V-S head mates. SH catalog 1 A at AWG28, verify actual cable and derating. |
| R4–R11 | 8 positions, 0 fitted | Downstream pull-ups. Populate if needed per measured branch. |

No supplier, order, PCB stackup, mounting solution, power contact, production footprint or assembly release is implied. The [prior harness](installation.md) remains the fallback if rated power geometry fails. Check actual full mated connector models, pull direction, insertion, RF keepout, decoupling, thermal rise, voltage drop, EMC, inspection access and worst fault paths before layout release. Run separate KiCad layout checks and isolated Limo service checks with real plugs afterward.
