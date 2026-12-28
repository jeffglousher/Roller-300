# P1 · Wheel-free powered fit trial plan

**Planning only · No power release · 28 December 2026.** One fully mounted M4 motor and one bearing cartridge, with the production wheel center in place of the wheel. First prove the mechanical fit without power. A later, separately authorized, guarded bench run can compare the servo alone with the coupled servo at the same command. No hardware was ordered, printed, wired or run.

[Native trial assembly](P1/Roller-300-P1.limo) · [Editable output stub](stub/stub.limo) · [Stub STEP](stub/stub.step) · [Stub STL](stub/stub.stl) · [Parts and hardware](register.json) · [Test sequence and data sheet](test-plan.md)

![Bench support with full one-drive module, protective enclosure omitted](P1/bench.png)

**Keep hands away from this configuration under power.** The views show mechanical fit with the enclosure removed. External bench anchorage, a secured protective enclosure, actual cable and servo center screw, bench instruments and power isolation must be supplied and checked separately. The parallel vehicle electronics and original M4 files are unchanged.

## What transfers to the vehicle

The existing [one-drive design](../modular-preload/README.md) is retained from the servo through the 18 mm wheel plug, full Ø35 × 35 journal, Ø41 shoulder and outboard M6 washer land. The **Ø41 × 65.7 mm PETG stub** is the center cut from the M4 wheel at radius 20.5. Limo-CAD found no leftover solid in either direction of the [comparison](fit.json). It keeps the real axial clamp length. The short [wheel-end gauge](../modular-preload/receiving/wheel-end.stl) cannot replace this part in a rotating assembly.

![Exploded servo adapter, sleeves, receiver and output](P1/coupler.png)

**Servo → orange PETG adapter → pink TPU sleeve → gold PETG receiver → violet TPU liner → teal PETG output.** This is a custom coaxial shaft coupling, direct 1:1. The rigid receiver and flexible inserts are separate pieces. No purchased shaft coupler, metal horn, belt, pulleys or extra input shaft. The M6 tie clamps the bearing stack. It does not secure the servo adapter. A separate matching center screw is required.

| Interface | Geometry | State |
|---|---|---|
| Servo output | [INJORA INJS035-360](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) lists Ø5.9 mm and 25 teeth. The [unchanged garden adapter](../../work/DS12-6007-inline-2026-12-05/REPORT.md) has a round Ø5.7 pocket. | Nominal 0.20 mm diametral interference against the cylindrical proxy. The printed bore has no modeled spline teeth. Actual fit, retention and torque transfer remain unverified. |
| Adapter to receiver | 14 mm rounded square, 13.8 / 19.1 free TPU sleeve, 19 mm seat | 0.15 mm nominal radial compression at the drive bands |
| Receiver to stub | 18 mm rounded square, 17.8 / 23.1 free TPU liner, 23 mm seat | Same squeeze. Trial the wheel-side liner first, as [M4](../modular-preload/README.md) leaves little room for bulging. |
| Independent support | Two 6007-2RS, 35 × 62 × 14, inner and outer spacers 7 mm | Same carrier, cap, guide stops, fasteners and nominal axis as M4 |

Both 7.6 mm sleeves are replaceable. Use the free STL shapes for the prints. The colored parts in the assembly are nominal seated envelopes. The designed preload removes open space at the engaged bands. It may add windup, friction, heat or side force. The clamped faces can also transmit torque by friction. A no-load run cannot establish how much torque each path carries or quantify shock isolation. A different servo requires verification of its output, center screw, ear mounting, axis and lead routing, even with the same tooth count.

### Servo and retention checks

The [native servo checks](servo-fit.json) cover the reference pose and a 0.10 mm inward seating shift. The Ø5.9 reference ends at Y47.80 and the adapter pocket ends at Y47.90. A center screw can take up that tenth. The ideal case-to-adapter gap goes from 0.40 to 0.30 mm. Both positions clear the case and rigid coupling in CAD, including a separate 0.45 mm outward receiver shift. The intentional overlap stays in the spline zone. Overtravel of 0.12 mm from the original pose reaches the central web, and 0.45 mm hits the case. Measure the actual clamped position, never force that travel.

