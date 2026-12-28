# Roller-300 DS10 — unpowered drive-fit review

DS10 is the selected native prototype for the next unpowered, roof-open, one-drive receiving/fit trial. It retains the rigid belt drive and independently supported loads, PETG structure, replaceable thin TPU skin, approved purchased48 mm8REX input shaft and metal servo horn. **Native logical assembly/service review is complete within the declared open-fixture scope. Physical release remains HOLD.** No purchase, print, printer submission, powered test or child-use qualification occurred.

Open the [DS10 native model](native/Roller-300-DS10-unpowered-fit-prototype.limo). Its independent saved-file replay has **2,146 features,41 named views and zero errors**, with66 selected review bodies including all39 retained S31 reference bodies. The36 inherited DS9 views/history prefix are preserved and five DS10 views added. Canonical S31 remains unchanged at2,818 features/40 views; DS4 and failed proofs remain preserved. DS10 is a separate prototype, not a silent replacement of S31. Use named views43?47 for this revision; earlier inherited views retain historical candidate geometry. The default view46 shows the selected one-drive fixture.

![Native one-drive fit configuration](captures/DS10-one-drive-native.png)

![Native both-side configuration](captures/DS10-both-drives-native.png)

## Selected stack and changes

Two6906-2RS30×47×9 bearings sit in a stationary housing25 mm apart. A short printed rotating hub carries the keyed wheel and48T pulley; a calibrated16 mm spacer joins the two9 mm inner rings into a nominal34 mm clamp stack. OD33.5 lands contact the inner rings. One outer seat locates and the other provides nominal axial float. Actual race/seal shoulders, bearing clearance and printed fits remain receiving gates. The journal is **nominal D30.0**, not an assumed clearance fit.

The48 mm input shaft, two608 bearings, metal25T horn and original input carrier interfaces remain. The manufacturer's [shaft specification](https://www.gobilda.com/8 mm-rex-shaft-with-e-clip-stainless-steel-48 mm-length/) identifies the approved2106-4008-0480 shaft and included E-clip. The24T/48T,3M,9 mm,210 mm belt remains provisional; nominal centre distance is49.6723 mm. No evidence here demonstrates that belt length wrong.

