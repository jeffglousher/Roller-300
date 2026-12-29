# Roller · What sits under the two bearings?

[Step through the assembly](review.html) · [Native comparison](native/Bearing-order.limo) · [Smooth fit coupon](print/gauge.3mf) · [K9 cutaway](../roller-k9/section/K9-bearing-section.limo)

**29 December 2026 · PETG fit review.** Try the smooth K7 seat first. The word “Chrono” was ambiguous. There is no confirmed requirement for knurling. The K9 relief was an experiment. The existing [K7](../roller-k7/README.md) and [K9](../roller-k9/README.md) assemblies and registers remain intact. The comparison file contains two alternative shafts at the same origin. Select one saved view at a time. The 13 views are for review only.

## Three different shapes

1. **Under each bearing** the K9 shaft has 12 broad, shallow flats cut into a Ø35 cylinder. The remaining full-diameter arcs are 2.89 mm wide. Their combined length covers about 31.6% of the circumference along the straight sections. The flats recess 0.28 mm radially, so a caliper across opposite flats reads 34.44 mm. The smooth band in the middle centers the inner spacer. All three regions are integral PETG.
2. **Beyond both bearings** the 25 mm rounded square transfers torque to the wheel through the TPU for AMS liner. Its maximum corner diameter is about 30.38 mm. Both bearing bores slide over it and the Ø24 thread. In the [native inspection](contacts.json), the ends of both shafts fit inside a Ø30.5 cylinder and exceeded a Ø30.0 cylinder. A Ø35 cylinder cleared the aligned bearing and spacer bores. This leaves about 2.31 mm radial room at the square corners, falling to zero nominal allowance on the bearing seats.
3. **Under the whole assembly** the [dark blue saddle](../roller-k9/review/caps.png) is part of the frame. The two removable caps above it use four M4 × 20 socket screws. The end lips retain the outer rings. Both spacers are loose rings until the stack is assembled. The simplified gray bearing shapes omit balls and seals.

## Assembly order

Slide from the threaded wheel end toward the servo. Each drive uses two sealed 6007-2RS bearings, 35 × 62 × 14 mm. The two spacers nest in the **same 7 mm gap**. This makes a 35 mm stack with bearing centers 21 mm apart. Dimensions below are outward from the vehicle center plane on either side.

| Position | Part and function |
|---|---|
| 89–103 mm | Bearing A seats against the gold Ø41 shoulder at 89 mm. Its center is at 96 mm. |
| 103–110 mm | The orange inner spacer touches only the inner rings. The larger blue spacer surrounds it and touches only the outer rings. |
| 110–124 mm | Bearing B seats against both spacers. Its center is at 117 mm. The rounded square starts at 124 mm. |
| Beyond 124 mm | Fit the lined wheel, hand-seat the printed nut, then slide the flat pin through the aligned ports. Stop if they miss. |

The shoulder and wheel retain the inner stack. The pin limits nut rotation. The outer rings and outer spacer have 0.30 mm nominal total axial float in the housing. Check actual spacer widths and seal clearance. Support the hub during wheel removal. The wheel-side stop disappears when the wheel comes off. The [K9 service check](../roller-k9/motion.json) found contact with a stationary input cushion at 0.36 mm inward movement. Keep the servo disconnected and undock before refitting if there is a risk of pushing the hub into it.

## PETG review

| Part | Evidence and decision |
|---|---|
| Bearing seat | Smooth K7 gives a continuous cylindrical surface and removes sensitivity to the small relief. K9 gives less area at full diameter. Both have Ø35 nominal against Ø35 nominal. Neither guarantees grip or actual contact area. |
| Spacers | Inner wall thickness is 2.85 mm. Outer wall thickness is 3.25 mm. Both have 7 mm axial depth. Measure actual spans and check for a warped face or seal rub. |
| Square and thread | PETG square measures 25 mm across flats. The printed thread has 3.2 mm pitch and 1.15 mm radial depth with a nominal Ø21.7 root. Thread runout, seating phase and layer strength remain test items. |
| Split pin | Legs are 1.60 mm wide, tips taper to 1.30 mm. The [pin path check](pin.json) matched the selected K7 print exactly. A straight leg section crosses four extrusion paths on layers 2–15 and three on layers 1 and 16. At 0.357 mm from each extreme tip there are only two centerline crossings on layers 2–16 and none at that exact station on layer 1. Bead width extends beyond the centerlines. Inspect the tips and root after insertion and removal. The modeled catch transfer margin is only 0.071 mm. |

**Suggested first print.** [Smooth coupon](print/gauge.3mf), 16.17 g, 44 min 43 s. It is a 38 mm native cut of the K7 shaft including 3 mm of shoulder. Print shoulder down. The [K9 comparison](../roller-k9/print/gauge.3mf) costs 16.11 g and 45 min 12 s. The full shaft estimates are 36.71 g smooth and 36.65 g relieved. Both coupon profiles use Bambu PETG HF, X2D 0.4 mm nozzle, 0.20 mm layers, four walls, 15% gyroid, support disabled and a 3 mm outer brim. Confirm the actual spool. The [smooth slice](print/plates.json) has no support moves or warnings. Bridge classifications occur at layers 11 and 186. Inspect these areas after cooling.

Measure at several heights and angles. Try each bearing alone by hand from the free end and test removal. Stop on jamming, shaving, rocking or looseness. The loose coupon has no wheel-end retention. Keep it shoulder down. For the pair test, use the two 7 mm spacers from folder 04-drive in the [existing pack](../roller-k9/Roller-K9-projects.zip). Check seating and free rotation. Reject any ring slip under load testing before use. [SKF fit guidance](https://www.skf.com/africa/en/products/rolling-bearings/principles-of-rolling-bearing-selection/bearing-selection-process/bearing-interfaces/selecting-fits) explains the risk of creep and the effect of shaft material. The coupon cannot prove loaded retention, fatigue, noise or child safety. Nothing has been printed or powered.

## Checks and custody

[Native coupon](coupon/coupon.limo) · [STEP](coupon/gauge.step) · [STL](coupon/gauge.stl) · [Desktop reopen](native/reopen.json) · [Smooth toolpaths](trace.json) · [K9 toolpaths](../roller-k9/trace.json)

The 51 fresh native operations include 29 nonempty controls. Two-way subtraction checks the smooth coupon against the actual K7 cut. The slicer replay matched the smooth coupon path hash. On 111 sampled layers the smooth outer wall centerline spread was at most 0.019 mm across 24 rays per layer. K9 retained at least 0.267 mm crest-to-flat separation. These are modeled toolpaths only. Run `py -B design/roller-bearing-review/verify_review.py` to verify the [bindings](bindings.json) and evidence. Roller mechanical retains this local comparison under 12 MiB until superseded and unreferenced.
