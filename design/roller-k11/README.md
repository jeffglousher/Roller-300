# Roller K11 · Installed servo trial

> Historical one-drive study. For the current two-drive fit, use [K26](../roller-k26/README.md).

[Native Roller](release/review/Roller-300-K11.limo) · [Six views](review.html) · [Service detail](release/detail/K11-service.limo) · [Assembly card](PRINT.md) · [Record a trial](measurements.csv) · [Parts register](register.json)

**29 December 2026. Prepared for staged, unpowered fit checks. Physical integration is open.** Start with the adapter and M4 coupons in [01](plates/01-Servo-and-fit.3mf). Check them on the real hardware before progressing through [02](plates/02-Input-TPU.3mf), [03](plates/03-Hub-and-caps.3mf) and [04](plates/04-Integrated-frame.3mf). No print submission or powered test. Keep electronics separate.

## What prevents the hub sliding into the servo?

The installed wheel center bears on the outboard inner race. With the center removed, that restraint disappears. The bearing bores still guide the shaft, but they allow it to slide inward. The [K10 review](../roller-k10-review/README.md) found contact with the seated input cushion between 0.34 and 0.36 mm inward. A keeper was a suggested way of holding the hub during this operation.

K11 gives the rotating hub a flat annular end and the fixed frame two broad pads on the existing rails. This pair stops inward travel even with the center, pin and nut removed. There is no extra service part to fit or lose. A flange on the far end of the shaft big enough to catch the bearing would obstruct installation through its 35 mm bore. This arrangement keeps that end open. The separate top strap and bearing caps still come off so the aligned module can lift out.

![Installed half-frame](release/review/drive.png)

The model opens in **03 Center plane cut**. Choose **01 Integrated Roller** for the vehicle, **05 Keepers lifted** for access and **10 Actual crop** for the half-frame. The [detail file](release/detail/K11-service.limo) shows the gap and stop in views 05–08. View 09 pulls the hub away to expose the pads. The detail is a staggered section with the frame cut at X+10 and rotating parts at X0. The hub alone moves in the contact view. These colors identify parts and differ from print colors.

## Functional dimensions

Millimeters from the vehicle center along the shaft, positive outward on either hand. The axis is at X0, Z123. The shoulder at 89 is the reference with bearing A at the inboard end of its pocket.

| Feature | Nominal position or size | Purpose |
|---|---|---|
| Two fixed PETG pads per side | Absolute X 8.7–19.7, Y48.5–56.9, Z67–123, open Ø32.4 relief | Leave room for the Ø28 adapter, top entry and rotation. Each rail starts with an 11 × 8.4 section. |
| Hub mouth and stop | Ø41 face at Y57.50 opposite pads at 56.90 | 0.60 axial service travel. Contact only when parked for service. |
| Garden-style adapter | Shoulder at 55.50, 14 square to 67.10 | 1.40 shoulder gap at the stop. Bench fit the factory screw before docking. |
| Input TPU for AMS | Free flats 13.8 / 19.1, installed 14 / 19, length 7.60 | Recess 0.60 from the mouth, Y58.10–65.70. Insert by depth. The peg passes the far edge by 1.40 nominal, 0.95 at 0.45 outward if carried by the hub. |
| Socket | Mouth moves 1.20 outboard and tapered roof 2.60 outboard from K10 | Room for inward motion with the original TPU part. Retain the full square contact band. |
| Hub beyond Y78 | Unchanged K10 geometry | Ø34.90 journal through two 6007-2RS bearings, single 7 mm inner spacer, lined square, Ø24 × 3.2 printed nut and split pin. |
| Bearing seats | A at 89–103, spacer at 103–110, B at 110–124 | Ø62.20 seat, 35.30 axial pocket. Cap lips overlap the OD by 3.25 at both ends. Test for inner ring contact and free seals. |

The nominal 0.60 gap is a datum calculation. A rigid fixed cushion first intersects between 1.74 and 1.76 inward with the stop omitted. That leaves **about 1.15 mm nominal** at pad contact. The released position is important. A sleeve pushed to the socket roof consumes the intended margin. The fit card proposes a 0.30–0.90 reference gap and at least 0.15 remaining running clearance. These are trial screens. Check each pad against actual flatness, bearing play, tilt and runout. Record service travel from the same inboard datum, separate from pocket travel. If one pad marks heavily, the insert walks, the hub rubs or the servo reacts before contact, stop and revise. No force rating follows.

## What was checked