The donor has a Ø3.4 shank passage and Ø6.4 access bore. A Ø3 shank, Ø6 head and Ø5 driver test cylinder clear the adapter. A Ø6.5 head is rejected. These are envelope probes only. The actual head, fillet, thread, engagement, drive bit, seating face and bottom clearance must be checked before use. Do not infer screw size or length from the winch accessory. Never use the center screw to draw on a binding adapter. Check for a split boss, case rub or rotation on the spline after removal and refit.

## One-drive build map

Use the [M4 bench gates](../modular-preload/bench.md) applicable to bearing, clamp, square and washer fits. Leave out tread samples and wheel-specific tests. Reuse passing production parts. One of each of these 11 pieces is installed. The indicated orientation refers to the individual STL coordinate frame. PETG HF unless labelled TPU for AMS.

| Print in stages | Bed face | g |
|---|---|---:|
| [Servo adapter](../../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.stl) | Round end Ymax | 9.25 |
| [Input cushion, TPU](../modular-preload/elastomer/cushion.stl) | Ymin | 1.43 |
| [Receiver](../modular-preload/socket-e/receiver.stl) | Motor mouth Ymin | 37.98 |
| [Output liner, TPU](../modular-preload/elastomer/liner.stl) | Ymin | 1.83 |
| [Inner spacer](../../work/mechanical-review-2026-12-27/cup/short-inner.stl) | Ymin | 2.94 |
| [Outer spacer](../../work/mechanical-review-2026-12-27/cup/short-outer.stl) | Ymin | 5.14 |
| [Cap](../../work/DS12-6007-inline-2026-12-05/bench-r4/inboard-bearing-cap.stl) | Ymin | 11.36 |
| [Reinforced carrier](../modular-fit/lip/carrier.stl) | Lip Ymax | 166.79 |
| [Full-length output stub](stub/stub.stl) | Washer opening Ymax, square up | 70.71 |
| [Motor bridge](../modular-drive/frame-b/bridge.stl) | Ymax | 25.26 |
| [Shared spine](../modular-fit/test-c/spine.stl) | Zmin | 168.18 |

The assembled print set estimates **500.87 g** including brims, 497.61 g PETG and 3.26 g TPU, about 12 h 44 min on separate plates. It saves **447.75 g (47.2%)** versus one M4 drive plus spine at 948.62 g. Only the 70.71 g stub is unique to this rig. Samples, stock, guards, hardware, scrap and instrumentation are additional. If starting from scratch, the four coupling parts plus the [wheel-end](../modular-preload/receiving/wheel-end.stl) and [washer](../modular-preload/land/washer-land.stl) gauges total 71.03 g, excluding the separate [bearing and hardware gauges](../modular-drive/coupons/coupons.limo). Reuse the four coupling pieces if they pass.

X2D 0.4 mm, 0.20 mm layers, 90 perimeter cap and 3 mm outer brim as in M4. All selected slices have zero support movements, bridge or floating-shell flags. Inspect local overhangs at adapter layer 19, receiver 82 and [stub 29](stub/plate.json) under the washer at R4.21–6.24. Check the socket bears flat with no sag and the Ø18 tool envelope clears. No supports approved. Re-slice after any profile or material change.

**Hardware per trial.** One INJS035-360 with matching center screw, two 6007-2RS, one fully threaded M6×75 hex-head retaining set, three M3×50 countersunk cap sets, four M3×16 servo ear sets and four M4×30 foot sets. [Register](register.json) specifies nuts and washers. Omit all trim screws, ring, skin and the full wheel.

## Mechanical setup

