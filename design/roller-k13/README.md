# Roller K13 · 31 mm bearing span

> Historical one-drive study. For the current two-drive fit, use [K26](../roller-k26/README.md).

[Interactive section and TPU paths](review.html) · [Complete native assembly](review/Roller-300-K13.limo) · [Native section](overview/K13-stack.limo) · [Fit card](PRINT.md) · [Parts register](register.json) · [Blank record](measurements.csv)

**29 December 2026 · One unpowered drive.** The servo and wheel stay in position. K13 moves the servo-side bearing, its cap, captured nuts and screws 10 mm inboard on each hand. Use the new [hub](shaft/receiver.step), [spacer](shaft/inner.step) and [frame coupon](mount/frame-coupon.step) together. Both [caps](mount/keeper-in.step) and the [small wheel center](../roller-k12/shaft/wheel-center.step) keep the K12 geometry. The coupon is an exact half of the [integrated frame](mount/frame.step). No full wheel required for the trial. K12 remains the 21 mm span reference.

## Section from servo to wheel

![Upper half of the assembled bearing stack](detail/stack.png)

| Element | Distance from center plane in mm | Function |
|---|---:|---|
| Servo square and TPU cushion | Cushion 58.10–65.70 | Mouth at 57.50, cushion recessed 0.60. Input and stop pads unchanged. |
| Hub shoulder | Ends at 83.00 | Ø39.60 contact on inner ring A. Socket roof ends at 72.90, outside transition begins at 80.60. |
| 6907 A | 83–93 | Center 88. Inboard cap end faces the servo. |
| Single inner spacer | 93–114 | 21 long, Ø39.60 outside, Ø35.30 bore. No outer spacer. |
| 6907 B | 114–124 | Center 119. Wheel center seats at 124. Outboard cap face at 124.30. |
| Wheel liner | 124.35–129.90 | Torque transfer to wheel center. Threaded nut and lateral split pin unchanged. |

**31 mm between bearing centers, 41 mm between rotating shoulders, 41.30 mm between fixed cap faces.** Nominal axial allowance is 0.30 mm for the pair. Four M4 cap screws remain at X ±35 with row centers at 87.65 and 119.65, 32 mm apart. Slide the stack over the Ø34.90 journal from the thread end. Place it in the Ø55.20 straight open saddle. The two identical caps face opposite directions. Their 3.20 mm end walls narrow to Ø50.40, overlapping each bearing OD by 2.30 mm radially. No ledges under the bearings. Hold the stack while either cap is off. The two stationary frame pads stop the bare hub during center removal.

