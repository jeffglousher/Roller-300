# K30 · Seam-down drive housing

**Use one K30 frame and two identical K30 lids together.** Neither half interchanges with K29. This is the two-drive center section for the eventual round chassis. The surrounding disk and electronics are outside this fit trial. Both continuous servos and the direct-drive wheel stack stay in place.

[Complete Limo-CAD assembly](review/Roller-300-K30.limo) · [Editable PETG project](plates/K30-Seam-Down.3mf) · [Preview only](plates/K30-Seam-Down.gcode.3mf) · [Record the fit](fit.csv)

![One lid lifted above the two 6907 bearings and single inner spacer](review/split.png)

## Where the halves meet

The split now runs through the axle at Z123 all the way to the servo. The lower frame prints with that face on the bed. Each lid prints on its flat outside roof. The frame has no projecting guide below the print plane. Two short pads on each lid locate it before the screws engage.

[Closed side](review/closed.png) · [Pads underneath](review/under.png) · [Open seam](review/seam.png) · [Bearing relief end view](review/end.png) · [Both drives](review/pair.png)

All dimensions are mm. X spans the rails. Y runs outward from the center towards each wheel. Mirror the coordinates for the other side.

| Feature | Lower frame | Each lid |
| --- | --- | --- |
| Outside width over servo, coupling, bearings | 51, 62, 83 | 51, 62, 83 |
| Changes of width at Y | 56.9, 79.8 | 56.9, 79.8 |
| Ends at Y | 0 to 127.50 on each side | 0.40 to 127.50 |
| Inboard bearing pocket | 83.00–93.80 | 82.60–94.20 |
| Outboard bearing pocket | 113.50–124.30 | 113.10–124.70 |
| Pocket width at seam | 55.20 | 55.64 |
| Opening between pockets at seam | 51.00 | 51.00 |
| Locator at X ±34.5, Y 104 | 7.24 × 14.28 recess, 3.6 deep | 7 × 14 pad, 3.2 proud, 1 lead chamfer |
| Servo clamp | Bed 30 below split, 20.16 wide | Contact 10.50 above split |

The [native split edges](split-edges.json) confirm both sides of the frame and the shared lid. The 0.80 center gap allows independent removal. Leave the lead exit open. Each locator allows 0.12 per side across the rails, 0.14 axially and 0.40 below its tip. The pads are near one end of the assembly. Keep the lid centered and level, since angular misalignment can consume the remaining clearance.

**The lower bearing seat keeps two curved contact regions.** Each side follows R27.60 for 45° from the split, then transitions tangentially to a 45° slope. A 6 mm flat closes the print at a depth of 36.03, leaving 4.97 to the outside. The relief avoids making a long shallow roof. It reduces the lower contact area, so check for rocking and local indentation. The upper seat retains its curved crown with 0.10 nominal vertical clearance. A 0.22 lateral sweep each way leaves a 0.44 flat at its apex and 0.32 side clearance. The lid has 3.40 of material over the crown.

Two 10 mm rings and one 21 mm **inner** spacer set 31 mm centers. The 41.30 between lower outer shoulders leaves 0.30 total nominal travel for the 41.00 stack. Each upper groove extends 0.40 beyond each lower end so the lid clears the axial stops. Verify real ring faces at the 51 mm opening. No load should pass through a seal. Neither half guarantees zero backlash or zero vertical movement. Even centered, settling against the two tangents could move a 55 mm race down about 0.14 mm. Measure the assembled axes.

## Parts for two drives

