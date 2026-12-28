# Selected unpowered prototype: DS10

The [DS10 review report](DS10-review-report.md), [native model](native/Roller-300-DS10-unpowered-fit-prototype.limo), [parts/assembly register](DS10-parts-assembly-register.json), [export register](DS10-export-register.json) and [receiving-fit plan](DS10-receiving-fit-plan.md) supersede the candidate disposition below for the unpowered one-drive trial. Canonical S31 and historical failed proofs remain preserved. Physical release is HOLD.

The remainder is the retained October DS4 checkpoint and dated research; its prices, scope and unresolved findings describe that historical state.

# Wheel-to-servo redesign study — 2026-10-18

This study develops a separate native prototype with a short rotating printed hub supported by two stationary-housing 6906 bearings. It retains the approved finished REX input shafts, metal servo horns and provisional 24/48-tooth belt drive. The canonical S31 model and earlier print evidence remain the baseline.

**Status at the 2026-10-29 resume: DS4 authoring and closed exports complete; assembly findings and chassis verification remain open. Physical fit, strength, fatigue, noise and print release are HOLD.** No hardware was bought, no part was printed, and no powered test was performed for this study.

The saved [DS4 native candidate](native/Roller-300-DS4-6906-rotating-hub.limo) independently replays with 2,045 features, 27 preserved/new named views and zero feature errors. All twelve role bodies export as single connected closed meshes with no boundary or nonmanifold edges. The [frozen export handoff](native-DS4-export-handoff.json) binds the exact model and exports; these results establish model/export integrity, not assembly clearance or strength.

The completed [hardware screen](native-DS4-hardware.json) contains 728 relationships: 672 left-side checks and 56 explicit mirrored hardware/frame checks. Its only two findings are the front lower nut's tangential insertion path against the frame, one per side. Every seated hardware envelope cleared the declared targets. Installing those nuts before mounting the housing is a proposed assembly sequence, pending a demonstration that the populated housing can then enter the frame and be serviced.

The original [chassis screen](native-DS4-chassis.json) stopped after 909 of 1,095 nominal pairs and 643 of 644 input-travel checks. Six nominal rows remained flagged: two pulley/belt reference-envelope overlaps and four zero-distance housing/frame-to-input-carrier interfaces. Twelve travel rows remained unqualified. A rejected distance witness also prevented the next independent Common operation from executing; the failed report is retained and does not establish completed clearance. A separate recovery verifier is being developed to preserve that uncertainty while completing the matrix.

The [resumed local CI result](local-ci-2026-10-29.json) passes 282 tests with one skip and the retained S31 evidence checks. It predates the new recovery verifier and does not qualify native or physical fits.

## 2026-11-07 validation continuation

The [new validation report](validation-report-2026-11-07.md) records fresh installed-runtime replay, the replayed-versus-imported housing Common discrepancy, current STEP roundtrip equivalence, verifier guard fixes and the [candidate assembly register](assembly-candidate-2026-11-07.json). Assembly/width acceptance remains incomplete. Historical evidence below retains its original date and scope.

## Design decision

Move wheel support outboard, close to the wheel web. Both bearing outer rings stay in the housing; the inner rings rotate with a short printed axle. A positive hex coupling transmits pulley torque, broad wheel keys transmit torque into the wheel, and a central M6 tie retains the inner-ring stack. The housing attaches through the existing four-bolt mount pattern per side.

This removes the previous long stationary printed journal from the load path. It also changes the governing risks: the short axle now sees alternating bending, and the housing legs, frame aperture and mounting feet still carry the wheel's overturning moment. A larger bearing alone does not qualify those printed parts.

The two wheel bearings are 6906-2RS, nominal 30 × 47 × 9 mm, with centres 25 mm apart. Their outboard location clears the existing belt plane without forcing a larger driven pulley. The candidate housing is 64 mm OD with 66 mm frame apertures. The six wheel fasteners sit on a 37 mm radius and the new hub flange is 86 mm OD.

