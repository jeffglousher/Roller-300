# P1 · Guarded no-load fit test sheet

**Current disposition — HOLD.** No trial yet. This is a plan for an adult-operated bench screen only. No power release, vehicle wiring, battery, automatic sequence, wheel, load, rider or child access. Use a separate bench controller and isolated test setup. Obtain separate authorization before energizing. Keep the [M4 unpowered fit steps](../modular-preload/bench.md) and [P1 assembly order](README.md) as prerequisites.

**Question to answer.** With the actual servo, adapter and screw installed, does the complete drive follow a small slow command in either direction, stop at neutral and retain alignment without rubbing, slipping or moving the sleeves? A free-running result cannot establish loaded grip, tire behavior, strength, shock attenuation, allowable duty cycle, quietness or suitability for a child.

## Before a powered session

All entries start pending. A missing value or unverified precaution keeps the session on hold.

| Check | Record before proceeding |
|---|---|
| Operator and sample | Date, operator, servo label and variant, lots, print profile and material, instrument resolution, photo of both sides and under the retainer |
| Adapter and fastening | Actual tooth count, major diameter, protrusion, bore size, case gap, screw thread and reach, head and driver diameters, engagement, seated height and repeatable retention. No forcing or contact with the case. |
| Both sleeves | Measured plug, relaxed bore, outside and pocket on both axes. Hand fit without rolling or extrusion. Identify sleeve ends and record positions before and after. |
| Mechanical baseline | [Gauges and disconnected checks](README.md), free stub by hand before coupling, outer travel 0–0.30 mm without preload, bearing contribution within 0.15 mm allocation, measured runout, alignment at both engagement ends ≤0.10 mm proposed, repeat after reclamping. |
| Mount and enclosure | Check restraint, under-plate clearance, no shift or rocking, wire routing and strain relief, independent bench anchorage, secured enclosure against contact and ejection, clear stop access. No gauges or tools left inside. |
| Power and signal | Confirm unit data, supply and controller ratings, actual connector pinout and polarity, fuse/protection, verified command waveform, neutral, maximum permitted excursion, signal-loss and reboot behavior. No control or power backfeed. |
| Trip settings | Record approved current trip, protection response, peak/steady current acceptance, voltage and thermal stop limits with sources, maximum command duration, acceptable speed variation and measurement uncertainty. No inferred stall-current value. |
| Isolation | Prove a reachable, independent hardware cutoff interrupts actuator power and requires deliberate manual re-enable. Prove the timeout and loss-of-signal cutoff with actuator disconnected using a suitable dummy load. Verify de-energization before opening the enclosure. |

The [INJORA INJS035-360 specification](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) lists continuous rotation, 4.8–6.0 V, nominal neutral at 1500 µs and 330 Hz, and a Ø5.9 mm 25T spline. Verify the exact part. The 23T/25T wording on the accessory describes the spool. Proposed first screen is at the low end of the confirmed supply range, with voltage measured at the servo and kept within ratings. Treat neutral as a starting reference only. Confirm that the independent controller can generate the intended signal and hold stop on startup. The advertised pulse endpoints are not trial commands. The listing gives no measured draw for this installation. Do not infer a safe current limit from stall torque. Obtain suitable electrical limits before running.

The [machine guarding principles](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.212), [shaft coupling hazards](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.219) and [energy isolation guidance](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.147) inform these precautions. This is a design review, with no regulatory compliance finding. Enclose both the input coupling and projecting M6 end. The guard and retention must be appropriate for the actual hardware and potential ejection. Observe by camera or through a suitable protected window. Neutral is a control command. Always disconnect and verify isolation before access.

## Proposed sequence after all gates pass

1. **Disconnected rehearsal.** Prove the stop, timeout and reset sequence without the servo connected. Mark the adapter, receiver, stub, M6 locknut and a stationary reference with fine contrasting paint. No attached flags, tape, pointers or contact tachometer. Fix the camera outside the enclosure. Pick a viewing direction and use it consistently.
2. **A · Motor baseline.** Fix the bridge and servo to the spine, center screw installed, **cartridge removed** and no loose sleeves. Anchor and guard. Establish neutral before enabling. Observe for creep for up to five seconds. Any unintended rotation calls for cutoff and investigation. Use a prevalidated low-speed jog for at most one second, return to neutral, verify standstill and cut power. Repeat separately in reverse only after a clean stop. No immediate reversals. If stable, record an equal short observation in each direction for up to five seconds per run. Choose a command that resolves rotation without approaching full speed. Record actual pulse width and frequency, voltage, peak and steady current, direction, angle or revolutions, stop behavior, noise and temperature. Lock this command pair for B.
3. **B · Complete installed drive.** Isolate, verify zero energy, wait for standstill, open guard and fit the full cartridge with both sleeves, spacers, bearings, M6 and stub. Measure alignment and ensure feet seat without drawing them together. Check for sleeve damage or axial pressure against the servo. Refit the bench restraints and guard. Repeat the same neutral observation and individual one-second jogs, then the same short observations that passed in A. Stop after each command. Never brake the stub by hand, block rotation, test stall or add a wheel during P1.
4. **C · Refit.** After isolation inspect all witness marks, sleeves, clamp and fasteners. Measure runout and endplay again. Remove and reinstall the cartridge once. Repeat B only if no deterioration appeared and all gates still pass. Repeat the disconnected free-play comparison on the separate parts. Do not force the gearbox. A single clean run does not establish fatigue life or steady thermal behavior.

The times above are proposed observation caps, not component ratings. Use shorter limits if required. Absence of movement at a jog is a stop and diagnose result. Do not increase power to overcome a bind. A motor that will not run slowly and repeatably in A is unsuitable for the comparison.

**Cut power immediately** for unintended startup, creep, failure to stop, unexpected direction, tracking loss, stalled or erratic output, current limiting, supply sag or resets, unexplained current or temperature rise, abnormal sound, wobble, rubbing, extrusion, loose fixtures, guard movement, odor or smoke. Isolate all sources, wait for rest and verify zero energy before access. Preserve the readings. Diagnose and repeat the disconnected gates before retrying.

## Comparison log

Record the baseline and coupled tests at the same actual voltage, waveform and observation interval. For each direction, calculate revolutions per minute as 60 × turns / seconds measured over the stable portion. If there is no stable portion, report angle and elapsed time. Compare the change in steady current and speed with stage A. Use the same instrument and sampling bandwidth. A visible input turn should give a matching output turn once engagement settles. Check for cumulative phase drift after stopping. Camera timing includes control and gearbox delay, so it cannot establish mechanical backlash by itself.

| Stage | Command and duration | V at servo, A peak / steady | Input and output angle, stop | Temperature, sound, marks | Result |
|---|---|---|---|---|---|
| A neutral / + / − | Pending | Pending | Pending | Pending | Hold |
| B neutral / + / − | Pending | Pending | Pending | Pending | Hold |
| C neutral / + / − | Pending | Pending | Pending | Pending | Hold |

**Accept for further unloaded development only** if both directions and neutral repeat through C, no unintended motion or relative slip is observed within recorded resolution, measurements stay inside the predeclared bounds, there is no unexplained change from baseline, clamps and screw marks remain aligned and the disconnected inspection finds no creep, cracking, migrating inserts, loss of fit or extra drag. Record an ambiguous result as inconclusive. Keep load, wheel inertia, powered vehicle, endurance and child-use evaluations separate.
