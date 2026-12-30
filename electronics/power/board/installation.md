# E04 Rev C · Installation and protection plan

**One removable power assembly per Roller.** Keep the regulated sources, battery monitor and signal routing together. Carry the pack fuse, master and the drive interrupter on the vehicle. Retain one-shot secondary fuses for evaluation. A failure of individual lead protection or single-wheel fault handling requires a design change before powered release.

[Power board](README.md) · [Wiring diagram](../../hub-r09/power-trace.html) · [Connector pinout](connectors.csv) · [Two-vehicle harness list](harness.csv) · [Limo model](mount/Rear.limo) · [Mount STEP](mount/Bracket.step) · [Clearances](mount/fit.json)

![KiCad front view. Brain across top, battery and cutoff at left, wheels along bottom.](top.png)

## Assembly and access

Hold the assembly with the components facing you from the rear of the vehicle. Keep the battery isolated and remove it from the work area during fitting.

| Edge | Connectors in order | Purpose |
|---|---|---|
| Left, top down | J2 · J4 | Protected 3S input and external drive cutoff loop. J4 carries battery positive on both sides of the switch. |
| Top, left to right | J1 · J7 · J8 · J3 | FC POWER, IN1, IN2, PI PWR. The USB plug exits upward. The other three leads pull toward the technician. |
| Bottom, left to right | J5 · J6 | LEFT and RIGHT wheel plugs. Same pin orientation as the inputs. The middle contact supplies drive power here. |
| Right | Clear | Grip and service access. Avoid routing loose wiring along this edge. |

