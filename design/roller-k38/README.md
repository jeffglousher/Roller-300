# K38 · Bearing seats, arch location and rear protection

[Full Limo-CAD assembly](Roller-300-K38.limo) · [Short editable fit plate](plates/sample/K38-sample.3mf) · [Receiving sheet](fit.csv) · [Parts and hardware](parts.csv)

**Unpowered fit candidate.** Use the K38 lower, lids and arches as a matched set. Start with the [four exact cuts](coupon/Samples.limo) from these parts. The previous [K35/K36 bare rig](../roller-k36/README.md) remains useful for comparison. Leave the K37 tire off. No job was submitted. No changes to the electronics, servo type or historical S31 file.

![Two arches above the lower, with the lids installed](review/joints.png)

The full file reopens with 92 features, 77 named views and zero errors. Start at **77**. View **71** shows both arches lifted, **72** exposes the bearing pairs, **73** isolates the housing, **75** looks up at the wear bar and **76** shows the lower body. The first 70 camera and visibility definitions are unchanged. Older views show substituted parts and omit later additions. Use their source files for old builds. The intermediate assembly under review omits the skid and is kept to reproduce the proofs.

## What changed

**The axle sits closer to the nominal center.** The [earlier review](../mechanical-review/README.md) found 0.13 mm of free downward displacement. Both halves now use R27.54 at each Ø55 bearing. The split is still at Z123. Lower arcs transition to 45° tangents and a 6 mm closing bridge. Depth is 35.947 mm, with 5.053 mm to the outside. The crown retains 0.22 mm of horizontal relief each way for lid alignment. The predicted vertical range at a centered race is 0.057 mm down to 0.040 mm up. The [native free-position checks](review/clearance.json) cleared each race at 0.05 down, 0.03 up and 0.03 sideways. Each ±0.10 X and Z displacement and the old 0.13 drop now penetrates a housing half.

The [first 99-query plan](review/races.json) aborted in its first block when triangulating the thin overlap at 0.10 down. No rows from it are accepted. The [replacement](review/recovery.json) separates the clear poses and axial stops from [positive solid witnesses](review/witness.json). For each direction a finite box is inside both displaced steel and the relevant housing, and outside the centered race. These are discrete rigid checks. The 0.04 radius gap is a **trial dimension**. Actual PETG size, first-layer spread, wear and bearing clearance can consume it.

![Drives and 6907 bearings with the lids lifted](review/seats.png)

Keep two 35 × 55 × 10 bearings per side, 31 mm centers at |Y| 88 and 119. A single 21 mm inner spacer sets the 41 mm stack. The lower stops are 41.30 apart, giving 0.30 maximum nominal axial travel. The upper ends stay relieved by 0.40. The servo clamp stays 20.16 wide and 40.50 high. Its zero nominal height allowance and the smooth Ø5.90 servo proxies against the Ø5.70 pilot remain receiving checks. No additional clamp gap or spline cut was assumed without measured hardware.

A single centered bearing passing does not establish the ≤0.10 mm coupling alignment target. At opposite seat limits, a straight axis extended from Y119 and Y88 to Y58 could be about 0.15 mm low even before print variation. This is a conservative extrapolation, ignoring restraint from the journals. Check both ends with reversing load. Keep the real servo disconnected and avoid using its shaft to straighten the hub.

**Both arches locate before tightening.** Each foot is 10 wide, 2.4 deep, with a 45° ramp facing the outer print face. At the seam its length is 9.4. Two 2.8 deep sockets in the seam-down lower give 0.40 tip allowance. Local X−51 has 0.16 per side along X, X+51 has 0.48 per side across the span. Both allow 0.16 in Y at a given section. The second arch rotates 180° about Z. The enlarged ears stay clear of the side nut routes. No new fasteners at the arches. [Seating tests](review/joints.json) cleared centered and diagonal ±0.14 placements, rejected ±0.23 across the span and ±0.30 axially, and caught a low seat. Check the full span physically for yaw, shrinkage, creep and cracking. The sample checks one close end only.

