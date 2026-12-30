# Roller K17 · Flat face down

**Unpowered fit candidate.** [Inspect print orientation and installation](review.html) · [Complete native assembly](final/Roller-300-K17.limo) · [Orientation views](detail/K17-orientation.limo) · [Editable lid](web/web.limo) · [STEP](web/lid.step) · [STL](web/lid.stl) · [Register](register.json)

![Print face down, bearing seats up](detail/down.png)

## Print one project

| X2D PETG Basic · 0.4 mm | Mass | Time | Profile cost | Toolpaths |
|---|---:|---:|---:|---|
| [K17 lid only](upper/K17-upper.3mf) | 36.42 g | 1 h 23 min 19 s | $0.51 | [Slice](upper/K17-upper.gcode.3mf) |
| [K17 lid and K15 half-frame](holder/K17-holder.3mf) | 176.28 g | 5 h 47 min 28 s | $2.47 | [Slice](holder/K17-holder.gcode.3mf) |

The single lid is the only changed part. The [K16 baseline](baseline/verified.json) at the same bed position used 41.38 g and 1 h 24 min 56 s. K17 saves 4.96 g or 12.0% on the lid and 97 seconds. The complete holder saves 2.74% of its filament. No printer commands issued. Green is the CAD color. The slicer retains the previous black PETG Basic preset. Confirm the actual material and AMS slot.

Both K16 and K17 print inverted. The K17 [upper](upper/verified.json) and [combined](holder/verified.json) layouts put the outside face on textured PEI and the bearing seats up. Both use 0.20 mm layers, four walls, five top and three bottom layers, 15% gyroid and 3 mm outer brim. The combined plate prints the lid first, by object. Both sliced without warnings, supports or tower extrusion. The [native orientation study](detail/views.json) shows two poses of the same lid. Print one.

## Why two openings remain

K17 replaces the two rails and open center with a continuous 26 mm wide, 4 mm thick web over the coupling. The top is flat at Z148. The two 6907 outer rings reach Z150.5. Covering them with a single higher plane across the servo overlaps the legacy tray at Z150 on both sides in the [envelope probe](envelope.json). The center [width probe](slope.json) and [edge probe](edges.json) retain the rejected intersections. I kept the washer and bearing faces parallel to print layers. A tilted print was considered but has no slice evidence. No tray or electronics modifications.

The [first trial](lid/build.json) saved another 1.19 g but left the sides connected only at the servo end. The [selected lid](web/build.json) restores a 17 mm wide, 4 mm thick tie between bearings. Two short race openings remain. The outer opening runs into the end lip at its crown. The curved side shoulders retain the outer rings. Check exposed edges and seal clearance. The openings and exposed coupling still require a separate guarding review.

Six round Ø10.4 recesses preserve the Ø4.5 shank paths, Ø9 nominal flat washers and six M4 × 20 socket screws with plain side-loaded nuts. There are no open slots down the sides. The narrowest outside rim around each washer recess is nominally 1.30 mm. The screw loads bear on the thicker material under each washer. Reject a cracked rim, droop, a tilted washer or a loose screw. The two small internal printing steps at each screw use the K16 bridge method. The G-code audit checks orthogonal closing strands followed by the round hole at lid layers 26–28 and 77–79. Keep 0.20 mm layers. Inspect the solid skin over the web infill at layer 16. A bridge move over infill does not measure free span. No claim of physical print success.

## Fit order

Follow the [one-drive fit card](../roller-k15/PRINT.md) for the unchanged shaft, sacrificial TPU pair, bearings, pin and servo. Substitute this single lid for both the K15 cover and its strap. Keep both actual 6907 bearings, the single 21 mm spacer and the 31 mm centers. Keep the servo disconnected. No full wheel is needed.

1. Start with the bare base and check all four bearing lands for rocking. Inspect the washer seats, nut slots and fit of the driver at all six stations. A plain nut can escape until the screw engages.
2. With the servo out, support the hub and both bearings and lower them into the saddle. Seat the lid using just the four bearing screws. Check free rotation, axial travel, shoulder contact, lift, lateral motion and seal clearance at both rings. Reject preload or more than 0.30 mm of total pocket motion. Record internal bearing play separately. Support both rings when reopening.
3. Dock the servo with the factory screw, matched drive and lead clear. Lower the unit and trial-fit the lid without drawing it down. Measure the gaps at the servo walls, nominal 0.30 mm, and fit hard shims. Check the actual case contact. A 0.10 mm taller case or extra 0.10 mm of wall packing clashes in CAD. Stop if the four bearing lands cannot sit flat or the case rocks.
4. Hold each side nut while starting the screw and washer. Seat the four bearing screws evenly in diagonal pairs, then the servo pair. Verify case alignment within the 0.10 mm target, free rotation and unchanged play. Check the nominal 0.50 mm vertical gap over the Ø41 hub sweep for rubbing with play and web flex. Inspect after resting for creep, cracks, loose fasteners or permanent bow.
5. For service remove the full wheel if fitted and any obstructing enclosure pieces. Support the whole drive, release the servo pair first, then the bearing screws and catch all nuts. Lift the lid straight up. Lift out the drive and separate the coupler straight. Use the [measurement card](../roller-k15/measurements.csv) and record the two servo clamp readings with this common lid.

## Native checks and boundaries

[Reopen](final/reopen.json) preserved 29 views with 51 bodies and zero feature errors. [Installed scan](installed.json) tested 51 self controls and 179 distinct pairs across the vehicle and coupon following bounds screening. The two existing smooth servo spline proxy overlaps remain open. Confirm tooth fit, center screw and case dimensions on actual hardware. Of 42 unconfirmed projection warnings, 12 are intentional concentric recesses and shank holes on the two tops. The 30 prior warnings are retained. [Tool and nut checks](access.json), [vertical travel](lift.json), [seat and stop probes](seat.json) and [legacy chassis and wheel pull](neighbours.json) cover 167 operations including controls on the selected lid. A Ø55 bearing clears a 0.10 mm lift and intersects at 0.13 mm on both seats. Native empty intersections alone cannot establish positive clearance. No new pack or cable fit is claimed. The [K15 width budget](../roller-k15/README.md) remains 296.60 mm nominal, 299.40 mm allocated against 300 mm. Strength, creep, sound, physical fit and child use remain unqualified.

Run `py -B check17.py` here. To recheck the slices run `py -B plates17.py upper`, `py -B plates17.py holder` and `py -B compare17.py`. The folders lid, pair and review are the rejected first trial. Baseline is K16. Use web, final, upper and holder for K17. Roller mechanical retains this study under 64 MiB until superseded and unreferenced.
