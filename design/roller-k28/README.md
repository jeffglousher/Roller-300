# K28 · Lower bearing seats and a lid that seats by hand

**For the current fit check use [K30](../roller-k30/README.md).** Retain the K28 inserts. Replace the frame and both lids. [K29](../roller-k29/README.md) was the last lid to use this frame.

**Original K28 replacement set for the K26 bench build.** Keep the INJORA INJS035-360 continuous servos and both direct drives. Use the new frame and both lids together. Do not mix generations. The K26 lower trough with a K28 lid has no axial end stops. The reverse combination can trap a race.

[Native assembly](review/Roller-300-K28.limo) · [Empty frame](review/grooves.png) · [Bearing positions](review/races.png) · [Lid underside](review/underside.png) · [Complete pair](review/pair.png) · [Bench record](fit.csv)

![One K28 lid lifted above the installed drive](review/joint.png)

## What changed

K26 relied on the **lid** to locate the bearing ends. The smooth lower trough let the bearings move during assembly. A race could then catch an upper lip. The motor end also had a deliberate 0.30 mm gap for shims. These are plausible causes of poor seating. The contact location on the user's print remains unknown.

- Three half rings in the lower frame now define two open 10.80 mm grooves. Lower the assembled shaft straight in. The two outer shoulders limit axial travel. The middle land leaves at least 0.50 mm to each adjacent bearing over nominal travel. It does not locate the inner spacer.
- Both upper retaining lips are gone. The lid clears the bearing OD at Ø55.40 mm. The lower seat stays Ø55.20 mm. These are clearance fits. Check for outer race movement and rocking before accepting a printed holder.
- Each lid has two integral 9 × 12 mm feet, stepped down 0.30 mm from the case pad. They sit on the screw rails. Leave out the old top shims. The center pad retains the 40.50 mm nominal case opening. **There is no allowance for an oversize servo.** Measure before clamping.
- The 7 × 12 × 3.2 mm pads enter 3.8 mm deep sockets. The primary socket gives 0.25 mm per side in X and Y. The second gives 0.55 mm in X and 0.25 mm in Y. The bare lid clears individual ±0.24 mm shifts and collides at ±0.26 mm. Center it before lowering over real bearings. The 0.20 mm radial relief in the lid is less than the available locator motion.

### Positions on either side

Dimensions in mm are measured from the frame center plane toward each wheel. The axle is at X0 Z123. The right side mirrors the left.

| From | To | Lower feature | Installed at the inboard limit |
| ---: | ---: | --- | --- |
| 79.80 | 83.00 | Inboard shoulder | Outer ring stop |
| 83.00 | 93.80 | First groove | Bearing A at 83–93 |
| 93.80 | 113.50 | Center land | Inner spacer at 93–114, clear of the land |
| 113.50 | 124.30 | Second groove | Bearing B at 114–124 |
| 124.30 | 127.50 | Outboard shoulder | Outer ring stop |

Bearing centers start at 88 and 119 mm, 31 mm apart. A nominal 41.30 mm seat span minus 10 + 21 + 10 mm leaves **0.30 mm total** travel. Each bearing has 0.8 mm room in its own groove, so verify the assembled stack and actual internal bearing play separately. The Ø51 shoulder opening limits contact to the outer 2 mm of a nominal Ø55 face. Inspect the real race chamfer and seal. Reject any contact with rubber or the rotating ring. A smooth bearing reference cannot verify seal geometry.

### TPU for AMS

Both original TPU joints worked and felt equally tight by hand. The first trial assumes resistance on the peg, and changes only the inside drive faces. Compare an old and new insert on the same mating parts.

| Across flats, mm | Old bore | New bore | Peg | Unchanged outside / socket |
| --- | ---: | ---: | ---: | ---: |
| Small servo cushion | 13.80 | 13.90 | 14.00 | 21.10 / 21.00 |
| Large wheel liner | 24.80 | 24.90 | 25.00 | 30.10 / 30.00 |