DS10 removes real housing-leg penetration into the front cap and front bearing. Native new-minus-old checks prove pure material removal, with joint fins and nut interfaces retained. Handed front-cap corner reliefs clear the input-retainer neighborhood while retaining the bearing lip and screw seats. Use the separately exported caps: both require global+X relief and cannot be made by simply mirroring one cap. The low housing/rail joints use twoM4×18 screws, keyed nylocs and four standardM4 flat washers. [PGB's selected washer specification](https://www.pgb-europe.com/en-gb/9781) is ID4.3/OD9/t0.8 mm; the0.7–0.9 mm receiving window is our inspection requirement, not a supplier tolerance claim.

The tread ring and outer wheel annulus moved inward1.5 mm while retaining the full3 mm ring thickness. The conservative mirrored hardware envelope is **298.0 mm**, including0.1 mm locating allowance per side. The remaining2.0 mm must cover manufacturing variation, bearing play and axial runout. The register allocates1.0 mm per side among print/install datum0.4, internal axial play0.15, runout0.35 and reserve0.1 mm. These are acceptance allocations, not measurements. Measure both stacks at outward limits through full wheel rotations; desired maximum299.8 mm, absolute target300 mm.

## Verification and interpretation

The [acceptance certificate](native-DS10-acceptance.json) and `py -B tools/validate_drive_stack_ds10.py` reconcile the evidence. The installed runtime is SHA25695eed7b2…65f2, separately verified against its current manifest/API. Historical75204bb4… proofs were not relabeled as current results.

- The full matrix recorded **1,326 nominal relationships and756 input-travel relationships**. Its original terminal Python source-guard error is preserved as a failed report; an independent source/control closure checked all original bound inputs,66 positive/enclosure controls, exact history accounts and restored poses. No old process-local body IDs are imported into a new certificate.
- Baseline qualification covered1,314nominal rows. The12 flags are explicitly resolved/interpreted: two belt-band/tooth reference overlaps; two real housing collisions removed in DS10; two carrier/contact-stop interfaces qualified with a partition proof; one rejected right-end-screw distance replaced by a native filled sweep; and five fixed S31 attachment contacts with empty Common and valid zero distance. Those contacts are not positive clearance. Hood/interior modules are absent in the first article.
- The743 originally qualified travel rows plus13 independent supplements close all756: six nearby housing/cap/input relationships, four frame/input relationships, two carrier/stop contact paths and the end-screw sweep. Invalid distances do not contribute clearance or continuous-motion intervals. Unconditional Common and pose restoration remain required.
- Hardware review covers **82 witness groups /7,626 declared relationships**, including stage exclusions and both actual frame sides. The29 earlier qualified groups remain referenced in their original execution contexts with exact archived/source custody. The standard-washer correction adds372 relationships. All25 output screw approach shafts are covered:23 new approaches plus two joint drivers. Full handles, hands and actual socket engagement remain physical gates.
- Continuous frame corridors cover housing insertion/removal and the rail route on both sides. Separate staged proofs cover wheel withdrawal from its pilot/keys, pulley withdrawal, both handed cap/screw profiles and bare-cartridge passage past the actual input supports. Source preservation and actual native mask geometry are checked; clear waypoints alone are not accepted as intervening-motion proof.

The installation scout's original empty positive control remains failed. Fresh primitive controls passed; replayed source/copy behavior differed from fresh STEP imports. Current-runtime STEP roundtrip differences were empty and imported identity Commons positive. These are specific observations, not a declaration of a general kernel defect. The verifier uses fresh controlled import contexts and preserves failed attempts.

## Assembly and reverse service

The [parts/assembly register](DS10-parts-assembly-register.json) is authoritative for the trial:17 PETG parts including the frame, oneTPU skin, four metal bearings,48 screws including the supplied servo centre screw,42 nuts and17 separate washers. Unknown inventory and the actual servo centre-screw length are not invented. LegacyBOM.xlsx,150 mm output shafts and S31 print estimates remain fallback records.

Bolt rails into the upright open frame, then load keyed joint nuts/inner washers from above. Bench-load the cap nuts and engage their screws before handling the housing. Install the bare bearing cartridge from outboard and engage the low joint screws. Do not cut the frame for the rejected off-stage nut-loading route.

After freeing the belt/input-shaft retention, temporarily move the input carrier to its verified **globalX+1 adjustment stop** for48T pulley insertion/removal16 mm inboard. The nominal-carrier filled sweep was rejected at input retainer377; the service-position sweep is separately tested against both actual input stacks and frame. Return the carrier to0 before bare-cartridge withdrawal. Preplace the closed belt and pulleys before final axial retention; no belt-cord levering/stretching is credited.

Install hub/hex, calibrated spacer, M6 tie/washer/nyloc, then the keyed wheel and tread ring. Reverse these stages for service, hand-securing loose rotating parts. Remove the wheel for low-joint driver access; rear cap work occurs on the bench with hub/pulley removed. Keep cap screws engaged during cartridge handling. Rails remove with housing absent: lift3.5 mm, move outward60 mm, then lift160 mm; reverse to install. Electronics, hood and connected harnesses are outside this open-fixture service qualification.

## Delivery and physical gates

The [export register](DS10-export-register.json) identifies21 role/handed entries with exact STEP/STL files or archive members, including all six retained input print parts. Selected exports are single connected closed native meshes. Definition coordinates require slicer placement. No DS10 mass/time estimate or slicing qualification is claimed.

Follow the [receiving-fit plan](DS10-receiving-fit-plan.md): receive/measure hardware; assess four new source-derived coupons; run the input carrier roof/bearing trial; then assess larger fixture/wheel parts. The preserved coupon member `C30-journal-D29p8` is misnamed: its actual native/export diameter is30.0 mm, recorded in the [explicit correction](DS10-coupon-name-correction.json). Do not infer29.8 mm geometry from that filename.

Unmeasured gates include bearing/race/seal fits, calibrated spacer length, endplay, screw/nylon engagement, actual tools, flexible-belt handling and tension, full rotated width and runout. Structural risks remain PETG creep, narrow bearing span/overturning moments, journal/hex/key fatigue, fin/rail layer adhesion, captive-nut pull-through and repeated-service loosening. TPU retention/wear, sound, grip, pinch protection, servo thermal/stall behavior and child abuse require separate tests. Strength optimization follows successful fit.

The study remains under its64 MiB ceiling. Superseded native revisions, failed reports and redundant historical STEP exports were losslessly archived with exact restoration/hash indices. Closed native desktop response copies were gzip-preserved after SHA256 readback, releasing8,443,952,199bytes; published owner/model records and source evidence remain. Shared runtimes and foreign CAD processes were untouched. Local checks and the final resource receipt are recorded in [delivery verification](DS10-delivery-checks.json).

Final local validation: `py -B tools/check_ci.py` passed the320-test suite with one skip and retained-source integrity checks. The dedicated DS10 acceptance validator also passed. The earlier failed CI attempt remains preserved; its source-document hash failures were resolved by retaining exact S31 source records and using the separate [current DS10 trial entry](../../DS10-FIT-TRIAL.md).
