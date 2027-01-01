# K32 · Move the battery 12 mm toward the axle

[Full assembly](review/Roller-300-K32.limo) · [Editable carrier](carrier/Carrier.limo) · [Carrier STEP](carrier/Carrier.step) · [STL](carrier/Carrier.stl) · [Editable fit project](carrier/K32-Carrier.3mf)

**Mechanical study, inert fit only.** Keep the [K31 drivetrain, lids and discs](../roller-k31/README.md) and the [S05 electronics mounting pattern](../../electronics/stack-05/README.md). Replace just the fixed battery carrier. Use the same four M4 × 20 post sets, four M4 × 16 arm sets and two webbing loops. No extra hardware on the vehicle. The wall parts reserve space for a stand, with fasteners, lead exit, adjustment mechanism and actual contact compliance still to design. No print, purchase, electronics edit, charging or powered test.

![Native side view with wheels hidden, tilted toward the left and wall at the right](review/station.png)

Start at [65 · wall section](review/station.png). Front is left. [66 · open assembly](review/clear.png) hides the lids and arches. [67 · underneath](review/underside.png) shows the pink cable path and straps. [68 · extraction](review/slide.png) shows the 170 mm slide. [69 · carrier](review/slot.png) isolates the new print. [70 · complete](review/installed.png) shows both full wheels and the dock. Views 1–64 retain the K31 definitions with the updated parts substituted. Controller and battery are envelopes. The wall is a small reference patch. In the inclined views the wall sets vertical. The Limo grid still follows the vehicle.

## What moved

All dimensions in mm, X forward, Y along the axle. Z123 at the axle. The 147 × 50 × 44 A110B gauge stays at Y ±25 and Z36–80. The new fixed carrier moves its lands, front lip, dock shoulders and strap recesses with the pack. The guides stop at the unchanged feet. The four hollow posts and both arms stay put. The vehicle width stays 296.60 nominal, leaving 2.80 combined for other variation after allowing 0.30 axial travel outward on each side. The earlier servo spline, board containment and physical service gates still apply.

| At level | K31 | K32 |
| --- | ---: | ---: |
| Pack center behind axle | 54.5 | 42.5 |
| Rear face and dock stops, X | −128 | −116 |
| Front face, X | +19 | +31 |
| Band centers, X | −91, −49 | −79, −37 |
| Position versus rear tire extreme | 5 beyond | 7 inside |
| Pad-to-floor gap at 15° rear-down | 0.04 | 3.15 |
| Rear pad contact angle from level | 15.02° | 17.10° |

The 12 mm step brings the pack center 22% closer to the axle. The back is still 22 mm beyond the Ø188 disc at level. **The tire does not protect the rear in every attitude.** At the 13° nose-down design case the rearmost lower pad projects about 10.95 mm behind the tire. Leave that area clear for docking and protect the pads in the body design.

A [24 mm move](reach.json) intersects the existing FC 4 cable envelope and puts the straight plug release volume into PWM1 3. The 12 mm move clears these two gauges. This is a checked choice, not a claimed maximum. Keep the electronics and connector locations fixed. The new PD cable representation starts at the shifted 30 mm boot, rejoins the old path at X79, Y−25, Z57 and terminates at J2. Its [straight segments](gauges/index.json) sum to 130.71 mm, previously 137.84. Segment lengths omit slack, strain relief and bend radii. Do not cut a lead to that length.

## Balance and wall geometry

The [static calculation](balance.json) uses the S05 510 g pack allowance, 270.3 g controller and 35 g board, with both K31 and K32 using the same K31 chassis. The pack alone adds 6,120 g·mm of forward moment. The model estimates 1.61° nose-down before and **13.06° nose-down after**. A 25–45 g board alone spans 11.91–14.17°. This is a sensitivity study. It uses solid mesh centroids, slicer masses including brim and a volume share for the lids. It omits drive and fastener moments, cable loads, tire compression and dynamics. Free hang and resting angle with the installed drives can differ. Measure before deciding the wall height. If it hangs too far forward, first reduce or relocate forward mass.

