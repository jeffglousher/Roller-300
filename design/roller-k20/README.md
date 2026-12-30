# Roller K20 · Low locators and 6907 fit trial

**Start with the disconnected fit samples. Hold the full chassis and powered testing.** The small parts let us check the real shaft fit, adapter, lid location and one complete screw station before printing the large holder.

[Start here in Bambu Studio](fit/K20-fit.3mf) · [Saved first slice](fit/K20-fit.gcode.3mf) · [All six jobs](Roller-K20-6907-X2D.zip) · [Bench card](PRINT.md) · [Measurement sheet](measurements.csv) · [Assembly register](register.json) · [Interactive review](review.html)

[Full mechanical assembly](final/Roller-300-K20.limo) · [Inspection views](detail/K20-inspection.limo) · [Editable joint](joint/joint.limo) · [Sample cuts](trial/trial.limo) · [Frame STEP](joint/frame.step) · [Half-frame STEP](joint/frame-coupon.step) · [Lid STEP](joint/lid.step)

## What to print

Use the numbered folders in the archive. Each has an editable project and its saved slice. Choose one per job. The [bench card](PRINT.md) lists individual times, material settings and the sequence. The folder names resolve the different file prefixes of the two retained jobs.

| Stage | Purpose | X2D prediction | Decision |
|---|---|---:|---|
| [01 · Fit](fit/verified.json) | Ø34.90 journal cut, one local lid and base pair, actual printed servo adapter | 23.23 g · 1 h 42 min 27 s | Try one M4 set and both bearings separately. Check adapter engagement on the disconnected servo. |
| [02 · Hub and lock](lock/K20-lock.3mf), [03 · TPU](../roller-k14/plates/02-TPU-gyroid.3mf), [04 · Spacer and center](../roller-k14/plates/03-6907-spacer-center.3mf), [05 · Fresh pin](pin/K20-pin.3mf) | Actual shaft, printed nut, fork, two pins, two inserts, spacer and center | 67.57 g · 3 h 45 min 57 s | Try the whole rotating stack on the bench before 06. Reserve the second pin for installation. |
| [06 · Holder](holder/K20-holder.3mf) | Full inverted lid and direct center cut of the production frame | 190.78 g · 6 h 19 min 42 s | Try the bearing stack first and add the disconnected servo second. |
| **All jobs** | **15 printed objects including three samples, fork and bench pin** | **281.59 g · 11 h 48 min 06 s** | **$4.00 filament at saved profile rates** |

The big plate saves 3.53 g and 10 min 40 s over the [K19 pair](../roller-k19/holder/verified.json). The main benefit is the smaller protrusion. Shorter sockets put some material back into the top. These numbers use the slicer and include brims. The first plate alone costs $0.33. Check physical AMS assignments before starting.

## Why reduce the guides

The former 16 mm rails gave a ledge to slide on above the bearing crowns. They also left two tall projections on an open frame. The new pair keeps each 7 × 12 mm footprint and reduces height to 3.2 mm with a 1 mm lead on all four top edges. A lateral force at the tip has one fifth the old lever arm. Resistance to impact, root cracking and long-term distortion remains unmeasured. The bosses locate the lid before the screws engage. Clamp load belongs on the flat lands.

Both pads are centered 104 mm outboard and 69 mm apart. Both pockets are 12.30 mm long and 3.60 mm deep. The primary width is 7.30 mm. The other is 8.00 mm to accommodate printed spacing error. Roof relief is 0.40 mm. In the [bare joint](joint.json) 0.14 mm translation clears and 0.16 mm obstructs in each tested direction. The [small samples](sample.json) duplicate the primary station and a 10 mm length of the bearing journal. Each cut was checked against the parent with subtraction in both directions. The two frame cuts rejoin to the whole.

**Use both K20 halves together. Center the lid above the races, then lower vertically.** The short locators act only at the end. At a 4 mm outboard offset, the inboard lip hits bearing A at 10.5 mm above the lands and again at 3.3 mm, while the pads still clear. The [travel check](travel.json) uses filled upper bounds for the 0–4 mm outboard approach at 12 mm lift and centered vertical travel. The smallest lip opening is used throughout the shift. The vertical bound subtracts only the passages common to every lift position. Both paths exclude the full rim, enclosure, installed screws and moving cables. Leave room above Z166 to lift clear. Hand alignment matters because the nominal radial bearing clearance is only 0.10 mm.

## Evidence and open gates

