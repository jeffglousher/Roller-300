# Roller 300 · E04 Rev D · USB-C power and wall docking

**29 December 2026 · Design draft. Fabrication, powered operation and autonomous charging on hold.** One factory-assembled power board replaces the direct pack connector with an autonomous USB-C sink. No additional PD module, cell charger, dock contacts or USB data port on the Pi. The [Rev C board](../board/README.md), R09 and native K12 sources remain unchanged. This revision supersedes the zero-reset requirement in the [initial study](../../docking/usb-pd.md) only when stationary and immobilized.

[KiCad project](Power.kicad_pro) · [Schematic](Power.kicad_sch) · [PDF](Power.pdf) · [Board](Power.kicad_pcb) · [Parts](bom.csv) · [Placement](placement.csv) · [Pins](pins.csv) · [Limo assembly](WallDock.limo) · [Approach](entry.png) · [Seated](parked.png) · [Side](side.png)

![Native Rev D assembly](assembly.png)

## What plugs in

| At the power board | Other end | Purpose |
|---|---|---|
| J2, left edge | [Anker Prime A110B](https://www.anker.com/products/a110b-anker-prime-20k-220w-power-bank) C1 | One short 5 A electronically marked USB-C lead. Leave other bank ports empty. Unplug for service isolation. |
| J1 POWER | Original Pixracer or mRo Pro | Existing GH6 harness, 5.3 V class logic rail and analog bus measurements. |
| J3 USB-A | Pi Zero 2 W PWR IN | Existing 5 V power lead. The Pi's OTG, camera and Wi-Fi roles stay unchanged. |
| J4 | Independent physical drive cutoff | Both pins carry positive power. This remains a series loop. |
| J5, J6 and J7, J8 | Left and right servos, then Pixracer PWM channels | Separate 5.37 V class wheel rail. No positive feed from controller outputs. |
| **J9 PD I²C** | Second socket of the [Adafruit 6574](https://www.adafruit.com/product/6574) on R09 J2 | Extra stock SH4 Qwiic lead. Pin order is GND, host 3.3 V, SDA, SCL. Only the alert pull-up uses the host supply. Verify second plug clearance, mux timing, bus capacitance and pull-ups. R09 J3 remains unpopulated. |
| **J10 RUN** | A dedicated Pixracer digital output, provisionally output 3 | Standard JR lead, signal on 1, unused center, ground on 3. Configure low at reset and disarm. Confirm GPIO mode and fail-safe behavior independently on each controller. Never attach a PWM channel configured as a servo. |

The power board has 85 fitted parts, 40 unique MPNs and two bare test pads. Rev C had 60 fitted parts. All components mount on the front. The supplier fits through-hole and shield contacts and programs U5. [Placement](placement.csv) uses component anchors from the top left and requires supplier centroid confirmation. No home soldering. The earlier assembly estimate does not cover Rev D.

## Input and drive behavior

The [GCT USB4105](https://gct.co/files/specs/usb4105-spec.pdf#page=2) handles 5 A collectively. J2 feeds [F5](https://www.digikey.com/en/products/detail/bourns-inc/SF-1206F700-2/1948174), U5 and Q1. The [STUSB4531QTR](https://www.st.com/resource/en/datasheet/stusb4531.pdf) presents dead-battery terminations and negotiates before boot. Q1 now switches the incoming positive feed, with source toward F5. The [ST example](https://www.st.com/resource/en/data_brief/eval-scs006v1.pdf#page=2) informs the two discharge paths, internal regulator capacitors and gate network. U1 measures everything after Q1. No raw battery input remains. A single P-channel switch cannot guarantee reverse blocking. Prohibit second-source injection and qualify returned energy from braking.

**Factory configuration target.** Use [ST's NVM utility](https://www.st.com/resource/en/data_brief/stsw-stusb020.pdf) or qualified production fixture. Assemble and program with J4 open and downstream isolated. Provide host pull-ups via J9. Start with a controlled 5 V source, program, read back and cold-cycle before using any high-power source. Retain a versioned configuration readback per unit. No programmed image or hardware evidence exists yet.

| DS15023 settings | Intended value |
|---|---|
| DEVICE_PDP, SINK_FEATURE, FIXED_PDO_NUMB | 70 W, fixed + PPS, one mandatory 5 V fixed entry only |
| ABOVE_5V, MISMATCH_PD, PPS_PRIORITY | Block 5 V path, require enough current, PPS first |
| APDO range, current, voltage selection | 12–14 V, 5 A maximum, select maximum 14 V. Require proof of the actual accepted request. |
| GPIO_CONF, ADD0 | Configuration 3, address 0x28. GPOD low identifies the selected PPS family with variable PDOs disabled. |
| MONITORING_SHIFT_LOW / HIGH | 1.00 / 1.10. At 14 V the nominal PPS thresholds are 12.45 and 16.17 V. Upper tolerance reaches 16.49 V before dynamic overshoot. |

The [independent A110B test](https://www.smartzone.de/anker-prime-220w-mit-20-100mah-powerbank-im-test/) supports evaluating 14 V × 5 A PPS. The listed fixed 15 V profile is 3 A. Never configure 20 V. [U3](https://www.ti.com/product/TPS54394) and [U4](https://www.ti.com/product/TPS56628) operate to 18 V. The old 9–12.6 V calculations need extending. [Estimates](checks.json) for electronics, loaded driving and a provisional two-wheel jam are 18.35, 41.12 and 59.34 W at 85% efficiency. A jam requires an immediate paired stop. [Rev C output limitations](../board/ratings.md) still apply. No additional continuous current rating follows from this change.

J10 drives the pulled-down U4 enable through R22. Q2 clamps it when RUN is high without the expected active-low PPS flag. R23 and C34 provide bias and filtering. Q2 does not validate current, command freshness or dock state. A stuck-high command could re-enable drive after renegotiation. Require a fresh explicit contract, actual rail verification, a live Pi-to-controller permission with expiry, deliberate arm and clear station before RUN. No latching paired trip or independent hardware heartbeat is fitted. Test missed resets, boot pulses, broken interlock, one open wheel fuse, loss of link, hot plug and controller-only or Pi-only reset. Keep J4 open during bench qualification.

## What the Pi can learn over USB

USB PD travels over CC1/CC2. J2 D+/D− and SBU are intentionally open. Read U5 via the switched depth bus at 0x28 alongside the [depth sensor at 0x29](https://learn.adafruit.com/adafruit-vl53l7cx-time-of-flight-distance-8x8-pixel-camera/pinouts). Only the telemetry host needs that branch active. Check the switched 3.3 V domain and avoid backfeed in every off state.

- **Contract.** Read the four-byte request at 0xBC and negotiated source object at 0xC4 as a coherent pair per [AN6466](https://www.st.com/resource/en/application_note/an6466-how-to-identify-the-current-explicit-contract-using-stusb4531-stmicroelectronics.pdf). Reject stale reads on reset, detach, mismatch or contract change. Requested amps describe the contract. Pixracer J1 pins 3 and 4 measure actual bus current and voltage. Check scaling against instruments.
- **Remaining energy.** Probe the bank's advertised battery references with Get_Battery_Cap and Get_Battery_Status on a PD analyzer first. [USB-IF tests](https://www.usb.org/sites/default/files/Power%20Delivery%203%200%20Tests%20v1p14%20r2.pdf#page=62) allow Not_Supported. Only display a percentage from valid fresh remaining energy and last-full energy for the same battery. Unknown values stay unknown. The Anker app reports level and base input via Bluetooth. No supported Pi API or usable A110B PD battery response has been established.
- **Integration limit.** [ST hybrid mode](https://www.st.com/resource/en/datasheet/stusb4531.pdf#page=14) requires ALERT. TP1 exposes it for a fixture, TP2 exposes PPS_N. J9 alone supports polling the contract. Live battery queries may need a host interrupt path or companion firmware after a successful bank test. No live driver, Pi runtime or Robot Studio changes.
- **Fallback.** Integrate measured load power over time, label it energy consumed and retain an experimentally conservative return reserve. Never infer battery percentage or charging from regulated voltage. Require separate confirmation of base engagement and charging. A reboot cannot silently clear the energy ledger.
- [Offline decoder](telemetry.py) tests synthetic cases including all 256 battery status flag bytes. [USB PD tables 6-46 and battery capabilities](https://studylib.net/doc/26129292/usb-pd-r3-1-v1.5-2022-07) use tenths of a Wh. AN6466 table 6 lists 10 mA for the PPS offer, inconsistent with the [Linux PPS encoding](https://github.com/torvalds/linux/blob/master/include/dt-bindings/usb/pd.h). The decoder uses 50 mA steps for PPS and table 9's 20 mV request units. Verify against a captured transaction before integration.

## Straight approach to a wall station

![Approach with the base lowered](entry.png)

The [A1903 guide](https://support.anker.com/s/articlemanual?pn=A1903) specifies an upright bank. Keep the [103 × 103 × 23 mm base](https://www.anker.com/products/a1903-anker-prime-150w-charging-base) horizontal. Roller advances in +X. Green side guides align the cradle. Orange stops receive the contact load. Once stationary with drive disabled and physically retained, the station would lift the base vertically under the pack. Lower and confirm release before departure. The assumed 10 mm lift is a packaging allowance. A lift actuator, retention, cable routing, release sensing and physical charging confirmation remain open.

The [native study](WallDock.limo) extends an isolated copy of the actual [K12 assembly](../../../design/roller-k12/README.md). The last four named views start with D. The hub, power board, boot, full commercial products, cradle pieces, stops and guides are geometric allowances. The top USB cable exit and centered contact registration are assumptions. No legacy shell fit or production mounting is implied.

- The 44 × 50 × 147 mm pack spans X 83–127, Y 25–75 and Z 33–180 mm. Its face sits about 4 mm ahead of the nominal tread. The stops reach X 137, about 14 mm ahead. Offset keeps the forward optical center clear. Test depth and thermal fields over their full cones.
- [Measured model results](wall.json) give 6.9 mm lateral wheel clearance for the base sweep, 2 mm per guide side and 11 mm from the raised base to the support tongue. The latter is an exact solid clearance. The wheel check uses conservative body bounds. Limo also reports zero overlap at the tongue/frame and pack/base design contacts. The carrier needs fasteners, compliant retention, guide lead-ins, cable bends and a load test.
- A 510 g mass centered 105 mm forward produces about **0.525 N·m nose-down** about the axle. A 3° nose-down pitch costs about **6.52 mm** of approach clearance at the leading lower corner. The lift and pogo travel, tolerances and floor errors must fit the remaining clearance. Establish pitch and lateral stability with inert ballast first. The vertical guide interface alone cannot stabilize the free chassis.
- A parked reset is acceptable only behind a mechanical restraint with drive off across the entire reboot. Require reset-safe storage, no stale arm and a proven restart. Repeated cycling, loss while rolling or a bank requiring a button press prevents autonomous departure. [Anker describes pass-through derating and charge cycling](https://service.anker.com/uk/article-description/Anker-Prime-Power-Bank-20K-220W-FAQ). Test attach, lift-off, low state of charge and full-charge cycling under supervision.

### K13 mechanical cross-check

The mechanical work moved the inner bearing hardware 10 mm inward after the K12 scene was captured. The [K13 screen](k13.json) checks ten volumes against the [new frame](../../../design/roller-k13/README.md) with the native interference tool, plus installed bounding boxes on both sides. The tongue still touches the Z54 support with zero volume overlap. The base sweep retains 6.9 mm of wheel clearance. The USB-C plug gauge clears the inboard keeper by 18.66 mm, reduced from 22.45 mm. The plug gauge reaches the tray bounding plane. Confirm the actual molded overhang, cable bend, fasteners and extraction before release. No K13 chassis or shell was changed. [Repeat the checks](k13.py) when the mechanical envelope changes.

## Evidence and next checks

High confidence from the saved files · [ERC](erc.rpt), [DRC and parity](drc.rpt), [pin and pad checks](audit.json) and [isolated Limo captures](captures.json). KiCad 10.0.9 reports zero errors, warnings, unrouted connections and parity differences. The [local rule](Power.kicad_dru) allows 0.19 mm hole clearance for J2 pad interactions, preserving 0.25 mm elsewhere. The tightest observed peg clearance was 0.1944 mm. Confirm the house capability, 0.32 mm short VBUS escapes and actual solder process. The via drill-center check found no center closer than 0.20 mm to the tested mask pad bounds. J3 and U5 use equivalent render models.

Conditional engineering evidence · electrical behavior, battery support and docking are untested. No full datasheet extraction, thermal, SPICE, EMC, supplier DFM or release review. Before power, resolve Q1 reverse current and stress, ESD clamping, input fuse coordination, pulse limits of R16/R17, inrush and 14 V operation including worst-case switching and returned energy. F5 is a provisional 7 A wiring fault part. It cannot enforce a 5 A contract. The bank may limit before it clears.

Rebuild from this directory in a scratch copy with KiCad 10 Python via [build.py](build.py), using the preserved Rev C generators as inputs. Keep [input.py](input.py), [routes.py](routes.py) and the custom rules alongside it. Export a fresh KiCad XML netlist to work/n.xml, run ERC and DRC with zone refill and schematic parity, then [verify.py](verify.py) and [telemetry.py](telemetry.py). [dock.py](dock.py) and [capture.py](capture.py) generate the independent model and captures in a fresh output folder only. Retain the Roller electronics derivative under 12 MiB until superseded. No hardware, procurement, shared runtime or source vehicle changes.