**A single replaceable PETG bar now contacts the floor first at the rear.** The [carrier](skid/Runner.limo) has two new Ø4.5 holes in the cross tie at X−103, Y±42. Two M4 × 16 socket screws enter from underneath with flat washers and plain nuts on top. Head faces are recessed 2.8 mm above the wear face. The bar stops 3 mm short of the rear plane. Before fitting the carrier, check the actual nuts and the Ø12 socket and Ø9 driver space. Replace the bar before screw heads become exposed.

![Orange contact bar below the carrier](skid/runner.png)

For the rigid 123 mm axle height and a flat floor, the lowest rear corner at X−110, Z18.8 reaches the floor at **10.82° rear-down**. The stop corners at X−116, Z30 then have **9.87 mm** remaining. [Native floor and service checks](skid/checks.json) clear at 10.5°, hit the bar at 11.3° and clear the carrier and heads at that angle. Further overtravel probes are controls. The 170 mm pack slide and dock gauges clear. This result concerns rear pitch. Actual resting angle, front impacts, lateral roll, deflection, strap friction, floor marking and dock compression remain open. The old estimated nose-down angle predates this revision.

## Bench sequence

1. Start with the sample. Check cooled parts for warp and bridge sag. Fit one foot without a screw and check the socket bottom stays clear. Fit the four bearing screws with side nuts and washers. Use real bearings, a hub and one inner spacer. Keep the jig unloaded. Compare drag before and after closing. Stop on interference, indentation, rocking, race creep, seal rub or preload. Do not scale the entire model to correct one fit.
2. On the complete housing, try the empty lids and arches without screws first. Remove arches and lids. Capture loose side nuts and offer the supported hub with bearings together vertically. Check both sides without motors first. Record axial float, journal fit, two-station center movement and endplay. Accept 0–0.30 mm without binding and at least 0.15 mm parking gap throughout travel. The native parking controls clear 0.59 inward and hit at 0.61.
3. Check both real spline fits by hand, then the factory screws. Reject bottoming or forced engagement. Test the [K28 TPU for AMS inserts](../roller-k28/README.md) individually and mated. Keep the 0.05 relief per internal face. Lower the coupled stack vertically, lead clear. Seat each lid level. Engage four bearing stations diagonally, then two servo stations. Confirm case restraint without crush. Check both coupling ends and recheck the first side after tightening the second.
4. Fit arches over closed lids. Use two M4 × 20 sets each. Mount the bar on the carrier before installing the carrier and arms in the [K31 order](../roller-k31/README.md). Check the [K32 service and strap limits](../roller-k32/README.md) with inert mass. Leave the dock, leads and packs disconnected. Reject rearward slip. No positive rear latch is assumed.
5. Fit the [full wheel and separate keyed tread](../roller-k23/BENCH.md) last. Use a fresh transverse pin after hand seating the printed nut. Keep 52 mm available for release and 70 mm for outward pull. For service support the assembly, remove pin, nut and wheel, catch the two arch nuts, lift the arch, remove six lid screws, lift the lid and withdraw the coupled drive vertically. Reverse with a fresh pin. The tire blocks the two outer drivers and the arch crosses the lid lift. Check fingers, leads, tool reach and the undisturbed drive physically.
6. Measure width through a full turn at both travel extremes. The 296.60 mm rings leave 2.80 mm combined after 0.30 outward travel per side. Retain K23's additional allocations per side of 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 manufacturing and joint error. Budgeted width is 299.40. Hold above 149.90 per side or 299.80 overall. The hard limit is 300 including uncertainty. Recheck after 24 hours.

For the short test the five M4 × 20 sets can be reused. For the complete build count **28 M4 × 20** screws and nuts, with 20 washers, plus **six M4 × 16** sets and the two factory center screws. The original kit label lists 20 of each screw length. Count used stock before ordering. The full wheel rings account for the eight extra long screws. No purchases made.