1. Start with the [M4 receiving sequence](../modular-preload/bench.md). Trial the adapter on the actual unpowered servo. Check ear fit, shaft height, cable exit, screw engagement and unforced seating. Verify the relaxed and seated sleeve dimensions and check for manual removal, extrusion, rolling or splitting. Confirm the bearing gauges and fit the pair in the reinforced cup before committing to the stub and spine.
2. Place the deep bearing first, then guide both spacers and the second bearing on a mandrel. Close the cap, countersunk heads outboard. Check free rotation and seals. Load the stub from outside. Seat the M6 head through the empty receiver mouth, add the violet liner from the output side and present the receiver with the bolt pointing outboard. Clock it to the stub. Fit the washer and locknut externally. Confirm full lock engagement, no head spin and no bearing preload. Nominal outer stack travel is 0.30 mm and a separate 0.15 mm is allocated for bearing play. Check by hand with the servo detached. Add the pink cushion last.
3. Install the servo in its own bridge, ears first, then the secured adapter. Use the motor-only stage in the [test plan](test-plan.md) before docking. The cartridge and both sleeves stay off the motor for that baseline. After isolation, dock the complete cartridge by hand, starting the square squarely. Set both foot positions with measured temporary strips, nominal 0.15 mm each side. Tighten independently, remove gauges, recheck ≤0.10 mm proposed resultant offset at both ends. Never force the coupling home with the clamps or back-drive the servo.
4. Recheck alignment after securing the bench straps. Use thin paint witness lines only. Keep wires clear and strain relieved. Fit a separate secured enclosure before **each** energized stage. Follow the stop and isolation sequence before any access. Remove bench straps before servicing. Support the cartridge, release the two outer foot clamps and pull 64 mm outwards. Recover both sleeves, including any stuck to the peg. With the cable disconnected and clear the motor can withdraw 110 mm. Catch the M6 head when the external nut comes off. Check for wear and permanent set after disassembly.

### External bench fixture

The production foot buttons project 3 mm underneath the spine. A flat surface clashes. The [stock plate](stock/plate.step) is 150 × 287 × 12 mm with four Ø14 through clearances at X±14, Y17 and 78. The [two identical straps](stock/strap.step) are 132 × 16 × 8 at Y±50 with Ø7 holes at X±54 matching the plate. The plate spans X±75, Y−122 to +165. Y0 is the production spine midpoint. The [native reference](stock/stock.limo) contains one of each stock definition. Use flat, rigid stock, not a printed clamp. Four through-fastener envelopes show Ø6 shanks and Ø14 × 8 end spaces only. Select actual stock, hardware, locking and clamping force for the bench, including adequate thread engagement. Confirm no slip or rail distortion.

The plate assembly **also needs anchorage to a rigid bench**. Keep the four under-plate fastener ends clear. The lowest modeled projection is 9 mm below the plate. Use suitable measured supports, fastener access and independent bench restraints. Do not simply place this plate on a table or rely on its mass. Fit and verify the external guard around the complete secured setup. The CAD does not specify a guard rating or qualify the fixture for loading.

## Recorded evidence

[Assembly reopen](P1/reopen.json) verified 33 bodies, 33 features, seven views and zero errors with installed Limo-CAD build 4e5a3dfd. Views 01–02 cover the bench and drive. Views 03–05 show coupling order, clamped stack and outboard access. View 06 shows underside clearances. View 07 illustrates cartridge removal after unclamping. M4's 38 views remain in the [original document](../modular-preload/M4/Roller-300-M4.limo).

[Stub checks](fit.json) cover 50 native operations, [bench restraint](fixture-fit.json) 78 and [servo seating](servo-fit.json) 42. The 170 operations include 69 controls. Every import has a positive self-intersection. Empty Common allows touching. The continuous two-cylinder sweep covers stub rotation and axial removal with the receiver and tie removed. The fixture checks include the four Ø10 driver corridors, strap bearing bands and a Ø42 rotation envelope. These are geometry screens. Actual retention, the protective enclosure, the bench attachments and electrical limits remain unqualified. Existing [M4 service checks](../modular-preload/service.json) apply to the unclamped production geometry only.

Recheck from the checkout with `py -B design/modular-preload/verify.py`, `py -B design/modular-bench/check_p1.py` and `py -B design/modular-bench/test_p1.py`. [Bindings](bindings.json) pin source and evidence. Roller-300 retains this mechanical study within 8 MiB until superseded and unreferenced. Future work begins with physical receiving and the pending gates in the test sheet. No change to canonical S31 or vehicle electronics.
