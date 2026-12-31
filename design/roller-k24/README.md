# Roller K24 · Two drives on one production frame

> This study uses wheel centers. For wheels that support the unloaded frame, use [K26](../roller-k26/README.md).

Use the [editable Bambu projects](Roller-K24-X2D-projects.zip) and [bench card](PRINT.md) for the disconnected mechanical trial. [CAD review and print layouts](review.html) · [Native assembly](review/Roller-300-K24.limo) · [Assembly register](register.json) · [Run list](plates.csv) · [Blank inspection sheet](checks.csv)

This route replaces the earlier one-side print sequence for this test. Keep the one-piece [K21 frame](../roller-k21/core/frame.step) and both complete drive stacks. Exchange the Ø246 mm wheels for two identical Ø50 × 16.3 mm center coupons cut from the wheel geometry. Each uses the real output liner, hub shoulder, nut and through-pin interface. The [two-way subtraction](../roller-k23/roll.json) checks the center cut. No change to motor mounts, bearing separation, lid pads, carrier screw pattern or electronics. No joined half-frames or throwaway chassis. Battery hardware, lower structure and electronics are omitted.

## Print choice

| Starting point | Projects to run | Filament | Machine time | Material |
|---|---|---:|---:|---:|
| Nothing accepted | All six in order, 05 twice | 435.49 g | 18:26:14 | $6.22 |
| First adapter and gauges accepted | Skip 01, 05 twice | 412.25 g | 16:43:47 | $5.90 |
| One complete matching coupon side accepted | Use the transfer list below | 295.47 g | 11:28:26 | $4.20 |
| Frame alone | 02 only | 171.89 g | 5:26:37 | $2.40 |

- [01 Fit and adapter](../roller-k20/fit/K20-fit.3mf) supplies one adapter and three gauges. Only skip if all fit and the adapter is available. A physical check of the servo teeth and center screw is still outstanding.
- [02 Full frame](../roller-k21/chassis/K21-chassis.3mf) is one piece, 83 × 255 × 51.2 mm. Flat at 45°, it occupies X/Y 5.67–250.33 mm including the brim. Leave it centered. The [saved frame slice](../roller-k21/chassis/K21-chassis.gcode.3mf) is for inspection.
- [03 Hub and fork](../roller-k20/lock/K20-lock.3mf) and [04 Second hub and adapter](../roller-k23/repeat/K23-repeat.3mf) each include a practice pin. [05 Side](side/K24-side.3mf) combines four parts and supplies the fresh installed pin. Print it twice. [06 Both TPU sets](flex/K24-flex.3mf) makes both pairs in one run. Review [05 toolpaths](side/K24-side.gcode.3mf) and [06 toolpaths](flex/K24-flex.gcode.3mf).
- **Transfer only** if one matched drive complete with its lid, both inserts, center and release fork has already passed. Run 02, 04 and 05 once each, plus the [single-side TPU pair](../roller-k14/plates/02-TPU-gyroid.3mf) and [a fresh first pin](../roller-k20/pin/K20-pin.3mf). Retire the practice pins. Keep the earlier half-frame off the build. The ZIP covers the from-scratch route, so the two alternate jobs are separate.
- Together the standard jobs produce **19 installed prints** and six aids, including two practice pins. The frame is shared. Per side install one adapter, small TPU cushion, threaded hub, inner spacer, wheel liner, wheel-center coupon, printed nut, locking pin and lid. The two 6907-2RS bearings straddle each spacer. The four bearings, two servos with factory screws, twelve M4 × 20 socket screws, twelve washers, twelve plain nuts and measured shims are real parts. The optional fixture adds four M4 × 12 sets. Confirm inventory. Only one servo is recorded as owned.
- The seven-run plan saves five bed clears between jobs and 26 min 40 s against twelve separate jobs for the same parts. Compared with building two full wheels directly on this frame, the coupons defer **579.49 g and 15 h 35 min**. The comparison uses the same gauges, hubs, frame and inserts plus the saved separate spacer, pin, lid, wheel, ring and tire projects per side. Going on to full wheels after this test adds 603.75 g and 16:22:24 including two fresh pins. Retain the eight remaining M4 × 20 screws and nuts for the rings if all 20 sets are present.

## Evidence and limits

[The native reopen](review/reopen.json) retained all 36 earlier views and the original 51 features. One rotated copy adds the opposite wheel center. Views 37–40 show both installed drives, lifted lids, the uncovered stack and the bare frame. Reopened with 52 features, 40 views and zero scene errors. Use view 37 for this build. Earlier views include alternative parts. The hardware bodies are envelopes. The actual servo center screws, shims, wiring and bench stand are outside the model.