## Editable plates and production parts

| X2D project | Placement | PETG | Estimated time |
| --- | --- | ---: | ---: |
| [Short test only](plates/sample/K38-sample.3mf) | Two seats and one registration joint | 41.86 g | 1 h 50 min |
| [Integrated lower](plates/lower/K38-lower.3mf) | Seam down, 45° on bed | 120.75 g | 4 h 46 min |
| [Two lids](plates/lids/K38-lids.3mf) | Flat roofs down | 73.37 g | 2 h 45 min |
| [Two arches](plates/arches/K38-arches.3mf) | Outer faces down | 52.90 g | 1 h 33 min |
| [Revised carrier and skid](skid/K38-Runner.3mf) | Posts up and skid recesses up | 72.43 g | 2 h 28 min |

These are editable projects for Prepare. The first four use one wall, 5% gyroid and a 0.4 mm nozzle. The carrier retains its four-wall, 15% profile. All use by-layer printing and zero support. The [rejected sequential layout](skid/rejected-sequential/result.json) conflicted in Bambu Studio. Keep the by-layer replacement. No printer was contacted. The [short test](plates/sample/paths.json), [full lower](plates/lower/paths.json) and [lid](plates/lids/paths.json) paths show matching seat sections. Each lower pocket has 26 bridge moves up to 6.97 mm. Both crowns remain closed through 3.44 and open at 3.56. The lower bed margin is about 3.20 mm. Watch for first-layer spread, sag over the motor, sparse infill, warping of tall 4 mm webs and clamp damage. One wall is for fit checks only.

- [Editable integrated lower and arch](chassis/Chassis.limo) · [Lower STEP](chassis/base.step) · [Lower STL](chassis/base.stl) · [Arch STEP](chassis/arch.step) · [Arch STL](chassis/arch.stl)
- [Editable beam source](parts/frame.limo) · [Editable lid](parts/lid.limo) · [Lid STEP](parts/lid.step) · [Lid STL](parts/lid.stl). The beam is an input to the integrated lower. Do not print both.
- [Carrier STEP](skid/carrier.step) · [Carrier STL](skid/carrier.stl) · [Skid STEP](skid/runner.step) · [Skid STL](skid/runner.stl)

## Evidence and remaining work

The [full reopen](reopen.json) matches the native model. The [70-body static scan](review/static.json) screened 2,415 pairs, 176 nearby intersections and 70 self-controls. Its 12 retained overlaps are two spline pilots, two inherited board-box versus arm flags and eight adjacent segments of the same cable. The [earlier actual board probe](../roller-k31/README.md) cleared both arms but containment remains inconclusive. The [carrier and runner update](skid/scan.json) checked 282 affected pairs with 20 nearby intersections and 73 controls, with no new hits. Rotating wheel bodies use the unchanged [K23 filled withdrawal and spin envelope](../roller-k23/roll.json), checked against the new chassis on both sides.

[Coupled entry](review/drive.json) · [Race float](review/axles.json) · [Lid corridor](review/lidpath.json) · [Arch corridor](review/lift.json) · [Nut access](review/access.json) · [Wheel and driver paths](review/wheel.json). These use filled regions for centered straight motion. The arch toes taper inward with depth, so every raised section below the split stays within its seated footprint. Lateral adjustment while lifting, flexible leads, tools in hand, preload and assembled play remain physical checks. A continuous sweep of the flexible components has not been demonstrated.

Run `py -B design/roller-k38/check38.py` from the checkout for the read-only evidence check. The CAD and slicing scripts create new outputs only. Retain these mechanical files within 24 MiB until superseded and unreferenced. Temporary offline jobs were released. No printer, shared runtime or electronics ownership taken.

**Incomplete for powered use.** Validate the short seat and alignment first. Before a running vehicle, resolve real spline and case fit, rear restraint, loaded pitch, guarded spokes and pinch gaps, lock retention and wiring, impact, fatigue, stopping, noise and user safety. No wheel sensors or alternative motors were added.
