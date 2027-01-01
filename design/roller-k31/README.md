# K31 · Circular chassis study

**Design review only.** [Open the full assembly in Limo-CAD](review/Roller-300-K31.limo) and start at view 59. [Open the editable frame](integrated/Chassis.limo) for the two rail changes. [K30](../roller-k30/README.md) remains the smaller fit trial. No print, power, purchase or change to the electronics package.

![Twin-drive chassis with full-size wheels, viewed from the battery end](review/assembled.png)

## Decision

Use the existing twin-drive housing as the crossmember. Print the lower halves of two stationary discs in one piece with it. Keep the drive lids independent and close each disc with an identical lift-off arch. Keep the middle open for now. This gives us a round attachment surface at both ends without trapping the battery, tying the bearing clamps together or adding a second load frame. A later skin can come off in sections between the discs. No skin, skin fasteners, guards or impact protection are modeled.

[View 60](review/frame.png) shows the single lower. [View 61](review/split.png) lifts the arches 52 mm for clarity. [View 62](review/bay.png) faces the controller. [View 63](review/side.png) hides the wheels. Front is **left** in that view. [View 64](review/service.png) illustrates 110 mm of the rear slide. Amber represents the battery gauge. Violet represents two simple packaging boxes. The carrier and both arm shapes are real CAD. Leads, bands, charger, board fittings and arm fasteners are omitted from this visual assembly. Views 1–58 retain their earlier definitions for inspection, with the new lower at body 31. Use the original files for historical build combinations.

![Side projection, showing the exposed front and rear volumes](review/side.png)

### What governs the next revision

- **The envelope is open at both ends.** A Ø160 × Ø152 continuous tube spanning Y ±105 intersects the pack and its carrier in [native checks](fit.json). With the proposed Ø188 discs the controller box still reaches X +145.112 and the rear pads and pack reach −128. These project 51.112 and 34 mm beyond the respective disc extremes, even 22.112 and 5 mm beyond the Ø246 tire extremes. Increasing the diameter alone cannot enclose this package inside the wheel silhouette. Keep front access and the rear slide open. Protect the exposed controller and put a replaceable contact surface ahead of the vulnerable rear pads if the measured pitch warrants one. Check the dock and removal path first.
- **Rear clearance collapses as the body rocks.** Assume a rigid 123 mm axle height, level ground and no compression. The [S05 pads](../../electronics/stack-05/frame.py) at X −128, Z30 reach the plane at 15.023° rear down. The gap is 123 − 128 sin θ − 93 cos θ in mm. [Native floor intersections](integrated/pitch.json) bracket it. The carrier clears at 14.9° and intersects at 15.2°. The battery gauge still clears there. At 10° the pad has 9.19 mm left. This is one pair of parts, not a dynamic prediction or an all-vehicle tip limit. Tire deflection, print error, floor irregularity and lower hardware matter. Weigh the assembled parts and measure static pitch, dock height and both tilt directions with an inert load before freezing the outer surfaces. At a chosen 20° rear-down design case, these corners would need about 8 mm more vertical ground clearance in that pose even before adding margin.
- **Service sets the split.** The full tire blocks both outboard lid drivers on each side. The arch blocks the lid exit. Install drive and lid, then arch, then wheel. Reverse that order for drive work. The controller and harness may need to be removed for nut or cable access.
- **Width** is 296.60 mm nominal over the two full-size rim rings. Allowing the full 0.30 mm axial travel outward on each side leaves 2.80 mm combined for print variation, other play, runout and measurement uncertainty. Check the maximum through a full turn with both sides outward, then after settling. Reject above 300 mm. Do not pair these discs with the Ø128 trial wheels. Their radius is 30 mm smaller than the chassis radius.

## Interfaces and parts

All dimensions are mm. X forward, Y along the axle, Z up. The seam and axle are at Z123. Disc radius 94 leaves 29 nominal at the belly and places the top at 217. The two 4 mm plates sit at |Y| 78.5–82.5. Between their inner faces there is 157 mm before local features. The ears narrow that to 134 locally. The 85 × 32 opening in each arch clears the 83 wide, 31 high lid section. The new joints have flat seats and screw clearance only. Add short, broad registration steps before using them to align a skin. Check the arch roots and the lower plate junction for bending, fatigue and layer separation.

| New or reused group | Qty | Interface |
| --- | ---: | --- |
| [Integrated lower STEP](integrated/base.step) · [STL](integrated/base.stl) | 1 | Includes lower discs, K30 bearing pockets, servo rails and four S05 tie stations |
| [Arch STEP](parts/arch.step) · [STL](parts/arch.stl) | 2 | Identical, turn the second 180° about Z. Two M4 × 20 sets each at X ±66, |Y| 73 |
| [K30 drive lids and paired drive parts](../roller-k30/README.md) | 2 sides | 12 M4 × 20 sets. Two continuous servos and factory center screws, four real 6907-2RS at 31 centers, retained printed hubs, spacers, couplers, threaded nuts, fresh pins and TPU for AMS inserts |
| [Full wheel, tread and rim ring](../roller-k23/README.md) | 2 sets | Replace the Ø128 test discs. Four M4 × 20 screws and nuts per rim without washers |
| [Existing S05 slot and arms](../../electronics/stack-05/README.md) | 1 slot, 2 arms | Four M4 × 20 sets into the lower at X ±11, Y ±49. Arm hardware separately includes four M4 × 16 sets at X ±11, Y ±34 |

A set includes one socket screw, one flat washer and one plain nut. The above M4 × 20 subtotal is **28 screws, 28 nuts and 20 washers**. That exceeds the pictured kit's original 20 screws of this length by eight even before use or losses. Count actual stock. Controller hardware is separate. No motor, sensing, electrical or battery changes.

