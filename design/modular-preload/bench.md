# M4 unpowered trial record

**Status · Unmeasured.** One drive only. Keep the servo disconnected. No printer job, support, powered motion, load test or child use authorized by this record. Use the [M4 register](register.json) and [assembly order](README.md). Stop at the first failed gate. Change the local fit and repeat the small sample before a larger part.

Record the date, operator, caliper and indicator resolution, bearing and fastener lots, case variant, nozzle and plate, materials and condition, profile, orientation, part IDs, photos and any post-processing. Compare prints after cooling. Keep raw as-printed and cleaned dimensions separate. A brim must be removed without changing a functional face.

## Small parts first

1. Measure both 6007s and verify seal, chamfer and shoulder contact, OD, ID, race widths and axial play. Check the actual spline, case ears, cable bend, center screw and all hardware and tool envelopes. Start with the [earlier bearing and fastener gauges](../modular-drive/coupons/coupons.limo). Try Ø62.3 and Ø34.8 before progressively closer Ø62.2/62.1 and Ø34.9/35.0. Check AF10.35 head fit, AF5.85 nut fit and the M4 foot opening. Stop if the intended journal or seat binds, rocks or scores. The gauge ladder is separate from the grams below.
2. Slice these four separate samples using the orientations below, preserving support-off settings. Recheck the profiles if any setting changes. The [wheel end and paired key samples](receiving/receiving.limo) total 13.53 g. The [washer land](land/land.limo) adds 9.14 g. **22.67 g** total. Only the first 7 mm of journal above the square is represented. The key pair is 14 mm long and omits the tread-stop ramp.

| Sample | Bed · g | Check | Reading and decision |
|---|---|---|---|
| [Wheel end](receiving/wheel-end.stl) | PETG Ymax · 11.40 | Actual 18 mm AF plug, Ø35 journal, Ø8 tie passage | Pending |
| [Rim channel](receiving/rim-key.stl) | PETG Ymax · 1.41 | Channel 6.4, key slides along axis | Pending |
| [Small tread key](receiving/tread.stl) | TPU Ymin · 0.72 | Rib 6.6, no rolling, peeling or side click | Pending |
| [Washer land](land/washer-land.stl) | PETG Ymax · 9.14 | Flat bearing face after overhang layer 30, washer and actual socket pass | Pending |

3. Trial the [liner](elastomer/liner.stl) first in the [receiver](socket-e/receiver.stl) with the wheel end. Then use the [input cushion](elastomer/cushion.stl) with the [unchanged adapter](../../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.stl). With the gauges these four production pieces make **73.16 g**. Try the real bolt in the receiver before inserting the cushion. Neither coupon replicates the complete M6 clamp length. Check the adapter center screw on the actual unpowered servo separately. All geometry in this paragraph can be screened without a large wheel.

| Interface | Measure relaxed first | At full engagement and after removal |
|---|---|---|
| Output | Plug / liner ID / OD / pocket across both pairs of flats, target 18 / 17.8 / 23.1 / 23 | Pending |
| Input | Peg / cushion ID / OD / pocket, target 14 / 13.8 / 19.1 / 19 | Pending |
| Center tie | Head AF, height and fillet, shaft length and thread reach, washer OD and thickness, nut height and socket OD | Pending |
| Servo | Spline, head and recess, threaded depth, adapter seating, wire clearance | Pending |

For each opposed pair of flats, calculate radial squeeze as half of (sleeve OD − sleeve ID − pocket AF + plug AF). Target 0.15 mm. Reject a free gap, rolling edges, shaving, unseated faces, axial extrusion into the bolt or bearing, drag, visible side loading or forced insertion. Record insertion and withdrawal force if measurable. Mark both sleeve edges to reveal migration. Inspect the center reliefs and reseat after removal. Do not use the bolts to force the fit. A larger gap on one side may indicate misalignment. Establish an acceptable force range with the actual hardware before releasing a fit.

## Measure play independently from compliance

- Mark the adapter, receiver, wheel plug and tread. Start with the adapter restrained independently of servo gears. Test one joint at a time. Use a temporary pointer with measured lever radius and a fixed indicator. For small rotations, multiply pointer displacement by 123 divided by pointer radius for equivalent travel at the tread. Record the indicator resolution in the same units.
- Approach zero from each direction with the same small hand-applied force measured at the same radius. Record the force, radius, displacement as force crosses zero, displacement at equal opposite force, and residual displacement after unloading. Repeat three times after reseating. Check the zero-force intercepts for free motion and the slope under force for compliance. TPU hysteresis and friction can mimic clearance. Record uncertainty and any click or slip. Never report zero below instrument resolution.
- Repeat with both joints, then the full clamped drive and tread once those parts pass. Compare with the actual servo output separately at rest. Avoid forcing the gearbox. Repeat after a recorded dwell and again after removal and reinstallation. Reject distinct dead travel, a click, permanent rotation, displaced sleeves or a change that grows with cycles. Loaded torsional stiffness and life remain open.

| Trial | Radius / force / resolution | Reversal gap and loaded travel | After unloading / dwell / refit |
|---|---|---|---|
| Output alone | Pending | Pending | Pending |
| Input alone | Pending | Pending | Pending |
| Drive with restrained adapter | Pending | Pending | Pending |
| Unpowered servo and assembled wheel | Pending | Pending | Pending |

## Bearing trial, then full fixture

Check the reinforced carrier and cap before printing the wheel or spine. Match the measured race and spacer spans. Prove drift access and disassembly. Confirm both bearings turn freely when the center clamp is applied. Check the capture flats for permanent marking and rotation. The short samples cannot establish full-stack endplay. Repeat with the actual assembled wheel before accepting.

| Gate | Requirement | Reading / photo |
|---|---|---|
| Outer stack | 0 to 0.30 mm movement, no preload or seal contact | Pending |
| Bearing contribution | Measure separately, 0.15 mm allocated | Pending |
| Wheel | No journal splits or warping, washer bears flat, no plug bottoming, locking element fully engaged | Pending |
| Tread | All six keys engage full length, no lifting or rolling, retaining screws captured and removable | Pending |
| Registered feet | Proposed ≤0.10 mm resultant at both engagement ends before and after clamp and refit, no drag | Pending |
| Travel | Cartridge 64 mm, motor 110 mm, tread 40 mm. Catch sleeves, nuts and washers. Verify reverse assembly and actual cable path. | Pending |
| Runout and width | 0.35 mm lateral runout allocated. Every point ≤149.90 mm from datum at both endplay limits through a hand turn. Overall ≤299.80 when both sides exist. | Pending |
| Final | Record cracks, nut movement, tool contact, creep and remaining risks. Keep all powered or child-use gates separate. | Hold |