- Installed Limo-CAD build 4e5a3dfd73b0be2e1f7d81644f82136907d8363a replayed the [joint](joint/build.json) and [sample](trial/build.json) sources. All six exported meshes have one closed component. The [full assembly](final/reopen.json) reopened with all 29 named views, 51 features and zero feature errors. View 03 is the one-drive fit. The [inspection model](detail/reopen.json) has ten views. Some authoring documents contain overlapping working solids. Use only the prepared plates for printing.
- The [assembly scan](installed.json) covered 51 self controls and 179 unique pairs after 0.501 mm padded bounds screening of the installed and coupon views. Source metrics matched. Only the two known servo proxy overlaps remain, plus 42 unconfirmed hole projection warnings. The [matching adapter evidence](../roller-k11/mating.json) bounds that overlap to the Ø5.90 smooth proxy versus the Ø5.70 round pilot. Ø3 shank, Ø6 head and Ø5 driver gauges passed. Ø6.5 head obstructed. The actual teeth and factory screw are a receiving gate. Empty intersections alone do not measure clearance.
- 372 additional native operations including controls cover the [sample](sample.json), [joint](joint.json), [lid travel](travel.json), [nut slots and screw access](access.json), [seats](seat.json), [servo drop](drop.json), [hub service](unit.json), [pin and fork](release.json) and [surroundings](neighbours.json). The parking face catches the hub between 0.59 and 0.61 mm in the nominal model. A case or wall shim 0.10 mm high clashes. The upper race roof remains 3.40 mm. Check the 1.30 mm well rims, washer bridges, actual packing, driver reach, nut retention during assembly and the free lead.
- The 1,440-bin thread check on the registered hub and nut meshes bounds nominal flank clearance at 0.191 mm. Rigid sampled pin positions clear at ±1.55° in the post and obstruct at ±1.8°. At 2.3° nut rotation a 0.12 mm lift clears the thread but 0.15 mm hits. This leaves little tolerance for misalignment. Check the pin at a sound seat and exercise the fork by hand. Models do not establish clip force, creep or return. The tip can snag, the port side walls are thin and the upright thread can separate across layers. No claim of zero backlash, torque capacity, shock protection or acoustic performance.
- Bambu Studio X2D 0.4 mm by object, 0.20 mm layers, PETG Basic four walls and 15% gyroid, TPU for AMS two walls and 35/45% gyroid. No support or prime tower extrusion or slicer warnings on the six jobs. [Locator paths](paths.json) match the commanded outside passes on 87 straight pad and pocket perimeters across sample and production jobs. Pin legs stay separate in both toolpaths across all 16 layers. The [retained TPU checks](../roller-k14/tpu-paths.json) show sparse paths in 32 of 38 and 22 of 28 layers. None of these checks measure the finished fit.
- Width is 296.60 mm nominal. Per side reserve 0.30 mm pocket travel, 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 joint, print and clamp variation including locator play. This gives 299.40 mm against 300. Reject any over-allocation or over 149.90 per side or 299.80 overall. Verify on both sides with full wheels later. This sample cannot qualify width, service life, strength, fatigue, noise, guarding, powered operation or child use.

## Next mechanical work during the print

[Package section](middle/K20-package-section.limo) · [Reproduced conflict bounds](middle/views.json) · [Reopen receipt](middle/reopen.json)

The separate packaging audit checked the same K20 assembly and reported 45,990 mm³ overlap between the proposed low A110B box and the frame, plus 617.4 mm³ for the C1 plug allowance. The mechanical replay independently intersected both boxes with the current frame. The pack conflict spans X −19.7…19, Y ±25, Z54…80. The plug conflict spans X19…19.7, Y ±21, Z54…75. The older tray also conflicts with both covers over Z150–154. These placements are excluded from the coupon. The new section is a diagnostic copy. Two front views auto-fit to the same framing. View 03 lowers the conflict volumes 42 mm to show their locations under the frame.

Next compare a shifted or reoriented pack against a locally bridged, removable carrier around the central load path. Keep the tested servo and bearing interfaces fixed. Check pack retention, connector release, cable bend, wheel sweep, removal, pitch and ground clearance before changing the full frame. Do not remove the measured overlap volume as a shortcut. Any revised frame needs a new matching coupon check. The electronics design remains separate.

Run `py -B check20.py`, `py -B paths20.py`, `py -B plate20.py fit`, `py -B plate20.py lock`, `py -B pin20.py`, `py -B plate20.py holder` and `py -B package20.py` here for retained verification. Generation uses fresh destinations. The original mechanical work and electronics files remain untouched. No printer or powered action was taken. Roller mechanical retains this study under 64 MiB until superseded and unreferenced.