The change is **0.05 mm per face**. Calculated squeeze at a drive land falls from 0.15 to 0.10 mm per side, including the outside fit. The outside still grips. The seated envelopes are unchanged. This is geometry, not a material or backlash test. The outer leads and interior reliefs remain. No hard torque stop. A damaged insert can lose drive. If an empty socket alone is tight, record that separately before changing another dimension. Do not apply global XY compensation to these parts.

## Replacement print set

Open an editable project in Bambu Studio using **File → Open Project**. The files ending in `.gcode.3mf` are offline previews. Neither replacement has been sent. Use the X2D, 0.4 mm nozzle and textured PEI. Confirm actual filament selection.

| Editable project | Objects | Estimate | Saved rate |
| --- | --- | --- | ---: |
| [K28-Fit](plates/K28-Fit.3mf) | Frame upright, two lids roof down | 126.79 g · 4 h 33 min 29 s | $1.77 |
| [K28-Inserts](plates/K28-Inserts.3mf) | Two cushions and two liners, inboard ends down | 6.19 g · 33 min 12 s | $0.22 |

**Leave variable layers enabled on K28-Fit.** The uniform 0.20 mm trial called K28-Holder is retained as a rejected control. Its toolpaths give a 40.40 mm opening. K28-Fit uses four 0.10 mm layers from Z20.40 through 20.80 and 0.20 mm elsewhere. Check for the center pad ending at 20.50 and both feet at 20.80. The frame surfaces end at 11.00 and 51.20 above the bed. The resulting distance is 51.20 − 11.00 + 20.80 − 20.50 = **40.50 mm** before cooling. These are commanded heights, not measurements.

PETG Basic uses one wall, 5% gyroid, five top and three bottom shells, by layer. TPU for AMS uses two walls, 35% gyroid on cushions and 45% on liners, by object. No support or tower paths. Examine the inverted lid, nut slots, pads and reliefs for sag, missing walls or lifted corners. The largest bridge interval between prior toolpath crossings or endpoints is 27.93 mm. It does not measure the open span on a real print.

| Replacement | Qty | Source | Export |
| --- | ---: | --- | --- |
| Frame | 1 | [Native](parts/frame/frame.limo) | [STEP](parts/frame/frame.step) · [STL](parts/frame/frame.stl) |
| Lid | 2 | [Native](parts/lid/lid.limo) | [STEP](parts/lid/lid.step) · [STL](parts/lid/lid.stl) |
| Servo cushion | 2 | [Native](parts/cushion/cushion.limo) | [STEP](parts/cushion/cushion.step) · [STL](parts/cushion/cushion.stl) |
| Wheel liner | 2 | [Native](parts/liner/liner.limo) | [STEP](parts/liner/liner.step) · [STL](parts/liner/liner.stl) |

Reuse the inspected [K26 parts](../README.md) for the remaining positions. Each side needs one adapter, printed hub, 21 mm spacer, Ø128 bare wheel, printed nut and fresh split pin. Share the release fork. Both sides together use two continuous servos with factory screws, four real 6907-2RS bearings (35 × 55 × 10), twelve M4 × 20 socket screws, twelve flat washers and twelve plain nuts. Keep measured lateral shims available if needed. No extra top shim, horn, belt, shaft bolt, dummy bearing or sensor.

## First fit and removal

Leave the assembly unloaded and both servos disconnected. Record the first failing stage on the [sheet](fit.csv). Never close a gap with the screws.