The top and bottom JR rows are 48 mm apart. The inputs are marked **S x −**. Leave both positive conductors out of the input leads. The bottom row is **S + −**. These headers are unkeyed. Label both ends, restrain each group separately and verify orientation before connection. J1 and telemetry both use GH6. Keep telemetry captive in R09. Retain the existing [misconnection tests](../../hub-r09/cables.md#six-pin-lead-reach).

### Rear bracket

![Limo CAD study with K9 frame and allowances for the brain, battery and mated plugs](mount/installed.png)

The proposed open carrier sits vertically behind the frame, clear of the low battery allowance. [Rear view](mount/ports.png) shows the eight rigid plug gauges. Orange marks battery and cutoff, blue marks the brain, and green marks the wheels. The [mount](mount/bracket.png) is a single candidate print. The installed view uses the K9 frame STEP and simplified R09 and battery volumes. It omits wheels, loom, fasteners and any final enclosure.

- Map board STEP coordinates to chassis millimetres with **X = −57 − z, Y = 43 − x, Z = 132 + y**. X points forward, Z up. The PCB spans Z132–188. Four 3.2 mm holes on a 78 × 48 pattern sit on 8 mm posts. A 3.2 mm web plus 6.8 mm standoff keeps solder tails off the support. The central opening is 68 × 40 mm.
- Plan four M3 × 12 machine screws, four 0.5 mm washers up to 7 mm OD and four M3 nuts per vehicle. Measure these before printing. The 5.9 mm across-flats rear pockets are 2.7 mm deep. A 2.4 mm nut seated against the pocket floor leaves about 0.2 mm nominal engagement beyond the nut. Verify printed fit, full thread engagement, screw-head access, insulation, vibration retention and PETG creep. Fastener gauges represent the heads only.
- Two proposed 3.6 mm chassis holes on 92 mm centers at **Y ±46, Z160** meet the two-fastener planning target. Their axis is parallel to X. The mating supports have not been designed into K9. Do not drill the frame. Keep the two ears removable for battery service. Treat ear stiffness, strain relief and the mating bracket as mechanical interfaces still to close.
- Install nuts and electronics on the bench. Check for shorts and verify each cable separately. With the bracket off, fit and secure PI PWR first. Fit the other three brain leads, bring in the module, then secure the two ears after matching mounts exist. Dress the two servo leads separately from the battery loop. Confirm the battery and its tray can be serviced with the module removed. Battery connection and powered tests remain on hold.
- For service, isolate and disconnect the source first. Release restraints and operate latches at the housing. Allow 15 mm of straight travel per plug. Remove the module before battery lift or a constrained USB withdrawal. Never pull on wire insulation.

### Fit evidence and limits

The [native replay](mount/fit.json) passed all 14 close pairs without interference. The JR gauges include individual pin cavities. The initial solid plug blocks intersected the four intended pin rows. The revised check measures the surrounding bodies. These are deliberately simplified gauges. The USB gauge touches its receptacle at the mating face. A full tray bounding box incorrectly covered the open area. Separating the web and post boxes leaves a conservative 0.75 mm along the USB withdrawal path. The nearest two plug boxes are J1 and J7 at 1.3 mm. This is a housing gap, not room for a finger.

The static box screen against the [K9 poses](../../../design/roller-k9/review/views.json), [R09 seated parts](../../hub-r09/installed/assembly.json) and [earlier battery allowance](../../../design/roller-kit/revision.json) gives **2.5 mm to K9, 7 mm to R09 and 3 mm to the placeholder battery**. The older tray and hood are outside this K9 + R09 check. The full S31 enclosure has no fit approval. Confirm actual pack size, wire exits, bends, seam clearances and sway on both controller variants.

The seated rigid allowances stay 7.5 mm inside the nominal 123 mm wheel radius. A 15 mm upward pull of the USB boot projects **4.89 mm past that radius**. This is an open-service operation. The result is a radial envelope crossing between the wheels, not a detected collision with a wheel. No print or chassis edit has been released.

## Fuse and cutoff decisions

F1–F4 are soldered [Littelfuse 467 thin-film fuses](https://docs.rs-online.com/5485/A700000015737886.pdf) in 0603 packages. They open once. Do not bridge, uprate or replace them in the field. A failed branch means disconnecting the pack, identifying the fault and exchanging the module or having the board professionally serviced.

| Output | Part rating | Continuous screen at 25 °C | Example at 70 °C | Current for the 200% opening test |
|---|---:|---:|---:|---:|
| F1 · Pixracer | 1.5 A | 1.125 A | 0.90 A | 3 A |
| F2 · Pi and sensors | 3.5 A | 2.625 A | 2.10 A | 7 A |
| F3 · left wheel | 3 A | 2.25 A | 1.80 A | 6 A |
| F4 · right wheel | 3 A | 2.25 A | 1.80 A | 6 A |

The [fuse screen](fuses.csv) uses the manufacturer's 75% continuous factor and its additional 0.80 example factor at 70 °C. Temperatures are scenarios. The measured local temperature and actual load profile must set the final limit. At 25 °C the manufacturer allows up to five seconds at twice rating. A 3 A fuse does not interrupt precisely at 3 A. [U3](https://www.ti.com/lit/ds/symlink/tps54394.pdf) or [U4](https://www.ti.com/lit/ds/symlink/tps56628.pdf) may current-limit and retry before a branch fuse clears. A 7 A F2 opening test exceeds its converter's continuous rating. Check hot wire protection and time-to-clear with current-limited dummy loads. Do not count on one blown wheel fuse stopping both wheels.

**Resettable wheel protection.** The [rated-load and reset review](ratings.md) supersedes the earlier decision to defer reset. Plan two electronic breakers with hardware shutdown of both wheels on either fault. The fault outputs alone do not cover all short circuits. Check both power-good outputs and drive voltage, and require separate reset and arm actions. The mechanical breakers reviewed need extra access or wiring. Rev C still uses F1–F4 and cannot implement this behavior.

**F0 and the common stop remain separate.** Specify a replaceable DC-rated pack fuse close to battery positive before the master. Require upstream pack monitoring, voltage limits and a physical disconnect. Choose F0 only after confirming the pack's maximum voltage, prospective fault current, wire ampacity, interruption rating, inrush and time-current coordination. Keep the source side protected even with the master open. The XT30 connector and Q1 alone cannot replace F0.

The external drive interlock must interrupt the positive send and return loop at J4. Specify a normally open, de-energize-to-stop contact, verified status feedback and a latched inhibit after interruption. A simple closed jumper or regulator restart does not meet this requirement. Require loss of either controller, stale commands, an operator stop or loss of required feedback to remove drive. Keep both logic rails alive on a drive-only stop. Verify coast-down, residual charge and backfeed over both PWM leads. Reset requires neutral, an explicit reset and a new arm command. The external interrupter, fault detection and feedback wiring still need selection. E04 cannot currently detect or guarantee a paired shutdown after one fuse opens.

## Harness and power budget

[Route calculations](planning.json) use the new endpoints, R09 rear POWER restraint, Pi power opening and raised servo-lead exit. The centerline routes provide allowances between wire exits. They exclude mating lengths, added slack, shielding and latch travel. Compare the actual manufacturer length datum. Use factory-terminated leads throughout.

| Route | Planned centerline | Trial available wire | Check |
|---|---:|---:|---|
| J1 → POWER | 80.8 mm | 150 mm | Use a straight six-wire lead. Capture surplus before the final restraint. |
| J3 → Pi PWR IN | 134.9 mm | 200 mm | Screen a low-resistance 20 AWG power pair. Check the assumed 28 mm boot and 7.5–8 mm turns. |
| J7 → OUT1 | 168.0 mm | 250 mm | Exit via the side slot. Keep center vacant. |
| J8 → OUT2 | 214.5 mm | 250 mm | Use the outer route around the other PWM lead. Keep center vacant. |
| J5 and J6 → wheels | pending actual servo exits | 300 mm stock each | Capture all surplus clear of rotation. Avoid extensions. |

An initial PWM pair crossed. The updated four paths have at least 2.53 mm between modeled 4 mm bundles after sampling allowance. The static Pi centerline plus 2 mm radius clears the wheel circle by about 5 mm. This calculation checks the proposed wire paths against each other and the other power-module boxes. It does not resolve actual wire stiffness, extra service loops, movement, the insides of R09 or the external battery and cutoff routing. Measure the final lengths after those parts are selected.

- **Pi.** The measured layout length from F2 to J3 VBUS is 4.96 mm. At 2.1 A the nominal supply allows 31.5 mΩ to deliver 5.10 V. With 25 µm copper, 200 mm of 20 AWG wire each way and nominal cold F2, the [drop screen](pi-drop.csv) estimates 61 mV before return copper, plugs, heat and the rest of the positive path. At 2.5 A the low corner leaves only 11.9 mΩ for those losses to meet the 5.00 V floor. Reject 24 AWG for this trial. The no-load high corner still exceeds the project 5.20 V ceiling by 36.6 mV. Require measured load endpoints, tolerance closure and factory-selected feedback if feasible. If no fixed setting satisfies both, revise the feed. Do not raise the output blindly.
- **Controller.** Verify actual load on the original and Pro separately. Protect both GH positive and return conductors against poor sharing or a single open contact. F1 and the cable cannot be claimed as a 2.5 A Pixhawk source. Do not add bus-powered peripherals until tested.
- **Wheels.** Use the [3 A per wheel stall estimate](ratings.md#wheel-stall-planning) to review single and paired jams. The pair would request all 6 A of U4. A jam must stop both sides. Determine sustained demand and the breaker settings separately from loaded operation, starts, reversals, fault response and lead limits.
- **Heat and input.** Use the [component ratings](ratings.md) and the actual minimum protected bus voltage. The [older examples](loads.csv) assume 85% conversion efficiency and hypothetical currents. Exclude these rows from protection and pack sizing. Check thermal rise, Q1, U1, magnetics and leads with the actual enclosure and cutoff harness.

## Qualification sequence

Keep [P01–P19](../../hub-r09/power-tests.csv) open for both builds. No hardware operations are authorized by this study.

1. Confirm the pack, F0, master, cutoff contacts, reset logic, status path, mated plugs and bracket anchors. Check loss of a return path. Confirm current and thermal limits on the weakest harness element.
2. With power isolated, test lead mapping and orientation, wrong-plug reach, blade clearance, boot withdrawal, battery access and retention. Inspect solder tail and fastener clearances. Include full cable motion.
3. Under separate test authorization use a protected fixture and dummy loads first. Record branch current, scope transients at device contacts, time to inhibit, wire temperatures and converter response. Verify the healthy wheel cannot drive after a single fault and the logic supply remains available on a commanded drive stop.
4. Qualify the loaded Pi with USB camera, both light banks and Wi-Fi active. Verify FC telemetry calibration and total current against a meter. Require real wheel current and thermal measurements on a restrained fixture before any moving trials.

**Status** · Native layout and bracket study complete. Release remains blocked by the measurements and physical interfaces above. The original S31, K9, R09 native designs and their datums remain untouched.