### Proposed bench order

1. Check K30's real spline, case, insert fit, axial freedom and seal clearance separately. Fit empty lids and arches without drawing warped seats together. Check arch alignment with the lid in place. Keep the drive unpowered.
2. Fit the side nuts with the rails accessible. Load the supported drives vertically and seat the lids before the arches. Check both leads. Verify the four tie nuts before covering them. Hold loose nuts during inversion. The positive-X approach to a servo nut may be lost after the controller goes on.
3. Fit arms to the slot first per S05. Offer that subassembly from below and tighten through the four hollow posts. Check each actual nut, lead, tool approach and connector latch. Prove this full approach and its reverse before releasing a build. Keep the arch screws accessible. Install wheels last and check the printed nut, fresh split pin and release fork against the full rim.
4. For drive service support the wheel and remove the pin, nut and wheel, then the arch and lid. Capture the loose nuts. Remove interfering package parts as needed. Straight axial withdrawal is checked for the wheel volume. Pin manipulation, fingers, harness flex and the complete joined service sequence remain open.
5. With dock clear, lead removed and both straps open and held aside, support an inert gauge and slide it rearward 170 mm. The entire rigid gauge sweep clears the mechanical lower. A 1.8 mm rise clears and 2.2 hits the original central bed. This does not allow raising the gauge that far inside the guides. S05 still relies on strap friction for rear restraint. Check migration and the inherited 0.322 mm USB-release-to-RUN gap. Do not use the connector for retention.

## Evidence and limits

- The [first lower](parts/Chassis.limo) is rejected. Both arms cut into the wider K30 servo rails over X24–25.5, |Y|32–44. The [revised lower](integrated/build.json) removes 2.5 locally from the +X face to X23 at |Y|31–45 and up to Z116.2. It leaves 6.8 under the seam. [Recheck](integrated/recheck.json) confirms 1 mm nominal clearance on both sides. Moving the arms 0.9 inward clears and 1.1 hits. A 1.2 lateral shift also hits. The earlier [aborted probe](integrated/clearance.json) reused a sketch name and supplies no pass evidence.
- [Drive checks](drive.json) include the [K23 full wheel](../roller-k23/roll.json) coaxial rotation and 70 mm outward sweep bound on both hands. [Joint checks](joints.json) cover side nut entry, Ø9 straight drivers and lift corridors. The initial 48 fit, 48 drive and 61 joint operations include controls. The 29-operation recheck proves the revised solid is a subset of the original and bounds all changes to the two rail windows. Only previously empty intersections with the uncut lower carry over by removal of material. Controls on the old body remain historical. Wheel rotation relative to its own hub, loaded runout and continuous motion of other mechanisms are separate.
- [Fresh native reopen](review/reopen.json) matched 70 features and 64 views with zero replay errors. The [installed scan](review/scan.json) screens 1,275 distinct pairs on 51 bodies with 0.501 padding. It ran 137 close-pair intersections and 51 self-controls and restored the sources. The 14 rotating wheel parts are covered separately. **Four flags remain recorded.** Both Ø5.90 smooth servo references intersect the Ø5.70 pilot by 0.10 radially. Tooth fit requires real hardware. The other two flags involve the board box versus the support arms.
- [Actual S05 board](integrated/board.json) uses the embedded 80-solid STEP and both original transforms. Both direct arm intersections are empty, while both rectangular proxies intersect. The separate containment Cut returned residual geometry even in a [0.25 enlarged box](integrated/expanded.json). The residual bounds lie inside the box. A small sample through the installed board intersects and clears when raised. **Containment remains inconclusive.** Do not certify the box as a substitute for that compound or infer a kernel cause. Verify individual components before freezing the package.
- A conservative bounds check against 303 non-drive [S05 entries](../../electronics/stack-05/assembly.json) puts PD 7 at least 2.20 from the new plates, PI 6 at least 1.10 from ears and PI 7 at least 3.61 from arch driver boxes. FC 6 is only 0.75 from the existing stepped housing envelope. These are box separations with the recorded routes. Real cable slack, bends and assembly motion remain open.

### Support-free slicing screen

| Editable project | Orientation | Estimated PETG | Estimate |
| --- | --- | ---: | ---: |
| [Integrated lower](slices/lower/K31-lower.3mf) | Seam down, 45° on bed | 118.79 g | 4 h 39 min |
| [Both arches](slices/arches/K31-arches.3mf) | Outer faces down | 51.37 g | 1 h 29 min |
| New prints only | Two plates | **170.16 g** | **6 h 08 min** |

[Lower](slices/lower/evidence.json) and [arch](slices/arches/evidence.json) checks used X2D, 0.4 mm nozzle, PETG, one wall, 5% gyroid, 22.5° infill direction and by-layer printing. No supports or slicer warnings. No jobs sent. The lower includes the full twin housing. This is neither extra mass over K30 nor a whole-vehicle total. The lower has only 3.20 mm minimum bed margin. Check first-layer expansion, tall 4 mm plate stability, sag at bridges, ear clamp crush and warping. One wall is a fit setting only. Neither strength nor reliable support-free printing has been demonstrated physically.

Run `py -B design/roller-k31/check31.py` from the checkout to check source bindings, preserved findings, scan coverage, boolean receipts, project settings and pose margins without regenerating CAD. The retained study is under 32 MiB. Preserve failed evidence and original design files. Next work is rear clearance and protection, arch location and a real service rehearsal. Physical fit, retention, running behavior, noise, durability and child-use qualification remain open.