| Part | Total | Source or check |
| --- | ---: | --- |
| One-piece lower frame | 1 | [Native](frame/frame.limo) · [STEP](frame/frame.step) · [STL](frame/frame.stl) |
| Combined bearing and servo lid | 2 | [Native](lid/lid.limo) · [STEP](lid/lid.step) · [STL](lid/lid.stl) |
| Servo cushion and wheel liner | 2 each | [Free K28 shapes in TPU for AMS](../roller-k28/plates/K28-Inserts.3mf) |
| Adapter, printed hub, spacer, bare Ø128 wheel, threaded nut and fresh split pin | 2 each | [K26 reusable parts and one shared release fork](../README.md) |
| Continuous INJORA INJS035-360 and factory center screw | 2 each | Check actual teeth, screw engagement and case |
| Real 6907-2RS | 4 | 35 × 55 × 10 |
| M4 × 20 socket screw, flat washer, plain M4 nut | 12 sets | Six per lid. Check Ø9 × 0.8 washer and 7 across flats × 3.2 nut |

The [half frame](frame/frame-coupon.step) is a direct cut from the twin. Two rotated halves reconstruct the parent in both native Boolean directions. The [servo fastener STEP](strap/strap.step) is a hardware reference. The four underside tie positions remain for a later trial. No fixture screws, printed bearing substitutes, metal horn, belt, axle bolt or wheel sensor are part of this plate.

Each lid now uses the same screw height throughout. The servo pair moved out to X ±18.5 at Y 19 and down 10.2 from K29. The others sit at X ±35, Y 87.65 and 119.65. All six washer seats are at Z132.8 and the nut top faces at Z118.4. With a 0.8 washer and a 3.2 nut, the modeled screw extends 1.6 beyond the nut. Check full engagement and tip relief. Insert from the side and hold the nut until engaged. Catch it on release.

## Sliced fit sample

Open the editable 3MF as a project in Bambu Studio to use Prepare. The saved G-code opens in Preview. The project contains **only the frame and two lids**. X2D, 0.4 mm nozzle, PETG Basic, by layer, one wall, 5% gyroid, 22.5° infill direction. No supports, brim or prime tower. Retain four 0.10 mm layers between 20.40 and 20.80, with 0.20 elsewhere. Those thin layers preserve the clamp height.

The [final slice](plates/slice.json) estimates **158.98 g, 5 h 35 min, $2.22** at the saved rate. The broader rails and flat split cost about 23 g over K29. The plate has **1.28 mm minimum margin** to a 256 mm boundary. Check placement, bed alignment and adhesion before using it. Adding a brim or changing machine profiles requires a new layout check.

The [toolpath audit](slicing.json) matched all three placed meshes, both sets of lower grooves, both lids and the clamp steps. There were no slicer warnings. Each 6 mm pocket closure has 26 bridge paths up to 7.13 long. Servo bed paths span 20.63 across a 20.16 opening with ends on the rails. The longest interval between crossings or endpoints on the preceding layer fell from 47.98 to 27.47 mm after rotating the infill direction. This is a toolpath screening metric. Measure actual sag, particularly at the servo bed, side nut slots and over sparse infill. One wall leaves the seats and rails vulnerable to crushing, creep and cracks.

## Unpowered fit and service order

Use the [two-side inspection sheet](fit.csv). Keep the wheels unloaded and both servos disconnected. Stop at the first failed stage.

