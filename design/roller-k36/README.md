# K36 · Full-diameter PETG test wheel

**[Open the editable X2D plate](plate/K36-Wheel-246.3mf)** · [Wheel model](wheel/K36-Wheel-246.limo) · [Twin-drive model, view 67](review/Roller-300-K36.limo) · [STEP](wheel/wheel-246.step) · [STL](wheel/wheel-246.stl)

![Full-size wheels on the lightweight chassis coupon](review/pair.png)

## What this wheel tests

The single PETG wheel runs directly at the intended **246 mm outside diameter**. It replaces the Ø128 bench wheel on either [K35 drive](../roller-k35/README.md). Print one, check it, then repeat the same plate for the opposite side. No new bearings, fasteners, tire or ring. Keep using the internal TPU liner. The center is integral. Save the old wheel.

This gives 123 mm axle height and 82 mm nominal level clearance under the housing, up 59 mm. One revolution travels 772.8 mm without slip, 1.92 times as far as before. At the same axle torque, ideal tangential force is 52% of the Ø128 value. The hard, narrow contact patch changes slip, noise and braking. Do not add the original tire on top of this diameter.

**A light-duty test candidate only.** The estimated pair inertia from deposited plastic is 0.00108 kg·m², about 15% of the [K23 wheel, ring and tire pair](../roller-k23/moment.json). Both estimates exclude drive hardware. The axle height is representative. Acceleration, traction and stopping with the final tires will differ. The [K23 study](../roller-k23/README.md) estimated 300.65 g for each complete treaded wheel. This bare coupon saves about 78% per side.

## Print

| X2D, textured PEI, PETG Basic | One wheel | Two identical runs |
|---|---:|---:|
| Material | 65.11 g | 130.22 g |
| Slicer time | 1 h 57 min | 3 h 54 min |
| Filament at the saved rate | $0.91 | $1.82 |

Open as a project to retain Prepare. The desktop reported 21.65 m and 85 layers. Leave filament 1 on the main 0.4 mm nozzle under **Custom** grouping. Automatic grouping reported a missing filament assignment. The saved mapping sliced successfully. Check the physical spool and plate before printing. No print was submitted.

- Use the saved flat outboard face down with the socket pointing up. Minimum bed margin is 5 mm. Supports, brim and tower are off. The [plate image](plate/top.png) shows the footprint. The raw STL is in assembly coordinates.
- One wall loop with 0.48 mm outer line width, 5% gyroid, four top and three bottom layers. Keep the variable-height transitions at the 10.3 mm wheel thickness, collar bevel and 16.3 mm total height. The nominal 0.2 mm layers reduce to 0.1 mm around these changes.
- The 500 mm² minimum sparse infill area fills the small protruding collar solid. The main web stays sparse. The eight 14 mm spokes have tangent blends of about R7.26 at their roots and R10 at the rim. The uninterrupted rolling band is 10.5 mm deep and 10.3 mm wide. The shape puts continuous paths along each spoke and around the rim.
- The lightest [three-top-layer trial](trials/5.json) used 58.96 g. The [solid collar](trials/socket.json) added 2.02 g. The [fourth top layer](trials/faces.json) added 4.13 g and reduced the peak bridge interval from 18.59 to 15.29 mm. Dropping to [4% gyroid](trials/skin4.json) saved 2.07 g but increased that interval to 37.51 mm. The metric uses prior-layer track crossings and endpoints. Real bridge sag is unmeasured. Local modifier trials varied between slices and were dropped. The modifier STL is a trial volume only. The release project has one normal part and no modifier.

## First article

1. Disconnect power and support the chassis. Check the cooled wheel on a flat surface for warping. Inspect both sides of every spoke root, the rim seam and the closed faces for gaps or whitening. Check the collar and drive flats. Reject cracks or a warped wheel.
2. Remove the existing pin with the release fork, unscrew the nut and pull the wheel straight outward. Keep 52 mm clear for the pin. Transfer the intact [TPU liner](../roller-k28/README.md#tpu-for-ams). Fit the new wheel with the collar toward the bearings. Hand-seat the existing nut and use a [fresh split pin](../roller-k20/pin/K20-pin.3mf). Check both catches. Do not back off the nut to pass the pin. Mark the wheel, hub and nut. Remove the lid first if lifting a complete drive.
3. Start with the servo decoupled. Check rotation and use a fixed pointer at the rim to record radial and lateral runout. Check actual bearing endplay ≤0.30 mm, free seals, ≥0.15 mm parking clearance and no rubbing at both axial limits. Nominal width remains 295.8 mm at the hub and nut. Charging 0.30 mm travel per side leaves 3.6 mm combined for remaining play, print error, runout and measurement uncertainty. Measure ≤300 mm through a full turn.
4. **Test one wheel before printing the second.** Support the other axle at the same height. Lower the unpowered, empty coupon gently onto the test wheel on a level surface. Check once with a spoke vertical and again halfway between spokes. Measure axle height under the coupon’s own weight, then remove the weight and recheck runout. Stop for buckling, permanent set, whitening, loose hardware, increased wobble, pin movement or rubbing. Record results in the [trial sheet](trial.csv). Never roll on a mixed pair of wheel sizes.
5. After both sides pass, check unloaded hand rolling with the servos decoupled and repeat after 24 hours. One-wall PETG is vulnerable to dents, spoke twisting and clamp creep. This test has no rider or payload rating. Keep hands, tape and wiring outside the spokes and exposed couplings. Hold powered and floor-drive tests pending physical acceptance, guarding, independent support and the [CyberBrick bench checks](../roller-k23/BENCH.md). No child use.

## Evidence

- [Native reopen](review/reopen.json) retained all 66 K35 views and added 67–70 for [assembly](review/pair.png), [wheel](review/wheel.png), [release](review/service.png) and [level](review/level.png). It replayed 54 features with zero errors. The shared wheel import is the only changed definition. Earlier view names describe their historical cameras. The original K35 file still contains the Ø128 wheels.
- The [static screen](review/scan.json) accounted for 666 pairs, 102 close native intersections and 37 self controls. The two existing smooth servo spline proxies still overlap the adapter pilots by 0.10 mm per side. Hand-check actual splines if disturbed.
- [Service](service.json) and [installation order](order.json) cover 96 operations with 44 positive controls and preserved sources. The original center is unchanged within Ø50. The new material clears both housings through rotation and outward withdrawal. The nominal inner face gap beyond the socket is 2.50 mm. A 1 mm inward displacement of the rim envelope still clears the near housing. Check the actual gap under flex. The pin tool and twelve straight driver approaches clear. Lifting a complete drive with its lid seated remains blocked on both sides. Actual wheel contact was confirmed at 14 mm lift.
- [Offline audit](plate/audit.json) and [slice report](plate/slice.json) show one closed mesh, no warnings, no support paths and placement within 0.0001 mm of the exported STL. The repeat slice reproduced the selected G-code hash. All 52 rim layers, 832 spoke-edge checks, 36 layers with the four drive flats and all 33 solid collar layers passed. No physical trial or load proof has been performed.

From the repository root run `py -B design/roller-k36/check36.py` for retained checks or `py -B design/roller-k36/audit36.py` to repeat the offline slice. Keep the earlier hardware and electronics projects unchanged.
