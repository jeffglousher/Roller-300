# Roller K19 · Continuous top at Z154

**Selected for an unpowered one-drive fit trial.** [Inspect the change](review.html) · [Full Roller](final/Roller-300-K19.limo) · [Section and print orientation](detail/K19-inspection.limo) · [Editable top](roof/roof.limo) · [STEP](roof/lid.step) · [STL](roof/lid.stl) · [Register](register.json)

Use the K19 top on the [K18 one-piece frame](../roller-k18/joint/frame.step) or the [exact half-frame](../roller-k18/joint/frame-coupon.step). Only the upper changes. The mechanical middle now sets the package boundary. The previous electronics tray conflicts with K19 and is excluded from the fit trial.

![Raised lid and drive on the actual chassis cut](final/drive.png)

## Which plate to use

| X2D 0.4 mm · PETG Basic | Filament | Estimate | Profile cost | Offline toolpaths |
|---|---:|---:|---:|---|
| [Lid only for an existing K18 lower](upper/K19-upper.3mf) | 52.22 g | 1 h 57 min 33 s | $0.73 | [Lid slice](upper/K19-upper.gcode.3mf) |
| [Lid and K18 half-frame](holder/K19-holder.3mf) | 194.32 g | 6 h 30 min 22 s | $2.72 | [Holder slice](holder/K19-holder.gcode.3mf) |

Choose one. The combined plate adds 13.52 g, 30 min 22 s and $0.19 to [the equivalent K18 job](../roller-k18/holder/verified.json), calculated before rounding. Keep the lid face down. It prints first in the paired layout. Both jobs use textured PEI, 0.20 mm layers, four walls, 15% gyroid, five top and three bottom layers, a 3 mm outer brim and by-object sequencing. Green is the CAD color. The existing profile specifies black PETG Basic in slot 1. Verify the loaded material. No TPU changes and no printer actions.

[Upper](upper/verified.json) and [holder](holder/verified.json) have zero support or prime tower extrusion and no slicer warnings. Each first layer has 173 straight bottom-skin passes crossing the lid centerline between 14.438 and 125.340 mm outboard, at most 0.648 mm apart. That covers the servo pad, connecting web and both bearing crowns. Inspect layers 13–15 over the crowns, 46 over infill and the two orthogonal closure steps at each recess followed by the circular hole at layers 56–58 and 107–109. A tagged bridge move over sparse infill does not measure unsupported span. Reject sag in the screw or guide paths, warped lands and distorted bearing seats.

## Electronics interface

[Frame and both installed tops in STEP](interface/K19-frame-and-lids.step) · [Twelve driver axes and depths](interface/interface.json) · [Direct geometry comparison](interface/compare.json)

- Coordinates are mm in the Roller assembly. The shaft axis is at Z123. The entire lid top is at Z154. The unchanged XY extent per lid is X ±41.5 and 12–127.5 outboard from the center plane on either side. The 24 mm between lids includes other hardware below it. Use the full model for servo, hub, hardware and rotating envelopes. The three-solid STEP is a reference for the fixed printed parts. Add clearance for actual manufacturing variation, flex, cables and service.
- The existing tray intrudes into the two lids between Z150 and Z154. [Native intersections](neighbours.json) place the overlap on the positive side within X −17…23 and Y 12…62.7, and on the negative side within X −17…22.5 and Y −61…−12. These are bounds of the old conflicts. The old hood, cradle and battery reference clear. New electronics and wiring have not been fitted. No electronics files changed.
- Keep any overlying package removable for vertical driver access and extraction. The 4 mm outboard starting offset and 11.6 mm vertical step put the top at Z165.6 during the guided slide. Further lift is required for removal. The four bearing well depths are 21.2 mm to the washer plane, the two servo wells are 11 mm. Each well is Ø10.4. A Ø9 gauge passed. Use a long straight hex driver and check the actual handle, washers and nut access.
- Native STEP reimport groups the three solids as one compound. The [attempt to subtract coincident surfaces](interface/rejected.json) stopped on an OCCT triangulation error. No Boolean equality claim. An independent comparison matched all 430 supported faces with their edge boundaries and all 1,132 edges using native plane, cylinder, circle and edge-point records rounded to five decimals. Display tessellation can differ between exports.

## Assembly and limits

Retain the [K18 fit sequence](../roller-k18/README.md), [K15 drive card](../roller-k15/PRINT.md) and [measurement sheet](../roller-k15/measurements.csv) with this replacement top. No full wheel or electronics tray. Keep the servo disconnected. Use the two 6907-2RS bearings on 31 mm centers with the 21 mm spacer, existing printed shaft and lock, matched TPU for AMS inserts, servo adapter and matching factory screw. Six M4 × 20 socket screws, flat washers and plain side-loaded nuts per drive are unchanged.

1. Dry-fit the guide ribs with the bare lid. Keep the lid level. Rest it 4 mm toward the wheel on the shallow steps, slide toward the servo, then lower 11.6 mm by hand. The straight drop is also available. A seated bare lid clears 0.14 mm of translation and hits at 0.16 mm in each tested direction. The bearings have only 0.10 mm nominal radial clearance. Center carefully before lowering. Never pull the lid into position with screws.
2. Support the drive. Trial the bearing pair alone first, then repeat with the disconnected servo docked, cable clear. Check all four lands touch before clamping. Measure the actual case and wall packing. An extra 0.10 mm of height at the servo or its nominal 0.30 mm wall shims obstructs seating. Hold side nuts until engaged, start all screws by hand and bring the bearing pairs down diagonally before the servo pair.
3. Check free rotation, the nominal 0.50 mm hub gap, outer-ring and seal contacts, no preload, pocket travel up to 0.30 mm and axis error up to 0.10 mm. Measure bearing play separately. Recheck after resting. On removal, support the unit, catch the nuts and release the servo screws first. Raise the lid fully clear of the steps before sliding outward, or lift vertically. The 1.30 mm recess rims, deeper wells, guide roots, PETG creep and trapped or rubbing cables need inspection.

The [native comparison](joint.json) found all added material confined to Z148–154. The outer rings reach Z150.5 and the bore Z150.6. Both 3.4 mm roof gauges fit. A 0.10 mm deeper probe exceeded the available thickness. The lid seals neither the ends nor the exposed coupling. No guarding or child-use qualification.

[Full and coupon scan](installed.json) checked 51 self controls and 179 distinct pairs after bounds screening. The two known servo spline proxy overlaps remain, as do 42 unconfirmed hole projection warnings. Actual spline engagement and center screw fit are receiving checks. [Reopen](final/reopen.json) retained all 29 views, 51 bodies and zero feature errors. Another 212 operations, including controls, check [guide registration and roof](joint.json), [service travel](travel.json), [screw and nut access](access.json), [bearing and servo seats](seat.json) and [neighbouring parts](neighbours.json). The filled travel bounds cover slide and vertical removal with the full wheel and upper enclosure removed. Empty intersections alone do not establish measured clearance.

The unchanged base and drive retain the [K18 servo insertion](../roller-k18/drop.json), [hub service](../roller-k18/unit.json) and [K15 width allocation](../roller-k15/README.md) of 296.60 mm nominal and 299.40 mm allocated against 300 mm. Include guide play within the joint allowance. Physical size, endplay, print fit, strength, fatigue, noise and powered use remain separate gates.

Run `py -B check19.py`, `py -B plate19.py upper` and `py -B plate19.py holder` here for retained checks. Native generation requires fresh destinations. Roller mechanical retains this study under 64 MiB until superseded and unreferenced.