[The installed check](scan.json) screened all 666 pairs among 37 visible bodies. For 98 pairs within 0.501 mm by bounding boxes, independent native intersections yielded 96 empty results and **two unresolved servo/adapter overlaps**. All 12 close pairs involving the coupons were empty. The Ø5.70 mm pilot intersects each smooth Ø5.90 mm spline representation. Check the real tooth profile, seating depth, screw clearance and engagement before committing the larger prints. All 37 self-intersections were positive. Source metrics, history and input files were checked again. The broad-phase padding is a screening distance. Empty intersections allow touching and do not assign clearance.

The 295.8 mm nominal outside span is set by the hub and nut faces. Allow 4.2 mm total for all outward errors together. As an allocation, even charging the full 0.30 mm pocket travel on each side leaves 3.6 mm combined for frame error, bearing internal play, print variation, runout and measurement uncertainty. Budget actual measured excursions once. Check the assembled worst case against 300 mm. Recheck with the eventual full tires. The coupon result does not establish finished wheel width.

### Installation and service

The full-frame checks below use the actual STEP inputs in separate scratch projects. Each has positive controls and a final comparison of source metrics. The earlier [motor and input path](../roller-k21/drop.json), [matching sample cuts](../roller-k21/sample.json), [liner insertion](../roller-k14/dock.json), [full-wheel reference](../roller-k23/roll.json) and [optional fixture checks](../roller-k23/bench.json) are separately bound to their unchanged sources.

| Check | Native operations | What to do with the result |
|---|---:|---|
| [Outer rotation and lift](outboard.json) | 28 | Allow a Ø60 sweep at the nut and pin. The pin extends beyond the Ø50 center. The installed nut obstructs withdrawal as intended. |
| [Stack entry and removal](entry.json) | 38 | Keep the axis centered. Support the bare hub. The parking face clears at 0.59 mm inward and interferes at 0.61 mm. |
| [Lid closure](closure.json) | 58 | Align 12 mm high. A 4 mm axial error at 10.5 mm or 3.3 mm lift contacts a race despite clear guides. |
| [Fastener corridors](fasteners.json) | 86 | Side-load the nuts, hold them until engaged and use a straight driver from above. Keep the working area clear. |
| [Lock and release](locks.json) | 51 | Release both catches with the fork and allow 52 mm to extract the pin. Clocking and real PETG spring recovery remain fit checks. |
| [Seats and shims](seat.json) | 31 | Check the outer race lands, lid seats and actual shims. A 0.10 mm high servo or shim obstructs closure. |

The swept envelopes cover the stated rigid motions. They exclude real wire flex, hand dexterity, print errors and compliant snap or spline behavior. The [thread mesh study](../roller-k20/release.json) applies to these same meshes in nominal phase. It does not guarantee the three ports coincide with the nut seated. Reject a misaligned pin at the natural seat.

### Print review

The [frame and lid toolpaths](locations.json) show all four pad perimeters on layers 206–216 and lid sockets on 138–155. The six washer transitions have alternating passes. The underside of the inverted lid has 173 first-layer bottom-surface crossings along its centerline. A diagonal pad edge was split across neighboring moves. The verifier now tests their combined coverage and rejects gaps. Both [side](side/verified.json) and [insert](flex/verified.json) projects are checked against the source meshes, the sequential toolpaths and the saved profiles. The 21 mm spacer is thin enough for walls and gap fill to occupy its section. The frame and lids have actual sparse infill. Both TPU pairs have sparse paths with the original two-wall 35% and 45% presets.

No support or tower material and no reported slicer warnings. The [bridge screen](bridges.json) compares straight extrusion centerlines with the previous layer. The lid's 64.64 mm bridge move crosses 19 earlier paths. Its largest interval is 5.44 mm. Other inspection priorities include the center at layer 45 and the frame at layer 252, with intervals of 14.80 and 13.00 mm. These are object-local path diagnostics. Bead width, arcs, actual anchoring, shrinkage, sag and adhesion require a print check.

**Hold power and floor testing.** The pins, printed threads, thin ear floors, lid crowns, clamp creep and frame stiffness remain structural risks. A dual coupon trial can check alignment, retention, access, gear drag and coupling take-up. It cannot establish the full wheels’ inertia, tire traction, start/stop response, rolling stability, noise or child suitability. External CyberBrick integration remains separate and unqualified. No printer submission or power operation.

### Recheck

Run `py -B check24.py` and `py -B -m unittest test_check24` here. For independent project checks run `py -B plate24.py`, `py -B flex24.py`, `py -B locations24.py` and `py -B bridges24.py`. The recording and authoring commands require new destinations. Mechanical retains this directory under 36 MiB until superseded and unreferenced. Prior studies and electronics remain separate.
