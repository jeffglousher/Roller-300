# K34 · One-plate chassis coupon

**[Open the editable Bambu Studio project](plate/K34-Housings.3mf)** · [Assembly, views 59–62](review/Roller-300-K34.limo) · [Three printed parts](review/cut.png) · [Receiving sheet](trial.csv)

Use this plate for the next fit trial. It assumes the existing Ø128 bare wheels and matching direct drives. It supersedes the K33 full-set print for this trial. No receiver mount, extra servo bracket, full circle, upper arches, duplicate drives, TPU or printed bearings. Tape the insulated CyberBrick unit to the side after the mechanical fit check. The tape, wiring and electronics are outside the CAD.

![Two matching lids above the trimmed lower with its circular sections](review/cut.png)

## One plate, three parts

| X2D with 0.4 mm nozzle | Selection |
| --- | --- |
| Material | PETG Basic on textured PEI |
| Print order | By layer. Lower seam down and both lids roof down |
| Process | One wall, 5% gyroid at 22.5°, five top and three bottom layers |
| Supports, brim and tower | Off |
| Slicer estimate | **175.11 g · 6 h 08 min · $2.45** at the saved rate |
| [Plate layout](plate/top.png) | Minimum margin 1.28 mm. Keep the diagonal orientation |

Open as a **project** to use Prepare. Confirm plate alignment and actual filament before slicing. Keep the saved four 0.10 mm layers from 20.40 to 20.80 mm to preserve the servo clamp height. Other layers are 0.20 mm. Recheck if the profile or placement changes. No print was started.

Reusing the wheel sets saves 101.69 g and about 4 h 13 min against the [K33 two-plate PETG set](../roller-k33/slicing.json) with its shelf. Retaining the curved sections adds 16.13 g and about 33 minutes over [K30 without the circular ribs](../roller-k30/slicing.json).

## How the chassis was cut

The [editable lower](parts/Coupon.limo) continues the [integrated K31 history](../roller-k31/integrated/Chassis.limo). One planar cut at the existing housing underside Z82 removes everything below the rails. Select view 05 in the part file to see the coupon alone. The original reference arch is kept in that history and excluded from the [STEP](parts/Coupon.step), [STL](parts/Coupon.stl) and print project. The two [lids](../roller-k30/lid/lid.step) are unchanged.

- The split stays at the axle, Z123. The lower is 41 mm deep and 255 mm long. Four exposed R94 arcs each retain about 26° of the original curve at the two 4 mm thick end plates. The full-width ends and existing arch attachment ears remain. Leave their four holes empty. No new fastening features were added.
- [End view](review/profile.png) shows the clearance to the trial wheels. An uncut R94 plate would extend 30 mm below them. The trimmed frame has **23 mm nominal clearance at level**. The lower outer corners are at X ±84.59 mm. On a level floor the nominal gap at pitch θ is 64 − 41 cos θ − 84.59 sin |θ| in mm. This is 8.93 mm at 10°. [Native floor checks](review/floor.json) clear at ±16.5° and hit at ±17.5°. The geometric limit of roughly 17° excludes flex, uneven floors, runout, taped gear and wiring. Treat any rocking toward the floor as a reason to stop.
- The ribs are 4 mm thick and unbraced at the free ends. Inspect the roots, thin walls, bridge closures and washer lands for splitting, sag and local crushing. Do not lift by the ribs. The coupon does not reproduce full chassis mass, stiffness, balance, tire grip or braking.

## Reuse and transfer

