# Roller K12 · 6907-2RS bearing stack

[Inspect the stack](review.html) · [Full native Roller](review/Roller-300-K12.limo) · [15 section views](overview/K12-stack.limo) · [X2D pack](Roller-K12-6907-X2D.zip) · [Assembly card](PRINT.md) · [Parts register](register.json) · [Measurement sheet](measurements.csv)

**29 December 2026. Selected for the next unpowered one-drive trial.** The 6007 alternative remains in [K11](../roller-k11/README.md). No mixing of bearing sets. Both actual 6907s need a seal and shoulder check before this fit can be accepted. No powered release or print submission.

## Stack and retention

![Upper half through both 6907s](detail/stack.png)

The gray blocks are the complete bearing envelopes. They do not resolve the two races, rubber seals or rolling elements. The two upper green caps are the same print turned 180° about vertical, with their narrow openings facing outward. The orange tube separates the rotating inner rings. The gold shaft runs through both bearings to the blue wheel center. Purple is the output liner.

| From servo to wheel | Axial interval in mm from centerline | Retention |
|---|---|---|
| Rotating hub shoulder | Ends at 93 | Ø39.60 face against A inner ring |
| Bearing A | 93–103 | Outer ring blocked inward by A cap at 93 |
| One inner spacer | 103–114 | 11 long, Ø39.60 outside, Ø35.30 inside |
| Bearing B | 114–124 | Outer ring blocked outward by B cap at 124.30 |
| Wheel center | Starts at 124 | Ø39.60 face against B inner ring. Threaded nut seats the stack and the sideways pin limits nut rotation. |

**10 + 11 + 10 = 31 mm** between the rotating shoulders. The bearing centers move together from 96 and 117 to 98 and 119. That keeps 21 mm bearing spacing, shortens the stack by 4 mm, and keeps the axle height, wheel center, thread and input coupling in place. The Ø34.90 printed journal still passes through both 35 mm bores. The hub shoulder extends 4 mm farther toward the wheel. The input end remains at 57.50.

![Straight open saddle below the bearings](overview/base.png)

The lower saddle is a continuous Ø55.20 semicircle. Removing the lower ledges leaves a straight opening through the entire seat. There is no outer spacer, groove, snap ring, hidden shelf or lip under the bearings. The housing still needs axial restraint. At the two ends the removable caps close down to Ø50.40, leaving **2.30 mm radial overlap** on the 55 mm outer rings. Each end wall is **3.20 mm thick axially**, printed flat on the bed. Both ends of the 31.30 mm pocket stop the bearing pair with nominal 0.30 mm total travel. Support the stack whenever either cap is off. The service pads at the servo end remain separate integral frame features for the wheel-off condition.