Use two [6907 sealed bearings](https://bearingfinder.ntnamericas.com/item/deep-groove-ball-bearings/single-row-radial-ball-bearings/6907llu), 35 × 55 × 10. Measure the real rings, seals, fillets and contact marks. Bearing proxies represent the complete envelope. The [6007](https://bearingfinder.ntnamericas.com/item/deep-groove-ball-bearings/single-row-radial-ball-bearings/6007llu) uses 35 × 62 × 14 and belongs with [K11](../roller-k11/README.md).

At the nominal 125.10 mm tread midpoint the overhang beyond B remains 6.10 mm. A two-support [static equilibrium model](https://engineeringstatics.org/Chapter_05-2d-rigid-body-equilibrium.html) gives reaction magnitudes of 6.10/31 and 1 + 6.10/31 times radial load, with opposite directions. Against K12 this reduces A's reaction by 32.3% and B's by 7.3%. It leaves the bending moment at B unchanged. The real contact line, shaft flex, tilt, cap loading and frame stiffness still require testing.

## TPU for AMS

[Plate 02](plates/02-TPU-gyroid.3mf) contains the servo cushion and wheel liner on one by-object job. **2.65 g, 18 min 13 s** estimated. [Bambu's sheet](https://store.bblcdn.eu/s8/default/0b83dc5419534babb4287686cb8c7375/Bambu_TPU_for_AMS_Technical_Data_Sheet.pdf#page=1) rates this filament at Shore 68D. It lists a 0.4 mm nozzle, 30–35 °C PEI bed with glue and dry storage below 20% RH. [Specimen size research](https://www.sciencedirect.com/science/article/abs/pii/S0142941820306243) shows why thin cross sections often respond weakly to nominal infill changes. [TPU gyroid compression experiments](https://doi.org/10.1016/j.addma.2021.102555) relate response to actual solid fraction. Different materials, dimensions and load modes prevent transferring stiffness numbers to these joints.

Both earlier jobs requested 15% gyroid. Four walls consumed the available space. [Eight trial slices](tpu-study.json) compared one and two walls at 15% and 25%, with three top and bottom layers, 0.60 mm roof and zero minimum sparse area. Two walls at 15% leave two contour passes on each available face and more internal space than 25%. One wall took out more material at the cost of a single skin along each loaded face. It is excluded from the pack. PETG remains at four walls. No changes to the free contact shapes or installed envelope. The nominal 2.65 mm drive lands still fit a 2.50 mm gap. The wheel liner has only 1.50 mm remaining across the center of each recess by the [actual cutter dimensions](../roller-k7/hub7.py).

| Saved part | Four-wall sparse layers | Two-wall sparse layers | Model extrusion change |
|---|---:|---:|---:|
| Servo cushion | 0 of 38 | 32 of 38 | −13.84% |
| Wheel liner | 0 of 28 | 22 of 28 | −13.29% |

[Final toolpath audit](tpu-paths.json) counts positive XY extrusion in model features, excluding brims, startup and retraction. The comparison shows nominal bead outlines on layer 13. Both new sections have a gap with about 0.49 mm clear radius where earlier paths deposited material. Small regions of gyroid remain bounded by walls and gap fill. Actual cavities depend on flow and cooling. No spring rate, backlash, durability or damping result follows. Check the wheel liner and cushion independently against the old samples before combining. Use the [comparison procedure](PRINT.md). Reject dead travel, walking, slip, set or crushed walls.

## Design checks and limits

- The [shaft](shaft/build.json) and [mount](mount/build.json) replayed on installed Limo-CAD build 4e5a3dfd73b0be2e1f7d81644f82136907d8363a. All five newly exported print meshes are closed single components. The [assembly](review/views.json) and [independent reopen](review/reopen.json) retain 55 features, 29 views and zero feature errors. Select 03 for the trial or 25 for assembly order. The [section](overview/views.json) has 15 views, including 02 for the upper stops and 11 for the lower saddle. The authoring documents include overlapping export alternatives.
- [Installed screening](installed.json) checked 55 positive controls and 185 distinct candidate pairs with fresh scratch bodies. Native bounds padded 0.501 mm selected 162 of 1,378 full pairs and 51 of 210 coupon pairs. Both smooth servo proxies intersect the adapters as before. The [unchanged interface check](../roller-k11/mating.json) confines the overlap to the spline region. The Ø5.90 smooth proxy and Ø5.70 pilot do not model the teeth. **Actual spline seating and center screw engagement remain unresolved.** Measure before docking, never force. Thirty unconfirmed projected-hole warnings remain. Source metrics matched on replay. Empty intersections alone establish no positive clearance.
- [Bearing checks](bearing.json) cover the unobstructed lower bore, cap identity, end stops, inner contact masks and the bearing loading stroke. The 62 mm OD rejection tool in this run is 24 mm long. [Supplemental gauges](gauges.json) independently reject the 14 mm wide 6007 at both seats and check a solid Ø40.99 envelope from 72.901 to 80.599, an uninterrupted journal core, and the old short spacer. The 7.70 mm transition margin is axial geometry, not a strength rating.
- [Service checks](paths.json) cover vertical installation and lift, 0.59 clear and 0.61 blocked at the pads on both hands, unchanged servo and output zones, half-frame identity and four retained chassis references. [Access checks](access.json) test side nut and Ø9 upper tool corridors, cap lift and wheel withdrawal. Hold the nuts during assembly. Remove the complete wheel before lifting the caps. The actual servo lead, tools, hand access and case fit need a physical trial.
- [Saved slices](plates/verified.json) verify object order, materials, mesh placement, temperature, extrusion and zero support moves. No support material authorized. The longer frame coupon adds 10.61 g over K12. The five-job total includes both TPU samples, the wheel center, both caps, unchanged K11 plate 01 and new PETG parts. Reuse the K10 nut and fork. The full rim and full 255 mm frame are for design review. Bed edge margin on the whole frame is unresolved.
- Nominal overall width stays 296.60 mm. Per side allow 0.30 pocket movement, 0.15 internal bearing play, 0.40 location, 0.35 runout and 0.20 joint, clamp and print variation. The resulting 299.40 budget leaves 0.60 before 300. Keep individual allocations, 149.90 per side and 299.80 overall as receiving limits. Measure actual width under reversal. Reject preload, drag, cap lift, outer-ring creep or excessive float. The longer upright journal, printed threads, split pin, upper-only cap stops, spacer parallelism and PETG creep remain structural risks.
- **Next gate** is the [unpowered one-drive check](measurements.csv) with received hardware. Both-hand physical fit, load, fatigue, noise, guarding, power and child use remain open. No printer or powered hardware commands. Electronics, S31 and earlier studies are unchanged.

From this directory run `py -B check13.py`, `py -B slice13.py` and `py -B paths_tpu.py` for retained checks. The assembly and native inspection scripts create new artifacts and require unused destinations. Roller mechanical retains K13 under 64 MiB until superseded and no longer referenced.
