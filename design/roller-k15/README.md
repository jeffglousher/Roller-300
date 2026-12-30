# Roller K15 · One cover and a continuous base

**Selected unpowered trial** · [Top and bottom together in Bambu Studio](pair/K15-holder-only.3mf) · [Saved slice](pair/K15-holder-only.gcode.3mf) · [Fit card](PRINT.md) · [Measurement sheet](measurements.csv) · [Parts and jobs](register.json)

[Native holder](detail/K15-holder.limo) · [Complete Roller with all 29 views](roller/Roller-300-K15.limo) · [Inspection gallery](review.html) · [Cap STEP](roof/cap.step) · [Coupon STEP](flush/frame-coupon.step) · [Whole frame STEP](flush/frame.step)

![K15 installed drive, with one cap on the right and the short servo strap on the left](roller/drive.png)

## Design decisions

The frame was already one connected solid. K15 replaces the rail cavities, middle fork and bottom arch with a continuous flat-bottomed body. Use 15% gyroid and four walls in PETG. The remaining low step is part of the servo bed. During stationary wheel-center removal the hub can retreat 0.60 mm until it meets that face. This keeps the servo from acting as a thrust bearing. No torque stop. The servo strap remains independent so the case can be freed without opening the bearings.

One cover locates both 6907 bearings, still 31 mm apart. Four M4 × 20 socket screws enter vertically with flat washers. Keep the existing M4 side slots, including the two for the servo strap. They restrain the flats against turning. Hold the nuts until the screws catch, then catch them again during removal. The same six hardware sets serve one drive. No heat-set inserts needed. Changing to inserts would require a measured insert and pilot, a revised grip and a fresh pull-out trial.

The cover prints on both flanges. The Ø55.20 circular seat arcs continue 45° above each side of the split line, then tangent surfaces climb at 45° to a 4 mm flat. This leaves a clear pocket above each bearing. Side arcs and upper shoulders limit lift. At the two ends, Ø50.40 arcs retain the outer rings by 2.30 mm radially on their circular portions. The inboard wall is 2.40 mm thick and recessed 0.80 from the frame end. Fit the 3.20 mm wall flush on the wheel side. Check both contact patches and actual seals. The original through saddle remains free of lower lips. With the cover off, hold the complete assembly.

## Print review

| X2D job | Sliced mass | Predicted time | Profile cost |
|---|---:|---:|---:|
| [Changed parts only](pair/verified.json) · cover then half-frame | 168.30 g | 5 h 30 min 49 s | $2.35 |
| [Full fit set](pack/verified.json) · five jobs, reused nut and fork | 239.22 g | 9 h 54 min 29 s | $3.41 |

The full set adds 22.20 g and 44 min 50 s over K14. The flat half-frame accounts for 14.16 g of the increase. The new cover and unchanged hub job adds 8.03 g. Compare totals before rounding. No support or tower extrusion, no warnings on the selected plate. The X2D 0.4 mm profile uses 0.20 mm layers, four perimeters, 15% gyroid, five top and three bottom layers, 3 mm outer brims, textured PEI and PETG Basic. No print submitted.

Inspect the two separate flange footprints for curl. The cover joins at the roof. [Layer checks](bridges.json) count positive bridge moves. At layer 45 the first top skin under the washer areas spans internal infill. Layer 169 closes the end reliefs and 186 closes the middle. There the longest bridge move is 7.74 mm including anchoring across the 4 mm opening. Check the top skin at 213. The side nut roofs on the bottom part close at layers 323 and 374, with 10.47 mm maximum bridge moves over 7.4 mm slots. A tagged bridge move over infill is not a measurement of free span. Reject droop into pockets, lifted flanges, split seams and first-layer flare in the bearing seats.