The belt remains 210-3M-09, with 24T/48T pulleys and approximately 49.6723 mm centre spacing. This preserves the current ratio and packaging while actual tooth profile, belt fit, tension, tracking and loaded duty remain receiving/bench gates. Its size has not been demonstrated wrong. A change to 36/72 would enlarge the pulleys and alter the packaging without resolving the printed support qualification.

The approved input pieces remain purchased finished parts: 48 mm long 8 mm REX shafts with E-clip and tapped ends, metal 25T servo horns, and 608 input bearings. The larger wheel bearings do not justify replacing these interfaces with printed shafts or a common bearing size.

## Bearing purchase comparison

The exact QJZ double-rubber-seal 6906 variant was listed at **US$1.99 each**, available when checked on 2026-10-18; its page still showed that price and in-stock status at the 2026-10-29 resume: [QJZ 6906](https://qjz-bearings.com/products/6906). Four bearings total **$7.96 before tax and shipping**. The original comparison is $32 less than four same-seller 6805 bearings at $9.99 each, and $23.12 below the earlier $31.08 VXB baseline. Competing prices were not rechecked at resume. No order was placed and a stock flag does not guarantee an order quantity of four.

Manufacturer reference masses suggest approximately 48 g for a 6906 versus 22 g for a 6805: about **104 g added to the vehicle** for four bearings. Those are reference-series masses, not measurements of the selected QJZ batch. A cheap 6007 alternative would add roughly 568 g versus the old bearings and consumes more room. The 6906 is the balanced prototype choice, subject to receiving checks.

Ratings from LFD/NSK/NTN reference catalogues are not transferred to the selected QJZ part. Exact variants, research sources, checked dimensions and price arithmetic are recorded in [bearing-research.json](bearing-research.json).

## Clamp, assembly and service

The pulley, two inner rings and a calibrated 16 mm spacer form a nominal 34 mm inner stack. Contact lands are 33.5 mm OD. A round relief at the pulley/journal transition and a 2 mm hex tip gap prevent premature shoulder or tip contact from bypassing the intended inner-ring clamp. These clearances do not compensate for an incorrectly sized spacer or qualify bearing preload.

One outer-race seat locates the assembly; the other provides nominal axial float. The actual races, seals, internal clearance and printed seat dimensions must be measured. The bearing references in CAD are simple annuli and cannot establish seal-face clearance or real bearing endplay.

The front lower housing nut needs a tangential insertion mouth because its outward radial route crosses a support leg. The native refinement and the independent hardware route checks must agree on that approach. Nuts that become inaccessible after assembly must be installed on the bench first.

Proposed output-side fasteners, per wheel:

- Six M4 × 16 ISO 7380 button screws and DIN 985 M4 nylocs for the keyed wheel flange.
- Six M3 × 18 ISO 7380 button screws and DIN 985 M3 nylocs for the two housing caps.
- One M6 × 80 ISO 7380 button screw, ISO 7089 M6 washer and DIN 985 M6 nyloc for the inner stack.
- Four M4 × 25 mount screws, four M4 nylocs and eight OD 12 mm washers for the housing feet/frame joint, inherited from the mount review.

Fastener witnesses use a conservative ±0.6 mm screw-length inspection allowance and the published M6 washer thickness range of 1.4–1.8 mm. This allowance is not a supplier guarantee for every length. Actual thread start, tip chamfer, full nylon engagement, washer thickness, tool access and usable tapped depth remain receiving checks. In particular, the nominal projecting tips of the M4 wheel screws and central M6 screw do not prove full nylon engagement beyond an actual chamfer.

Assembly order to demonstrate on an unpowered bench:

1. Receive and measure the bearings, belt, shafts, horns, fasteners and servo interfaces. Print only the small receiving-fit coupons first.
2. Bench-load the wheel flange nylocs before the axle blocks their approach. Check the wheel pilot and broad keys without using the screws to force a fit.
3. Fit the two bearings and measured inner spacer using tools that load the fitted ring. Fit cap nuts through their declared openings and verify free bearing rotation.
4. Place the closed belt around the pulleys while the output stack and input retention are accessible. Demonstrate belt removal without stretching cords or levering teeth.
5. Seat the pulley/hex, central nyloc and M6 tie; verify that clamp force follows the inner rings and spacer. Check free rotation and endplay after tightening and after a creep dwell.
6. Install the four housing mount bolts, then the wheel, thin replaceable TPU tread and retaining ring. Verify separate wheel, tread, bearing and belt service paths.
7. Assemble both sides, place them at their outward endplay limits, rotate fully and measure overall width, fastener protrusion and runout.

The maximum nominal tread-retaining envelope is 299.8 mm including the proposed ±0.1 mm locating allowance. This leaves only 0.2 mm to the 300 mm target before manufacturing variation, bearing internal play, washer/fastener variation and runout. Actual complete-vehicle width is a mandatory fit gate; nominal CAD width is not a release result.

## Mechanical limits

The provisional 3 kg vehicle mass is an estimate. The proposed rough-handling screens of 200 N repeated wheel load, 500 N brief wheel load, 150 N side load and 7 N·m drive torque are development cases, not demonstrated capacities or child-use ratings.

A gross D29.8/ID8 mm axle-section screen gives about 11.6 MPa nominal bending under the adverse 500 N wheel case with the stated side moment, and about 1.35 MPa nominal torsional shear at 7 N·m. It omits print anisotropy, stress concentrations, creep, damage and fatigue. The rotating axle experiences alternating bending under a steady floor load.

The corresponding two-bearing reactions can reach approximately +1701/−1201 N before belt pretension, belt force and direct axial load. At 7 N·m the 48T pulley requires about 305 N tension difference; the radial belt load depends on both tight and slack tensions. Do not treat tension difference as total bearing load.

The frame/mount overturning moment remains large. Two uncut 8 × 21 mm support-leg primitives alone screen at roughly 31 MPa nominal bending for one adverse combined case; final aperture cuts, remaining old webs and actual fillets can change the net section. Native sections and physical tests are required before a stronger assembly claim. Neither the axle screen nor a collision-free assembly is a strength qualification.

## Printing and quietness

Retain a thin, replaceable TPU traction skin, approximately 2 mm radial, around the PETG wheel. Silent rolling, seam quality and retention matter more than large tyre compression for this indoor version. Material hardness alone does not establish grip or noise.

PETG/TPU co-printing has not been released. A flat 246 mm wheel has little plate margin; it does not fit the X2D's 235.5 mm shared dual-nozzle width. A single-main AMS process needs a real slice with excluded regions, purge/tower placement, waste and interface retention checked. Earlier purge experiments cannot stand in for a slice of the new stack.

Choose structural orientation from the actual load path. Axle-along-Z printing creates attractive round sections but puts bending across the layer stack. An in-plane axle/housing orientation brings support-cleanup and bearing-seat issues. Use the receiving coupons, then the carrier roof/bearing trial, before the larger fixture and wheel. Do not replace the previously selected first-print wheel package without a new measured slice and fit decision.

Quietness remains untested: first roll unpowered for seam ticks, bearing rub, key clicks, fastener rattle and tread creep; then test the regulated servo/belt drive with floor, load, speed, ambient and instrument recorded. The previous 35 dBA normal/45 dBA crossing targets at 1 m remain unqualified.

## Evidence and preservation

The preserved research and adversarial reviews are [architecture-audit.json](architecture-audit.json), [requirements-and-stack.json](requirements-and-stack.json), [DS2-code-review.json](DS2-code-review.json) and [DS2-assembly-review.json](DS2-assembly-review.json). Early scouts remain explicitly incomplete and are not accepted designs.

The final native model, fresh replay/export handoff, whole-chassis matrix, hardware insertion matrix, view captures and local CI result will be bound in the verification summary after those checks finish. Reports must distinguish a passed check from a skipped, incomplete or failed one.

This study owns a 64 MiB output budget under this directory. Preserve the native source, failed scouts, exports and evidence while this prototype is referenced. Only owned helper processes may be closed; foreign CAD windows, shared runtimes, historical evidence and unrelated work remain under their existing ownership.