[NTN's sealed 6907 dimensions](https://bearingfinder.ntnamericas.com/item/deep-groove-ball-bearings/single-row-radial-ball-bearings/6907llu) are 35 × 55 × 10 mm. The [NTN mounting table, PDF page 11](https://ntnamericas.com/wp-content/uploads/2020/04/3015E.pdf#page=11) lists 39–40 mm for the shaft abutment, 51 mm maximum housing opening and 0.6 mm maximum fillet radius. K12 uses that catalog as a reference. The received brand, shoulder tolerances and seal geometry govern actual compatibility. Both former Ø41 contact faces are relieved. Check cooled prints and actual witness marks, including at the inner spacer. Nominal rim and end dimensions do not establish seal clearance.

## Print and service

Use [jobs 03](plates/03-6907-spacer-center.3mf), [04](plates/04-6907-caps-hub.3mf) and [05](plates/05-6907-half-frame.3mf) in order. These are six changed installed prints, 196.24 g and 7 h 24 m 04 s. Include unchanged K11 jobs 01 and 02 only when needed. The ZIP separates them and includes each project and slice. All five jobs total 213.69 g, 8 h 56 m 30 s, about $3.02. Actual printed materials, parts and settings remain unverified. The new frame slice is 126.01 g versus 135.46 g previously. The old set omitted the spacer and center, so the five-job total is 1.91 g higher than the earlier four-job estimate. The two 6907s are purchased hardware.

Print the frame upright, the caps with their end walls on the bed and the hub with its mouth down. All saved slices have supports disabled and zero support moves. Local port, tunnel and nut roofs still bridge. Inspect the part-specific layers on the [fit card](PRINT.md). Use the side M4 access, then the top tool path. The caps lift off for service with the small center in place. Take the full wheel off first on the vehicle. Hold both bearings during removal. No support material has been authorized.

## Evidence and limits

- [Shaft build](shaft/build.json) and [mount build](mount/build.json) replayed on installed Limo-CAD build 4e5a3dfd73b0be2e1f7d81644f82136907d8363a. There are eight single-component closed STL exports and two STEP bearing proxies. Use the [assembled model](review/views.json) for review. The source build documents include overlapping alternative exports. The [independent reopen](review/reopen.json) preserved all 29 named views, 55 features and zero feature errors. View 03 shows the trial, 25 the shaft stack and 28 the lifted caps. The [cut model](overview/views.json) uses the assembled STEP shapes, cropped through X0 for display. Choose 02 for upper retention and 11 for the lower cradle.
- [Installed inspection](installed.json) tested 55 positive controls and 185 distinct installed candidates. The 0.501 mm sampled-bound screen selected 162 of 1,378 full pairs and 51 of 210 trial pairs. Both smooth servo proxies still intersect their Ø5.70 garden adapters. No new positive overlap in the candidate set. All 30 unconfirmed projected-hole warnings are retained. No clearance distance is inferred from empty intersections. Original body metrics, model files and views were checked after inspection.
- [68 bearing operations](bearing.json) checked flipped-cap identity in both directions, a Ø55.18 cylinder through the open base, the complete pocket stroke, both mirrored stops, the inner face zones, and an aligned loading envelope over the thread. At 0.10 mm beyond each end, the cap intersects the outer band and the lower base remains clear. Oversize, undersize mask and wrong-bearing controls detected obstruction. [First run](retention.json) stopped at a duplicate sketch name after 28 operations. Its results are excluded. The corrected [script](retention12.py) uses unique names.
- [76 path and source operations](paths.json) checked the drop/lift and wheel-off stroke, 0.59 clear and 0.61 blocked at the original service pads on both hands, exact half-frame reassembly and four retained chassis references. Bidirectional cuts check unchanged input, mounting and output zones. [108 access operations](access.json) include side-loaded nuts, Ø9 driver/washer corridors, vertical cap sweeps and the outer wheel withdrawal envelope. The access tests use [access12.py](access12.py) with the runner from retention12.py. [K11](../roller-k11/README.md) retains the unchanged coupling and servo fixtures. This does not establish hand clearance or access around real wiring.
- [Slicer verification](plates/verified.json) tracks source meshes, poses, temperatures, extrusion, object order, time and consumption. From the root run `py -B design/roller-k12/check12.py` for retained evidence including nine negative tests, `py -B design/roller-k12/slice12.py` for the three new saved slices and `py -B design/roller-k12/package12.py` to recheck the ZIP. No printer connection is used.
- [Native hub](shaft/receiver.step), [new wheel](shaft/wheel.step), [wheel center](shaft/wheel-center.step), [spacer](shaft/inner.step), [common cap](mount/keeper-in.step), [actual half-frame](mount/frame-coupon.step) and [full frame](mount/frame.step) are supplied as STEP and STL. The full vehicle is for inspection. Whole wheel and frame printing have not been resliced for K12. The nominal 255 mm full frame length leaves little edge margin on a 256 mm bed. Do not scale a fit surface.

## Still open

The 0.30 axial budget is for the pair at nominal, separate from bearing internal play. No independent middle stops retain the two outer rings. Check for differential movement and ring creep, cap lift, one-sided stop contact or cocking under hand reversal. Upper-only stops concentrate load in the caps and screws. Measure the real M4 nut lands, clamp retention, seal clearance, first-layer expansion, spacer parallelism, thread seating, pin recovery and shoulder wear. Reject any binding or loose stack. The known spline overlap, center screw fit and lead route remain receiving gates. Avoid forcing the servo.

Overall nominal width remains 296.60 mm. Per hand reserve 0.30 pocket motion, 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 combined joint, clamp and print variation. The 299.40 budget must be checked on the complete vehicle. Keep each contribution within allocation, each hand within 149.90 and overall within 299.80 against the 300 target. The next evidence is the completed one-side measurement sheet. Opposite physical fit, powered behavior, impact, PETG creep, fatigue, noise, guarding and child use remain separate gates. Roller mechanical retains this K12 study under 64 MiB until superseded and no longer referenced.