I used a **provisional** 13° matched tilt and 190 mm horizontal axle-to-wall distance. In this setup the pad face at the pack center projects 62.35 mm out from the wall at 85.76 mm above the floor. That point is the center of the case face, not a measured charging-contact datum. The two 12 mm wide stand profiles fill the gap behind the 6 mm backing at Y ±58. At the lower and upper ends they span about 24.2 and 44.9 mm horizontally. Pad, stops and backing tilt together. The wall stays vertical. The two 10 × 14 stop faces touch the carrier when the nominal pad face touches the case. This leaves no modeled contact compression. Establish the actual contact plane, stand angle, vertical adjustment and recession of the mechanical stops with the received pad.

### Approach and service

- For the straight, level-floor approach at matched tilt the station stays at X ≤ −116 in the vehicle coordinate system at contact. Every stationary vehicle part is at X ≥ −116. At any earlier horizontal separation s the gap along the vehicle X axis grows by s cos(13°). The rotating wheel bodies are outboard of |Y| 108.4. The backing ends at 76, leaving 32.4 lateral separation. The modeled wall patch ends at 90. The actual wall plane stays 67 behind the tire extreme. This proves separation along the ideal straight path only. Test pitch error, yaw, lateral offset, tire motion and both stops engaging together before building a mount.
- Fit the arms and four hollow post connections in the [K31 order](../roller-k31/README.md). Keep both webbing loops. Check that the front strap closure can be reached behind the servo rail. Its 20 mm grip gauge ends at X −27, just 1.5 from the nominal rail. The buckle and hands are absent from CAD.
- Clear the dock, disconnect and park the lead, then open and hold both bands away. Support the inert pack and slide 170 rearward. Reverse for insertion. The lead and boot also occupy the board's downward removal path. Clear them before board service. The USB release region remains tight beside RUN 2. A 0.6 mm lateral offset into that route fails. Inspect the real strain relief. Rearward pack retention still depends on strap friction. Reject migration, pinched wires, binding, post cracking or mismatched stop contact.

## Verification

- [Native carrier replay](carrier/build.json) preserved all five views and 147 features. Both exports are single solids with a closed connected mesh. [Assembly reopen](review/reopen.json) matched the saved document, all 89 features and 70 views with zero errors.
- [Changed pairs](review/scan.json) screened 1,239 relationships in the 70-body non-wheel subset, with 48 native intersections, 70 self-controls and source replay. All eight nonempty pair results join consecutive cylinders of the same cable at bends. No distinct-part penetration was found in this scan. The [K23 wheel envelope](../roller-k23/roll.json) is unchanged. The check also screens the additional unchanged S05 envelopes against the changed parts and service volumes.
- [Seats](seats.json), [service](service.json), [pitch](attitude.json) and [longer move](reach.json) contain 180 native operations including controls. Both guide shifts of 0.69 clear, 0.71 hits. Individual stops and the pack face reject 0.1 overtravel. The 317 × 50 × 44 filled withdrawal volume clears. The carrier clears the floor at 17° rear-down and intersects at 17.3°. These are rigid-body limits for the carrier only.
- [Offline X2D slice](carrier/slice.json) estimates **60.70 g of PETG and 2 h 05 min** for the carrier alone, down 0.87 g versus S05. The [project](carrier/K32-Carrier.3mf) uses the matched S05 profile, 0.4 mm nozzle, 0.20 mm layers, four walls, 15% gyroid, 3 mm outer brim, posts up, no support paths and no warnings. The four-wall profile is for comparison with the previous carrier. The one-wall K31 frame projects are unchanged. Check bridging at the washer seats, straightness and actual strength separately.

Run `py -B design/roller-k32/check32.py` for the read-only source, evidence, clearance, balance and slice checks. The K32 mechanical study has a 16 MiB retained budget. Keep until superseded and no longer referenced. Next step is a restrained, unpowered hang and docking trial with an inert surrogate and the actual component masses. Check angle and rear face height at rest and after rocking. Keep the bracket adjustable until these measurements agree. No operating, charging, strength or child-use release.