* [Construction](final/build.json) includes 43 native features. The [frame](final/frame.step), [half-frame](final/frame-coupon.step) and [hub](final/receiver.step) have single-component closed STL exports with zero boundary or nonmanifold edges. The [cushion contact solid](final/cushion_contact.step) is for installation checks only. The build document contains overlapping construction bodies. Use the assembled model for review and the 3MF projects for printing.
* [Assembly](release/review/views.json) replaces four K10 source solids. The mirrored features follow them. The rest of the 55 features and all 29 named views are preserved. [Independent desktop reopen](release/review/reopen.json) returned zero errors and left the model byte-identical. Installed Limo-CAD build 4e5a3dfd73b0be2e1f7d81644f82136907d8363a, 64 manifest payloads checked. The direct-drive model is a separate branch study. S31 and the disconnected K10 set remain intact.
* [Installed screen](installed.json) covers the two-handed assembly and the 21-body trial. Sampled native bounds with 0.501 padding selected 162 of 1,378 full pairs and 51 of 210 trial pairs, 185 distinct. Fresh native scratch intersections included 55 positive self checks and source metrics verified on reload. Both servo/adapter pairs flag. One is also in the trial. No other selected pair has common volume. This does not certify distance or resolve the 30 unconfirmed projected-hole warnings on counterbores, rims and nut slots.
* [68 operations](paths.json) include enclosing vertical drop and rotation volumes, the two halves rejoining the production frame, the frame additions confined to the pad zones, clearance to four retained S31 reference shapes, and the hub change confined inboard of Y78. Existing source-matched [K10 checks](../roller-k10/drive-proof.json) cover the output center, aligned extraction and bearing pocket. The corresponding drop and pull envelopes start at Y78. The added rails end before Y57. Unchanged [lock access](../roller-k10/lock-proof.json) is outboard. [114 retained slot checks](../roller-kit/mounting.json) cover lateral nut entry, shank and Ø9 upper tool paths at Y19, 95 and 117. No earlier through-bolt procedure applies.
* [82 operations](stops.json) include both hands clear at 0, 0.36 and 0.59 travel, overlap with **each** pad at 0.61 and isolated insert bracketing on the left. Aligned axial envelopes include the drive and installed sleeve through 0.90 inward. The 0.25° interference controls show ideal contact only. [34 more](travel.json) check the continuous stepped hub envelope with caps, fasteners, bearings and spacer retained up to the 0.60 limit. The extra 0.01 overrun intersects both handed frames and the crop. The endpoint tangent is defined by the datums. Empty volume does not measure a gap.
* [32 operations](mating.json) register the printed adapter and spacer to their installed solids, check screw access before docking and check the entire bearing loading path. Ø3 shank, Ø6 head and Ø5 tool gauges pass, Ø6.5 head obstructs. The round Ø5.70 adapter overlaps the smooth Ø5.90 servo proxy by 0.10 radially. The intersection is confined to the spline zone. **Actual teeth, grip and screw depth remain unresolved.** Stop at plate 01 if it will not seat freely. Revise the small adapter on measured data.
* [Bambu evidence](plates/verified.json) verifies the ten print meshes against the selected source STLs, saved positions, material order, toolpaths, no support moves or slicer warnings, and split-pin separation on all 16 layers. A clean slice cannot establish successful PETG bridges. See [fit sequence and layer checks](PRINT.md). The four projects and slices are in the plates folder.

## What still needs evidence

1. Use the [K10 AMS parts](../roller-k10-ams/README.md) only after checking the cooled lock, journal and real bearings. The 0.10 diametral clearance is small. Pin overlap can fall to 0.18 on one side. A 0.10 axial error changes port alignment by 11.25°. The projecting snap nose can snag. Preserve the natural nut seating angle. A forced or loosened lock fails.
2. Trial the six mount fasteners and actual case, lower ear, cable, packing, strap stops, axis alignment, independent rotation and reverse removal. The foreseen mount gaps are not shim measurements. Check the service pads and TPU mark on each cycle. The stop does not support a hanging wheel. Physical hand and lead access, warm PETG creep, axial support, pin fatigue, printed threads, pad bending and the upright journal layer direction remain risks.
3. Repeat on the other hand and later with complete wheels. Nominal width is 296.60. Per hand allocate 0.30 pocket travel, 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 combined joint, clamp and print error. Budgeted width is 299.40 against 300. Measure each contribution separately and check through rotation and reversal. Reject any over-allocation, over 149.90 per side or over 299.80 overall. The internal service gap is not extra vehicle width. A half-frame cannot verify either extreme.
4. No power, backlash, retention force, fatigue, noise, guarding or child-use acceptance. A stationary, externally supported fit is the scope. The next input is the cooled measurements. Record deviations before editing any parts.

## Recheck

Run `py -B design/roller-k11/check11.py` for retained evidence and rejection tests, `py -B design/roller-k11/audit11.py` for complete saved slicing checks and `py -B design/roller-k10/verify10.py` for the unchanged output geometry. The checker also verifies the mount groups, individual projects and slices. The assembly and fit scripts use the installed native runtime. Write new revisions separately.

Earlier drafts in rejected-do-not-print.zip preserve the incomplete receiver difference test and a real adapter/frame collision on both hands. The relief originally ended at Y56, leaving material at the end of the pad. The final cut reaches Y58 and clears the adapter. The final difference checks explicitly test removal only. The rejected archive has no role in printing or passing the trial. Roller mechanical owns this folder under 64 MiB until superseded and no longer referenced.