[Assembled](review/pair.png) · [Four open bearing grooves](review/open.png) · [K30 fit dimensions](../roller-k30/README.md#where-the-halves-meet)

1. Disconnect power. Confirm the existing parts match the [K26 bare wheel set](../roller-k26/README.md) with two INJS035-360 servos, factory screws, two adapters, two hubs, four 6907-2RS bearings, two 21 mm inner spacers, two cushions, two liners, two nuts and two engaged split pins. Keep both complete wheel stacks together if sound. Inspect journals, threads, pin catches, TPU folds and bearing drag. Replace any disturbed pin with a [fresh matching pin](../roller-k20/pin/K20-pin.3mf). Retain the installed TPU if it fits. [Relaxed inserts](../roller-k28/plates/K28-Inserts.3mf) remain available separately for tight joints.
2. Check the cooled lower and two empty lids by hand first. Inspect the four seats, locators, walls, cable exit and nut slots. Each lid should sit without being drawn down by its screws. Bare servo references have no spare vertical allowance in the 40.50 mm opening. The Ø5.90 smooth spline reference overlaps the Ø5.70 pilot by 0.10 mm radially on both sides. Confirm the real spline fit by hand if disturbed. Never pull a tight adapter onto the spline with the screw.
3. Support the old assembly. Remove one lid completely, catching the side nuts. Lift the drive straight up with both bearings and spacer supported. Keep the servo aligned and the lead free. Avoid bending the coupler. Check the wheel and bearings for free rotation with the servo decoupled. Do not force a gearbox. Lower the aligned drive vertically into the new lower with 31 mm bearing centers. Route the lead through the middle and seat the lid straight down. Repeat for the opposite side.
4. Reuse **12 M4 × 20 socket caps, 12 Ø9 × 0.8 flat washers and 12 plain M4 nuts, 7 mm across flats × 3.2 mm thick**. Start four bearing screws per lid evenly, then seat the servo pair. Check case security without crushing it. Check seal clearance, axial travel ≤0.30 mm, parking gap ≥0.15 mm and axis error ≤0.10 mm at each coupling end. Nominal outside width is 295.80 mm. Allowing 0.30 mm outward per side leaves 3.60 mm total for other variation, runout and measurement uncertainty. Check ≤300 mm through a turn. Repeat after 24 hours.
5. **Remove the lid before lifting either complete drive.** Both seated lids obstruct that motion. The [existing wheel and lid check](../roller-k30/order.json) shows actual contact at 14 mm lift on each side. Those two components and their installed positions are unchanged. For wheel-only service, support the wheel and use the fork to release the pin. Provide 52 mm for pin withdrawal. Slide the wheel straight out after removing the nut, preserving its liner. Replace the pin on reassembly.
6. Tape the insulated controller to a clean fixed side face near the middle, clear of the seam, nut slots, leads and wheel sweep. Secure wire slack independently. Check retention and pitch with the actual equipment and a slack tether. If gear shifts, the mechanism cannot settle or a wire could wind around a wheel, keep power off.

## Validation and limits

The [native assembly reopen](review/reopen.json) retained 54 features and 62 views with zero replay errors. The original 58 view definitions are preserved. View 59 shows the assembled pair, 60 the three print parts, 61 the open grooves and 62 the end profile. The lower is the only changed body in the K30 assembly. [Native scan](review/scan.json) screened 666 pairs and ran 102 nearby intersections with 37 self controls. Only the two known spline flags remain. A separate [stock check](review/floor.json) found no material added to K31, no material lost above the cut and nothing left below it.

[Access](review/access.json) checks all twelve side nut routes, straight driver paths and both lid sweeps. [Wheel service](review/service.json) retains both blocked lid-on lift paths as findings. The rotation, outward withdrawal, pin tool and installed-wheel driver checks clear. [Open lift](review/lift.json) checks the bearing, hub, rim and retention envelopes on both sides. [Servo drop](review/motor.json) covers the case and coupled input. These checks cover idealized straight approaches and nominal components. Fingers, actual wire bends, preload and fits must still be checked physically.

[Offline X2D slice](plate/slice.json) and [toolpath checks](plate/audit.json) matched all three native meshes within 0.0001 mm and found no slicer warnings or support paths. The first check expected a straight external wall through the new rib. The corrected inspection checks the wall beyond the joint and both exposed faces and curved edges of each rib at five heights. It also checks four bearing grooves, locators, the servo bed and both clamp steps. The largest interval between crossings or endpoints on the preceding layer was 27.47 mm. Check actual bridge sag, especially the 20.63 mm servo bed paths. Recheck retained evidence with `py -B design/roller-k34/check34.py` or repeat the temporary offline slice with `py -B design/roller-k34/audit34.py`.

**Print and unpowered fit only at this stage.** The one-wall coupon has no load rating. Use an independent rigid support and guarded wheels for any later powered evaluation. Before driving, verify actual servo output, power capacity for simultaneous starts, neutral, loss of signal and independent cutoff using the [CyberBrick bench checks](../roller-k23/BENCH.md#fixture-and-first-control-checks). Check both directions and stopping individually, then together with wheels raised. No floor trial, child use or rider load is cleared. No electronics changes or powered tests were made.
