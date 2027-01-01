# K29 · Matching bearing housings

**For the next disconnected fit use the [K30 frame and lids](../roller-k30/README.md) together.**

The [K29 PETG project](plates/K29-Matched.3mf) records the previous fit trial. It includes the grooved K28 frame and two new K29 lids. A smooth K26 frame needs replacement. Reuse a grooved K28 frame if already printed and undamaged. The two lids are identical, rotated 180° from one side to the other.

[Complete native model](review/Roller-300-K29.limo) · [Exploded view](review/split.png) · [Inside of lid](review/under.png) · [Both drives](review/pair.png) · [Fit sheet](../roller-k28/fit.csv)

![Mating outline and seam on one drive](review/closed.png)

## What was wrong

The user reported different top and bottom footprints, a smooth lower seat and retaining features in the lid. The [K26 slice comparison](compare.json) confirms continuous lower walls on both sides. The lid had one long recess with end lips. The [native contact edges](faces.json) show an 83 × 47.70 mm rectangular lower bearing block. The old lid started 0.80 mm later and had 3.50 mm corner cuts. The K28 lower grooves corrected where the bearings sat. The K28 lid retained the outline mismatch. Clear interference checks alone had missed this issue.

K29 uses the same square corners and the same 83 × 47.70 mm perimeter at the bearing split. All four saddle screw holes line up. The servo rails now have full-length seats on the lid, 11 mm wide with the same 46 mm outside width as the frame. The two separate lids leave 0.80 mm between them. The lead opening, ear clearance, coupling space and access from the sides remain open. The servo pad sits 0.30 mm above the rail faces. Do not add the old top shims.

### Two pockets on each half

All measurements below are mm from the center plane toward the wheel. Read the opposite side the same way.

| Feature | Lower frame | Lid |
| --- | --- | --- |
| Outside edges | 79.80–127.50 | 79.80–127.50 |
| Inner bearing pocket | 83.00–93.80 | 82.60–94.20 |
| Outer bearing pocket | 113.50–124.30 | 113.10–124.70 |
| Seat diameter | 55.20 | 55.40 |
| Opening at shoulders | 51.00 | 51.00 |

Each lid pocket extends 0.40 mm beyond the lower pocket at both ends. That gives the bottom control of axial location, with 0.15 mm left after 0.25 mm straight axial lid shift. The two bearing envelopes start at 83 and 114. The 31 mm center spacing and 21 mm spacer stay unchanged. The stack has 0.30 mm total nominal axial travel. Separately, an individual inner bearing can slide 0 to +0.80 in its groove and the outer one −0.50 to +0.30 relative to the model.

**Center the lid on the bearings before lowering.** The 0.20 mm nominal radial gap at the crown is smaller than the available 0.25 mm sideways locator motion. A centered bearing clears at 0.18 mm sideways offset and hits the upper seat at 0.22 mm. Use hand pressure only. Keep the lid centered and level. Locator clearance alone does not guarantee assembly. Check for rubbing and outer-ring motion. At radius 25.5 mm, inspect the actual seal and ring face. A shoulder must bear on steel only.

## Print and fit

In Bambu Studio open the editable [PETG project](plates/K29-Matched.3mf) as a project. The [saved slice](plates/K29-Matched.gcode.3mf) is for Preview. The X2D estimate for this plate is **135.99 g, 4 h 53 min 34 s, $1.90**. This adds about 9.2 g over the K28 plate. Keep the frame upright and both lids roof down. Use the saved 0.4 mm nozzle, one wall, 5% gyroid and no supports for these low-material fit samples. Preserve the four 0.10 mm layers from 20.40 to 20.80 mm. Both clamping openings are 40.50 mm in the toolpaths, before real print error. Budget no extra case height. Check cooled parts for sag at the nut slots and the bearing arches, warping along the longer rails and cracks at the screws. The largest interval in the bridge screen was 27.93 mm between previous-layer path crossings or endpoints. Physical sag is unmeasured.

