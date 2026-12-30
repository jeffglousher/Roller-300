# Roller K16 · One six-screw top per drive

**Comparison for a disconnected fit trial.** [See the two versions](review.html) · [Complete native K16](review/Roller-300-K16.limo) · [Native lid](lands/lands.limo) · [STEP](lands/six.step) · [STL](lands/six.stl) · [Parts](register.json)

[Editable holder plate](lands-plate/K16-lands-plate.3mf) · [Saved slice](lands-plate/K16-lands-plate.gcode.3mf) · [K15 fallback](../roller-k15/README.md)

![One common cover over the servo and two bearings](review/drive.png)

## Decision

Try K16 if the real servo fits the common lid. The complete drive already lifts together. Independent access to the two servo screws is useful for case packing, but pulling the motor also requires disengaging the coupled shaft. One piece eliminates the loose crossbar, keeps the same six fasteners, and leaves a large opening over the ear and coupling. Both bearings lose upper restraint whenever the lid comes off. Support the entire drive during service.

The broad flat face prints down. The new top ends at Z148 instead of Z166.5. The exposed 6907 outer rings reach Z150.5, so the reduction in assembled height at the bearings is 16 mm. The crossbar between them is 4 mm thick. Keep debris out and check for first-layer flare at the shoulder edges. The openings leave the rings and coupler accessible. Guarding, containment, strength, fatigue, creep, noise and child use remain unevaluated.

## Fit and service

Use the [K15 fit card](../roller-k15/PRINT.md) for the unchanged drive, spacer, packing, coupling and pin. Replace both its bearing cap and its separate servo strap with one K16 lid. Same half-frame, 31 mm bearing centers, one 21 mm spacer, two actual 6907-2RS bearings, one servo and factory screw, six M4 × 20 socket screws with six flat washers and six side-loaded M4 nuts. No inserts. No changes to electronics. The K16 plate makes only the lid and K15 half-frame. If the lower is already available, omit it in the editable project and reslice.

1. Check the lid alone on the bare chassis. A flat bearing landing and equal servo-side gaps are the first checks. Test a nut and screw at each end. Reject sag into the screw holes, poorly supported or tilted washers, insufficient engagement, a lifted corner or twisted rails.
2. With the servo out, support the assembled hub and both rings, lower them into their seats, then drop the lid straight down. Use just the four bearing screws for this first check. Check free turning, seal clearance, lift, 0–0.30 mm total pocket motion without preload, and the ring faces. The two end lips control axial travel. Keep both rings supported when removing the lid.
3. With the power disconnected, dock the servo by hand and lower the unit with the lead clear. Refit the lid loosely. **Both bearing flanges must lie flat with the servo installed before tightening.** If the motor lifts the lid, stop. A tall case needs a revised contact face or the K15 separate clamp. Thinner shims above the walls cannot fix a tall case. Check the actual case contact and measure both wall gaps, nominally 0.30 mm. Fit hard shims to suit and confirm side packing and shaft alignment. If the case is low it needs measured packing at the contact. Never use the six screws to pull the top into alignment.
4. Start each screw with a flat washer. Hold each side nut until the thread catches. Seat the four bearing screws evenly in diagonal pairs and bring the servo pair down evenly against the stops. Check the case, both bearing faces and free rotation again after seating the servo pair. Reject any change in drag, rocking, rattle, bow, seal rubbing or axis offset above the 0.10 mm target. Repeat after a rest to catch settling.
5. Remove the full wheel and interfering enclosure pieces before opening the drive. Support the shaft, servo and rings. Release the servo pair first, then the four bearing screws, catching all six side nuts. Lift the lid vertically, then withdraw the coupled assembly and disengage it straight. The full wheel is absent in this bench trial. No powered use.

## Slice comparison

| X2D · same production cut | Estimated material | Estimated duration | Profile cost |
|---|---:|---:|---:|
| [K15 with separate strap included](control/verified.json) | 172.63 g | 5 h 43 min 10 s | $2.42 |
| [K16 single top](lands-plate/verified.json) | 181.24 g | 5 h 49 min 05 s | $2.54 |

The earlier K15 holder-only plate excluded its servo strap. The matched comparison adds 8.61 g and 5 min 55 s. Both plates use PETG Basic, X2D 0.4 mm, 0.20 mm layers, four walls, 15% gyroid, a 3 mm outer brim and by-object sequencing. K16 prints flat top first, then base. Both sliced with zero warnings and zero support or tower extrusion. No printer command issued.

The first flat version began unsupported circular hole walls in both sets of washer pockets. The final lid uses two 0.20 mm steps. Check layers 26–28 and 77–79. The first strands cross the recess, the next cross the slot at right angles and the last round off the square. The G-code check verifies these directions at all six sites. The 10.6 mm recesses still need real bridge, bearing pressure and washer checks. The two support strips take the washer load, leaving less area than a continuous seat. Do not change layer height without reworking or checking the transitions. Inspect the base nut roofs at 323 and 374.

## Evidence and limits

- [Final installed scan](installed.json) and [reopen](review/reopen.json) cover 51 bodies, 29 retained cameras, zero feature errors, 51 positive controls and 179 distinct candidate pairs across the full assembly and trial. Two existing smooth spline proxy intersections remain. Measure the real servo teeth and center screw. Of 34 unconfirmed projection warnings, four new ones pair the intended coaxial Ø10.6 counterbores with Ø4.5 through holes on the two lids. Nominal width remains 296.60 mm. The [K15 width and endplay budget](../roller-k15/README.md) remains 299.40 mm including variation, subject to measurement.
- [Tool and nut paths](access.json), [filled lift path](lift.json), [chassis and wheel](neighbours.json) and [seating](seat.json) ran on the larger, unstepped envelope. [Native subtraction](difference.json) verified the final lid adds nothing and removes material only in the six shallow recesses. Twelve washer support patches remain intact. This preserves the empty approach corridors and the bearing and clamp faces. The lift check assumes enclosure and hardware removed. No cable or new electronics fit is claimed.
- Both nominal Ø55 rings cleared 0.10 mm lift and intersected at 0.13 mm. Sideways they cleared 0.09 and intersected at 0.12. The modeled servo and wall packing fit at nominal size and each interfered with an extra 0.10 mm of height. These are geometric probes only. Measure the prints, bearing play, real case and load response.
- Excluded versions include [the rail collision](rails/interference.json), the early flat lid in flat and roller, and its unsupported hole starts in study. Use **lands**, **review** and **lands-plate** for K16. Control is the K15 comparison only. Run `py -B check16.py` here for retained verification, `py -B slice16.py lands-plate` and `py -B plate16.py control` to independently recheck the slices. Roller mechanical retains this study under 64 MiB until superseded and unreferenced.