1. Cool the parts. Check flatness, first-layer flare, pocket depths and debris. Try each lid on its own empty half. Align above the pads and lower vertically. Both bearing seats and both screw feet should rest without rocking. If one end hangs up, swap lids, mark the contact and measure the gap at each corner.
2. Check each bearing on the printed journal. Seat A, the single spacer and B using only the inner rings. Check the printed journal, seats and actual spacer width. Support the hub and lower the two bearings into their grooves together. Check the lid again **without the servo**. Hold each side nut until engaged. Start the four washered bearing screws evenly. Check drag, axial float, seal clearance and free running before and after. Remove the lid and lift out the supported stack.
3. Test each TPU outside in its empty socket first. Push the outside lead toward the wheel. Try the mating peg by hand, then check combined insertion and reversal for folding or lost motion. Keep the small cushion inside the hub and the large liner in the wheel. Check spline fit and screw depth separately. The Ø5.90 smooth servo references still overlap the Ø5.70 pilots by 0.10 mm radially. Never use the screw to seat an adapter.
4. Compare the real servo case at the clamp to the measured opening. Check ear clearance and lateral centering. Fit the wheel straight onto the supported hub. Seat the printed nut by hand, align its port at the natural seat and insert a fresh pin until both catches recover. Couple the servo, support the whole unit and lower it straight in with the lead clear. Center the lid at least 12 mm above the seats. Start the four bearing screws, then the two servo screws. Stop if the case lifts the lid, has play or gets pinched. Do not force the gearbox to rotate. Repeat on the opposite side and recheck the first.
5. To remove a wheel, support it, pinch both catches with the fork and pull the pin with 52 mm clear. Take off the nut. Pull the wheel straight out at least 24 mm and catch the liner. Catch the nuts as the screws come out. Lift the lid before lifting the coupled drive. Replace disturbed pins. Check this order on both sides.
6. Reject preload, binding, rattling, visible ring creep, axis error over 0.10 mm at either coupling end, pocket travel over 0.30 mm or a running gap below 0.15 mm at the hub parking face. Measure maximum width at outward play over a turn, including uncertainty. Nominal 295.8 mm leaves 4.2 mm. Reserving 0.30 mm each way for the two stacks leaves 3.6 mm total for all remaining variation, play and runout. Reject above 300 mm. Repeat after 24 hours.

## Checked scope and next decision

[Reopen](review/reopen.json) recorded 54 features, 48 views, zero errors and unchanged source. Views 44–48 cover grooves, bearings, lid, underside and both drives. The [pair scan](review/scan.json) screened 666 pairs, checked 102 close pairs by native intersection and ran 37 positive controls. The only reported overlaps are the two smooth servo references described above.

The native studies include [43 bearing and stop checks](stops.json), [48 lid checks](close.json), [39 open-stack and removal checks](lift.json), [24 motor and coupling checks](drop.json) and [86 hardware checks](access.json). All 240 matched expectations, including 98 positive controls. Centered swept bounds apply to the stated rigid paths. The unchanged K26 [rim and driver proof](../roller-k26/service.json) bounds the added rim outside the holder. Real fingers, wires, seal geometry, deformation, spline engagement and snap recovery still need testing.

The [first slice and TPU audit](slicing.json) sampled 96 paired drive-face locations across four inserts. The change in wall centerlines was 0.0495–0.0502 mm. The [corrected PETG audit](fit-slice.json) checks actual extrusions on both lids and the frame. Cooled dimensions, strength, wear, braking, noise and child use remain open. Thin shells can crush at screws, warp at the rails or creep around bearings. Use these parts for disconnected bench fit only.

The current mechanical build requires no wheel sensor or servo feedback. Use the IMU as the baseline in the separate controls work. For a future full wheel keep the low-cost optical option here. The working concept uses one fixed SEN0017 V5 per side and unequal contrasting sectors on the wheel. Its radial sightline at X65 Z195 is 97 mm from the axle, outside the 64 mm test wheel and the 58.34 mm fixed envelope. The future target is an 8 mm track, face at Y ±114.1 mm and nominal optical gap 13.4 mm. Verify the bracket, beams, cables, contrast and reversals on that wheel before relying on direction. No sensor bracket, electronic change or motor substitution is part of K28.

From the repository root, recheck the retained work with the recorded CAD and Bambu installations. These checks do not send a job.

```powershell
py -B design/roller-k28/check28.py
py -B design/roller-k28/audit28.py
py -B design/roller-k28/section28.py
```