Use the holder-only plate with the existing K14 drive. To build from scratch follow [the staged card](PRINT.md) with [01 servo and gauges](../roller-k11/plates/01-Servo-and-fit.3mf), [02 TPU](../roller-k14/plates/02-TPU-gyroid.3mf), [03 center and spacer](../roller-k14/plates/03-6907-spacer-center.3mf), [04 cover and hub](jobs/04-6907-cover-hub.3mf) and [05 frame](pack/05-6907-half-frame.3mf). Each has a matching saved slice in the register. Choose one route to avoid duplicates.

## Checks and limitations

- The [native assembly](roller/views.json) has 53 bodies after retiring one cap per side. All named views retain their original names, cameras and corresponding offsets. [Reopen](roller/reopen.json) shows zero feature errors. The [cover](roof/build.json) and [frame and exact center cut](flush/build.json) replayed and exported as single closed meshes. View 03 shows the unpowered trial. View 28 shows the cover lift. Hardware assemblies in exploded views are grouped envelopes. Nuts actually slide sideways.
- [Installed check](scan.json) screened 1,275 full pairs and 190 coupon pairs by bounds with 0.501 mm padding. It ran 53 self controls and 178 distinct intersections (156 full candidates and 48 coupon candidates, 22 additional). Two existing smooth servo proxy overlaps remain at the Ø5.90 spline versus Ø5.70 pilot, as documented in the [original mating check](../roller-k11/mating.json). Thirty unconfirmed hole projection warnings remain. No new installed overlap. Confirm the teeth and factory center screw on real hardware. Empty topology alone does not prove positive clearance.
- 249 native operations include positive and rejection controls. [Seat and travel](retention.json) checked the Ø55.18 through gauge, both end lips, vertical drop, removal and the parking face at 0.59 clear and 0.61 blocked on both sides. [Coupled service and chassis](service.json) verified the ear, adapter and motor envelopes, unchanged central ±42 mm, exact half reassembly, and the four retained chassis reference solids. The [driver and nut corridors](entry.json) and [cover lift and wheel pull](pull.json) use filled bounds. Remove the full wheel before opening the cover. The legacy tray and hood are installed checks only. Remove obstructing enclosure parts before servicing. Electronics, cable routing, new pack placement and docking remain separate.
- [Bearing lift](lift.json) on both nominal gauges cleared 0.13 mm up and 0.09 sideways, intersected at 0.16 up and 0.12 sideways. The nominal upward limit at the tangent faces is about 0.14 mm versus 0.10 for a circular crown. These are geometric probes. Test the real rings for rattle, rocking, local contact stress, seal rub, axial walking, and creep at the thinner lip and screw seats. Verify load direction and PETG layer adhesion before considering powered use.
- Shoulder span stays 41.00 mm against 41.30 between fixed stops. Measure pocket float independently of bearing play. Reject preload or over 0.30 mm pocket motion. Nominal overall width stays 296.60 mm. Per side allocate 0.30 pocket, 0.15 internal play, 0.40 location, 0.35 runout and 0.20 print and joint variation. This budgets 299.40, with 0.60 left to 300. Keep the individual limits and check 149.90 per side and 299.80 overall on a complete vehicle. The first article is a disconnected one-side fit only. No physical fit, strength, fatigue, quietness or child-use qualification.

## Excluded experiments and reproducibility

The first inverted cap bridged under the washers and intersected the retained tray in [the scout](scout.json). The pitched replacement clears it. An early merged floor at Z100 [blocked the through gauge](seat.json) on both hands. The selected floor ends at Z95.4 and passed the identical check. The [initial reversal hypothesis](crown.json) was wrong. The pitched side recedes from the tray. [Independent corner and shift controls](lift.json) show both orientations clear nominally. Use the recessed side toward the servo for the intended margin. Bambu rejected the first combined layout in holder-only with object conflict −63. The wider layout in pair passed. Folders holder, plates, review, bed, trial, final and holder-only are historical experiments or intermediate sources. Use only the projects and models linked above.

Run `py -B check15.py`, `py -B duo15.py`, `py -B slice_flush15.py`, and `py -B bridges15.py` here for retained checks. Native authoring and inspection scripts require fresh destinations. Roller mechanical retains these files under 64 MiB until superseded and unreferenced.