| Assembly item | Qty | Source |
| --- | ---: | --- |
| Lower frame, grooved | 1 | [K28 native](../roller-k28/parts/frame/frame.limo) · [STEP](../roller-k28/parts/frame/frame.step) · [STL](../roller-k28/parts/frame/frame.stl) |
| Combined top, both pockets | 2 | [K29 native](lid/lid.limo) · [STEP](lid/lid.step) · [STL](lid/lid.stl) |
| Small cushions and large liners | 2 each | [K28 TPU for AMS](../roller-k28/plates/K28-Inserts.3mf) |
| Adapter, hub, 21 mm spacer, bare wheel, printed nut and fresh pin | 2 each | [K26 parts and shared release fork](../README.md) |
| Continuous servos and matching center screws | 2 each | INJORA INJS035-360 |
| Real bearings | 4 | 6907-2RS, 35 × 55 × 10 |
| Screws, flat washers and plain nuts | 12 each | M4 × 20 socket caps, six sets per side |

**Both original TPU joints worked and were equally tight.** Keep the small K28 trial change for both. The cushion opening goes from 13.80 to 13.90 mm and the liner opening from 24.80 to 24.90 mm. Each inner face moves 0.05 mm. No further clearance was added in K29. Outside fits, PETG pegs and sockets stay unchanged. This targets the inside flats. First seat the TPU by itself, then insert the peg to separate outside friction from peg tightness. Compare against the original pieces and reject folds, free play or a loose reversal. The new fit is unmeasured.

1. Inspect the empty split. Align the rectangular bearing blocks, check both locator pads and the motor rails. Seat the lids by hand without screws. If the center faces touch, check the 0.80 mm seam for flare or warp.
2. Trial one side with the lid off and servo disconnected. Lower both real bearings and spacer on the supported journal together. Hold the side nuts and start the four bearing screws diagonally. Inspect the seal, free movement, axial play and change in drag. Stop for preload, rattle or more than 0.30 mm pocket travel.
3. Lift the lid, then the supported unit. Check the adapter on the real spline by hand. Fit the coupled drive, lead clear, and start the two servo screws last. Do not pull the lid down with a screw. Repeat on the opposite side and recheck the first. See the [full bench sequence and release order](../roller-k28/README.md#first-fit-and-removal). Remove the lid before vertical lift. Support the wheels and do not force the gearbox to turn.
4. Recheck the parking gap (at least 0.15 mm), axis offset (at most 0.10 mm), pin recovery, seal clearance, play and width through rotation. Nominal width is 295.80 mm. After allocating 0.30 mm outward movement to each side, 3.60 mm remains for all other variation, play, runout and measurement uncertainty combined. Reject above 300 mm.

## Verification and limits

[Reopen](review/reopen.json) retained 54 assembly features and all 48 earlier views with zero replay errors. Use 49–52 for the new exploded, seated, underside and complete pair views. Older views reflect current replacement bodies. The [static screen](review/scan.json) covered 666 pairs, 102 close intersections and 37 self controls. The two Ø5.90 smooth servo placeholders still overlap the Ø5.70 adapter pilots by 0.10 mm radially. Check actual teeth and factory screw engagement before accepting the adapter. Never draw it on with a screw.

All 235 new operations matched expectations, including 95 positive controls. The [corrected sweep](closure.json), [stops](stops.json), [open installation and removal](lift.json) and [fastener access](access.json) cover the current geometry. The [K28 motor drop](../roller-k28/drop.json) uses the same frame, ear and input with the lid off. The [plate checks](slicing.json) inspect actual step boundaries, the outside edges, both grooves on each half and the bearing locator paths. Support generation is off. No job was submitted.

Two early tests remain outside the accepted results. The [first gauge](close.json) missed an axial overtravel control because it stopped 0.50 mm short. The [second gauge](close-full.json) applied +0.80 mm to both bearings. That places the outer bearing 0.50 mm through its lower stop. The corrected check computes limits from each installed bearing's native bounds. The impossible position must be blocked by the lower shoulder. Positive controls also require a collision past each upper pocket end. Straight vertical sweeps do not certify angular insertion, hand dexterity, wire flex, printer accuracy or elastomer behavior.

Recheck retained evidence from the checkout using the recorded local installations.

```powershell
py -B design/roller-k29/check29.py
py -B design/roller-k29/compare29.py
py -B design/roller-k29/audit29.py
py -B tools/check_ci.py
```

The current bench gate is physical, unloaded and disconnected. Strength, fatigue, noise, braking and child use remain unqualified. No motor, sensor or electronics changes.