1. Cool the parts. Inspect the bed face for flare, bowed rails, debris in the recesses and bridge sag. Fit both empty lids straight down by hand. Check the seam at all four corners and swap the lids if one rocks. Never draw a gap closed with a screw.
2. Check each bearing on the Ø34.90 printed journal. Slide on A, the spacer and B, seating only through the inner rings. Lower the supported assembly into both grooves together. Start without the servo. Fit the lid and four bearing screws evenly across diagonals. Compare drag, ring motion, seal contact and axial float before and after. Reject shaving, binding, preload, rattle, ring creep or over 0.30 travel. Remove the lid before lifting the stack.
3. Check the real servo spline by hand before fitting the factory screw. **Both smooth Ø5.90 references intersect their Ø5.70 pilots by 0.10 radially.** The actual tooth fit remains unresolved. Never force the adapter on with the screw. Check the ear and case against a 20.16 wide, 40.50 high opening. There is no nominal height allowance for an oversize case. Check side clearance and alignment before considering a measured lateral shim. Omit old top shims.
4. Seat each TPU part in its socket alone, then try its PETG peg. Both original joints worked but felt tight. The retained K28 change adds just 0.05 per inner face, giving 13.90 and 24.90 openings. Reject folds or lost motion. Fit the wheel to the supported hub. Seat the printed nut naturally and insert a fresh pin with both catches recovered. Stop if the ports do not align.
5. Couple the servo and supported drive. Lower together vertically with the lead clear. Center the lid above the pads, lower it straight and start the four bearing screws before the servo pair. Check that the case is secure and uncrushed. Repeat across the frame and recheck the first side. Leave at least 0.15 at the hub parking face throughout travel. Reject over 0.10 axis error at either coupling end. Check without forcing the gearbox.
6. For wheel service support the wheel, pinch the pin with the fork, allow 52 mm for pin withdrawal, remove the nut and pull straight out at least 24 mm. Recover the liner. For complete drive removal catch the side nuts, **remove the lid first**, then lift the coupled unit straight up. The other drive can stay installed. Replace disturbed pins.
7. Measure outermost width over a turn with both stacks outward. Nominal width is 295.80. Allocating 0.30 outward per side leaves 3.60 total for dimensional error, other play, runout and measurement uncertainty. Count each effect once. Reject anything over 300 mm. Recheck after 24 hours.

## Verification and open issues

[Native reopen](review/reopen.json) retained 54 assembly features, 52 earlier views and six new views, with zero replay errors. Views 53–58 show the lifted lid, common seam, pads, complete pair, split and end relief. The full assembly was reopened in installed Limo-CAD. Native probes used the active bodies from that assembly. Frame and lid each exported as a single closed mesh. The [static screen](review/scan.json) covered 666 pairs. It evaluated 102 nearby pairs with native intersections and ran 37 self controls. The two servo references above are the only remaining static flags.

| Native check | Operations | Positive controls | Result |
| --- | ---: | ---: | --- |
| [Lid closure](closure.json) | 93 | 43 | Straight sweep, end relief and misalignment controls |
| [Stops](stops.json) | 51 | 20 | Lower axial limits, mirrored coupon, race and seal reference |
| [Access](access.json) | 86 | 26 | Side nuts, screw paths and washer lands |
| [Motor and coupling](drop.json) | 27 | 14 | Centered drop, parking gap clears at 0.59 inward and hits at 0.61 |
| [Open lift](lift.json) | 39 | 18 | Centered installation and reverse removal with lid off |
| [Order](order.json) | 14 | 9 | Seated wheels clear. Both actual wheels hit seated lids at 14 mm lift |
| [Service](service.json) | 53 | 22 | Rotation, axial pull, fork and driver access. Two blocked vertical paths with lids on |

The 363 operations include 152 designated positive controls. The two blocked service rows remain findings. The order check reproduces them independently. Centered swept bounds exclude tilted approaches, dexterity, wire flex and deformation. Bearing lift clears at +0.09. At +0.12 a 0.36 × 8 × 0.015 solid lies inside both roof and raised bearing. A further 0.10 shift of the probe puts it outside the bearing. This bounds interference without depending on the failed triangulation of a thin lens.

[Rejected attempts](rejected/README.md) are separate from these results. The [frame record](frame/build.json), [lid record](lid/build.json), [view record](review/views.json) and toolpath audit bind the native and slicer builds and inputs. Run these read-only checks in the repository root with the recorded installations.

```powershell
py -B design/roller-k30/check30.py
py -B design/roller-k30/audit30.py
py -B tools/check_ci.py
```

No K30 print or power command was sent. Physical fit, strength, PETG creep, TPU compliance, fatigue, noise, powered behavior and child use remain unqualified. The next decision depends on the cooled fit measurements and actual spline engagement.
