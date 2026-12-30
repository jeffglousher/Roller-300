# Adversarial review · R04 to R05

**Scope.** Three design passes over the schematic, layout, BOM and failure cases. These are analytical and native CAD results. No physical tests or external sign-off. See [the R05 build and recovery contract](README.md).

## 1. Reliability first

| Challenge | Change or retained protection | What could still fail |
|---|---|---|
| Force a range head to hold SDA low through a software reset | Reset U3 via GPIO17 and independently disable each regulator. R1 and R2 now bias EN low on fitted channels. | A hung Pi can leave outputs driven. Confirm real rail collapse, no phantom power, successful firmware reload and continued command expiry while a head is unavailable. |
| Omit B or switch it off while logic remains on | Both unused U3 interrupt inputs share R7, 10 kΩ to Pi 3.3 V. The reset pull-up R3 stays separate. | R04 biased from the switched side if adapted for gating. Direct VCC passed ERC but failed the [TI interrupt input requirement, section on interrupt reads](https://www.ti.com/lit/ds/symlink/tca9543a.pdf#page=16). Test both status bits inactive with A and B off. |
| Attach a straight cable during a partial reboot | R5 and R6 add 1 kΩ each in series. Nominal 3.3 V across 1 kΩ gives 3.3 mA. J4.1 remains isolated. | Series resistance limits contention. It cannot guarantee safe injection or prevent backfeed. Check each single-powered direction, continuity, idle levels, supply rise, logic margins and UART framing at the selected baud. If limits cannot be proved, use a partial-power-down buffer before release. |
| Common rail collapses or upstream chip hangs | Retain the independent Pixracer supply, command watchdog requirement, drive isolation and upstream power monitor. | A common 5 V failure can reset both sensors and Pi. U5 depends on the same upstream bus. Logging cannot protect a short. Confirm external protection and stopping without the Pi. |

The [AP2112](https://www.diodes.com/assets/Datasheets/AP2112.pdf) specifies EN low at ≤0.4 V, high at ≥1.5 V and typical 60 Ω discharge. Each enabled 10 kΩ pull-down costs about 0.33 mA at 3.3 V. Check all startup states on the actual Pi image. Reserve UART pins and [disable its boot/login console](https://www.raspberrypi.com/documentation/computers/configuration.html#configure-uarts). Neither the nominal discharge resistance nor a software delay proves a full sensor reset.

## 2. Throughput and power

Keep the switch even for one head. Removing it would sacrifice hardware disconnection of a stuck downstream bus and complicate a second identical address. Keep a separate regulator per fitted port. Sharing one would save parts but interrupt the healthy head during recovery. Retain U5 so a disabled branch can be compared with baseline current. Keep U4 for enclosure conditions. Pixracer motion data cannot quantify flex in the Pi mount, so keep the optional local footprint.

* **Voltage and current.** Start with the [Pi branch](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf) rated for 5 V, 2.5 A including Pi, Wi-Fi, thermal USB and carrier. Keep the [independent supply and drive requirements](../installation.md). A 3S pack needs matched conversion and protection. Existing E04 ratings are unknown. Check loaded voltage at each plug, transient limits and fault clearing with the selected regulators.
* **Head budget.** Use 200 mA per complete breakout as a screening assumption based on [ST's device current table](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf) plus breakout allowance. At that load R4 drops 20 mV and dissipates 4 mW for one head or 40 mV and 16 mW for two. A linear 5 to 3.3 V stage at 200 mA dissipates about 0.34 W per port before shunt correction. Check effective capacitance, actual module input including its onboard regulator, warm enclosure temperature and peak current. Reject excessive heat or dropout. No runtime or battery saving is assumed.
* **Measurements.** [INA219](https://www.ti.com/lit/ds/symlink/ina219.pdf) senses the combined range regulator inputs across 100 mΩ. Bus voltage is downstream of R4. Add signed shunt drop for upstream voltage. Calibrate polarity and offset against a known load. The sensor excludes Pi, thermal, pack and servo current. Keep [HDC2080](https://www.ti.com/lit/ds/symlink/hdc2080.pdf) heater off and check self-heating and airflow.
* **Scheduling.** Start at 100 kHz for diagnostics. Qualify rise time, low levels and error rate before moving up to 400 kHz. Use the Pi upstream and verified breakout downstream pull-ups. At 400 kHz, even 1 KiB needs at least 23 ms with ACKs. Keep thermal traffic on USB and Wi-Fi. Test one range stream under simultaneous Wi-Fi, thermal capture, command deadlines and restart. Reject stale queues. Use 1 Hz enclosure and 10 Hz supply samples as initial targets. Add a second head only after measuring near-wheel blind spots, optical crosstalk and shared bus load. The 60° geometric model spans S31's 302 mm width about 262 mm from the lens. It cannot certify close coverage.

## 3. Assembly and cost

R05 removes eight fitted parts from the default R04 population and adds three. **23 → 18 fitted parts** saves five placements or 21.7%. One lead remains for depth and one for telemetry. No separate sensor loom. Optional groups trade away these savings. A fully fitted R05 has 26 parts.

| Quantity-one US listing sample | Delta per base board |
|---|---:|
| Omit J3 [BM04B-SRSS-TB](https://www.digikey.com/en/products/detail/jst-sales-america-inc/BM04B-SRSS-TB/926696) | −$0.53 |
| Omit U2 [AP2112K-3.3TRG1](https://www.digikey.com/en/products/detail/diodes-incorporated/AP2112K-3-3TRG1/4470746) | −$0.28 |
| Omit U6 [LIS2DW12TR](https://www.digikey.com/en/products/detail/stmicroelectronics/LIS2DW12TR/7914723) | −$1.79 |
| Add R5, R6 [RC0603FR-071KL](https://www.digikey.com/en/products/detail/yageo/RC0603FR-071KL/732737) | +$0.22 |
| R7 replaces omitted R2 in the same 10 kΩ order line | $0.00 |
| **Priced difference** | **−$2.38** |

Public listings sampled 27 December 2026. Excludes C3, C4, C8 and C9 savings, second breakout, leads, assembly setup, PCB, freight, tariffs and tax. This is a directional estimate. A new resistor line can add assembly fees. Get actual all-in pricing for the intended population before ordering.

### Mechanical counterexamples

The [36 native comparisons](fit.json) use the base KiCad STEP, S31 hood and retained S29 P08 reference. Optional package gauges are independent boxes. Only the former S31 stack is evaluated. M2 requires its own mount and service checks.

* Board to hood 21.25 mm. At 18 mm plug height the minimum hood gap is 7.26 mm. Moving the SH headers clears the old full-depth plug conflicts at U5 by 0.94 mm and optional U6 by 1.00 mm. Residual margins include 0.22 mm at U3 leads, 0.305 mm at C2 and 0.35 mm at R7. These are nominal and omit manufacturing tolerances and cable movement.
* Two of the five overlaps come from a 16 mm wide GH gauge hitting the U4 vent column and optional C3. A centered 15 mm gauge leaves 0.26 mm and 0.265 mm respectively. Target a narrower unbooted lead and verify bend, retention, strain relief, withdrawal and airflow. A 24 mm tall lead raised 2 mm hits the hood.
* The fourth overlap is the deliberately solid Pi envelope occupying the mating space. The separated body and header strip gauges clear. The fifth is real to the proposed sightline. The closed hood blocks the forward view. Confirm the actual opening on a removable fixture before changing mechanical parts.

### Evidence and limits

[Fault tests](test_review.py) inject 13 wiring faults and five population, value or placement errors in memory. [Verification](verify.py) compares native netlist, DNP flags, base placement and source-bound fit records. Review the [ERC](erc.rpt) and [DRC](drc.rpt) reports for included and ignored checks. Zero violations cannot establish physical fit, assembly yield, safe programming, live control, thermal performance or fault recovery.
