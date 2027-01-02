# Roller 300 · Signed wheel speed on the recessed K23 ring

**Archived comparison.** The selected design uses [one reader per wheel and the R10 hub](../coded/README.md). The wiring and equal-pitch decoder below belong only to the two-reader experiment.

**R11 engineering draft, offline only.** Keep the [existing print](../recessed/README.md) and measure each wheel independently with two fixed optical readers. No wheel reprint, magnet, separate sensor PCB, actuator wiring change or added MCU. Mechanical retention, optical performance and live software are open. R10 is preserved as the single-reader baseline.

[Interactive timing](review.html) · [KiCad board](hub-r11/Hub.kicad_pcb) · [Schematic](hub-r11/Hub.kicad_sch) · [Top render](hub-r11/top.png) · [Rust decoder](wheel.rs) · [Verification](checks.json)

## Measurement

The 24 markings have 15° pitch. A sees a boundary first in forward rotation, then B sees an equivalent boundary a quarter cycle later. Count both polarities on both channels for **96 signed steps per revolution**, 3.75° nominal per step or 8.05 mm at Ø246 mm before compression and slip. Speed is wheel rotation. Ground travel needs a loaded rollout calibration and independent slip evidence.

A single reader cannot separate forward and reverse on the uniform print. Even a width code can be ambiguous as speed changes. For example, alternating sectors of 7°, 7°, 8°, 8° at +10 rpm produce the same levels and intervals as 7°, 8°, 8°, 7° in reverse with interval means of −10, −11.43, −10, −8.75 rpm. See the [reproducible example](checks.json). A command also cannot tell which way a coasting or pushed wheel turns. Use [quadrature](https://www.ni.com/en/support/documentation/supplemental/21/using-quadrature-encoders-with-e-series-daq-boards.html).

| Wheel speed | Ideal interval | First direction estimate within¹ | Four intervals |
|---:|---:|---:|---:|
| 5 rpm | 125 ms | 250 ms | 500 ms |
| 15 rpm | 41.67 ms | 83.33 ms | 166.67 ms |
| 30 rpm | 20.83 ms | 41.67 ms | 83.33 ms |
| 60 rpm | 10.42 ms | 20.83 ms | 41.67 ms |

¹ From arbitrary phase at constant speed, exact spacing and 50% duty. Acceleration, phase error, sensor response, buffering and scheduling affect this.

1. On the Pi use one [Linux GPIO v2 event request](https://docs.kernel.org/userspace-api/gpio/gpio-v2-line-event-read.html) per wheel for A and B, both edges, monotonic timestamps. Initialize at rest with a coherent sample and no old queued events. Pass the request sequence number and reconstruct each new state from the event line and polarity. A delayed reread can skip events.
2. Seed `Wheel::new(a,b,previous_seq)`. Call `edge(time_ns,seq,a,b)` in order. Forward AB is `00 → 10 → 11 → 01 → 00`. Reverse subtracts. Each legal change updates the count. Two consecutive changes in the same sense establish direction. The first opposite change discards the earlier speed.
3. Poll `sample(now_ns)` even between edges. Signed RPM is sign × 60 × intervals / (96 × elapsed seconds). Use the most recent one to four intervals. A full cycle cancels fixed threshold and spacing bias at steady speed. Early estimates can have larger errors.
4. Quiet after three recent mean intervals, bounded to 40–375 ms, clears the speed. Quiet can mean rest, very slow movement or loss of sensing. A changed direction, interrupted stream or invalid state must never retain a previous valid speed. A sequence gap, duplicate or two-bit jump, non-increasing event timestamp or interval below 3 ms latches a fault until explicit reinitialization at rest. Very fast recrossings can trip this too. Entire missing optical periods can evade state checking.
5. Keep count, speed validity, last edge age, message sequence and message freshness separate in any Pi → Pixracer report. Leave all drive authority with Pixracer. The [Rev G example](../../power/rev-g/guard.py) assumes 24 pulses, rejects commands below 15 rpm and has separate 150 ms report and 500 ms motion limits. Never feed it raw 96-step counts or carry over the earlier 12 ms filter. Controller, capture service and Robot Studio integration remain unimplemented. No stop or arming behavior is qualified here.

## Electrical change

[Pin export](hub-r11/pins.csv) · [BOM](hub-r11/review-bom.csv) · [Placement](hub-r11/review-cpl.csv) · [ERC](hub-r11/erc.rpt) · [DRC](hub-r11/drc.rpt)

One preterminated Y harness per side. Use hub J5 (L AB) and J6 (R AB), JST SH BM04B-SRSS-TB. Label both ends **WHEEL**. J2 uses a similar plug for another function. Rev G J5/J6 carry servo power. The old three-contact hub leads do not fit R11.

| Hub contact | Reader end, [SEN0017 V5](https://wiki.dfrobot.com/sen0017/) | Left J5 | Right J6 |
|---|---|---|---|
| 1 | Both 3, ground | GND | GND |
| 2 | Both 2, power | Pi 3.3 V | Pi 3.3 V |
| 3 | A only, 1, signal | R18 → J1.18 / BCM24 | R19 → J1.16 / BCM23 |
| 4 | B only, 1, signal | R35 → J1.15 / BCM22 | R36 → J1.29 / BCM5 |

Only power and return are shared. Check [module pin numbering](https://dfimg.dfrobot.com/wiki/17031/SEN0017_line-tracking-sensor_schematics_1.0.pdf) and continuity before power. Budget 40 mA for four heads at 3.3 V per the published <10 mA each. Check supply margin, boot behavior, explicit GPIO pull-downs, hysteresis and disconnected behavior. Retain [R10 electrical acceptance targets](../README.md#one-reader-and-one-harness-per-side). Use 3.3 V only. The four 1 kΩ series resistors offer no level translation or dedicated transient clamping. Keep leads internal and away from servo conductors. Verify signal margins with lighting and motors active before use.

Compared with R10, replace two sockets with the same part as J2 and fit two more RC0603FR-071KL resistors. 58 top-side placements, 25 distinct MPNs, one added via. Two extra [DFRobot readers](https://www.dfrobot.com/product-85.html) at the observed two-piece price of $4.80 each add about **$9.60** ($19.20 for all four). Harnesses, PCB assembly, freight and tax excluded. BCM22 and BCM5 were physically free on R10 but reserved in the [older audio proposal](../../interaction/gpio.csv) for AMP_EN and MIC_EN. Reassign those controls before reviving that proposal. I²S 18–21 and the [low-power e-paper plan](../../low-power/README.md) remain available.

## Physical fit

Both heads point outboard along the axle. Vehicle +X is forward, +Z up and +Y left. Optical centers in mm are A (65, ±114.1, 195) and B (84.694, ±114.1, 170.285). Use the same X and Z on both sides. B is **18.75°** ahead along forward surface travel, one full 15° pitch plus 3.75°. At R97 the centers are 31.60 mm apart. This gives the same electrical phase as a quarter pitch with room for separate housings. Target 13.4 mm from each face to the 8 mm wide track. The provisional ±3 mm axial allowance gives 10.4–16.4 mm.

[Isolated Limo checks](mount.json) retain S05's 352 poses. The 46 checks cover reader and plug spaces, bracket and bridge corridors, lead segments, hub connector approach and six KiCad models. No nominal overlap with the 314 comparison bodies. The separate rotating mesh screen including ±1 mm radial and ±3 mm axial allowances gives at least 5.9 mm clearance. The tightest modeled lead-to-installed-body gap is 1.188 mm. This is a space reservation. It does not prove final clip fit, mutual lead clearance, assembly access or strain relief.

| Side | Ø2.6 mm trunk | Ø2.4 mm A tail | Ø2.4 mm B tail |
|---|---:|---:|---:|
| Left | 77.60 mm | 36.31 mm | 49.26 mm |
| Right | 78.45 mm | 54.31 mm | 80.36 mm |

These are chords to the boot gauges. Add measured bend and service allowances before ordering. Check actual module dimensions and the mating plugs before drawing the retaining clips.

## Verification and remaining gates

Run `python -B check_direction.py` in this directory using the project Python dependencies, KiCad 10.0.9 and rustc. It exports netlists on temporary copies, checks the exact pin delta, BOM and placement, verifies the saved native results and source hashes, repeats the swept clearance screen and runs the Rust tests. [Carrier generator](carrier11.py) and [fit study](fit.py) are separate regeneration steps.

- 2,016 synthetic turns, 193,536 transitions. Seven speeds from 5 to 61 rpm, both directions, 16 start phases, 18.25°/18.75°/19.25° head spacing, 45/50/55% duty and up to 80 µs synthetic timestamp offset. Every turn produced ±96 counts. Error stayed below 0.3% after four intervals in this constant-speed simulation only.
- Separate tests cover reversal, coasting, quiet and restart, pivot, stuck input, missing events, sequence wrap, invalid transitions, chatter and timestamp faults. KiCad reports zero errors or warnings and no unconnected pads under the project's configured rules.
- Before release, check both readers simultaneously on the printed materials at gap extremes. Measure contrast, crosstalk, duty, response, runout and phase on both sides. Verify signed ±960 counts over ten manual turns in each direction per wheel with drive isolated, then compare timing to an independent reference. Test under Pi load and servo interference, including disconnects and rapid reversals. Qualify the software and mechanical retention separately. No physical test or fabrication release has occurred.
