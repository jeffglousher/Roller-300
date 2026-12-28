# Roller-300 M4 · direct drive with replaceable TPU sleeves

**28 December 2026 · Unpowered mechanical fit study · Full print on hold.** The coupling now takes up the designed clearance on both squares. The wheel and journal are one part. All thirteen selected print types slice with supports disabled. Actual reversal play, insertion force, preload life and PETG quality await measurement. No changes to electronics, the garden servo adapter or the canonical S31 file.

[Open the assembly](M4/Roller-300-M4.limo) · [Coupling sections](joint-detail/M4-joint.limo) · [Print and hardware register](register.json) · [Bench record](bench.md) · [M3 comparison](../modular-fit/README.md)

![M4 installed assembly](M4/assembly.png)

**Start at view 29.** View 30 separates the drive regions. Views 31–33 show sleeves, bearings and wheel. Views 34–35 illustrate removal. View 36 exposes the clamps. Views 37–38 show the wheel plug and motor coupling. The previous 28 views remain available for comparison. Only view 29 defines the installed M4 bill of materials. Hidden comparison bodies and the simplified hardware witnesses are excluded from printing.

## Where the play went

| Servo end at Y61 | Along the axis | Wheel end at Y82 |
|---|---|---|
| ![Input](joint-detail/input.png) | ![Across the M6](joint-detail/center.png) | ![Output](joint-detail/output.png) |

The **orange** 14 mm garden adapter drives the **pink** sleeve. The gold receiver carries torque through the **violet** sleeve to the **teal** 18 mm wheel plug. The grey M6 clamps the rotating stack. The cutaway uses a full-size wheel-end sample checked against the actual wheel. The two 6007 bearings carry the wheel independently of the servo. Direct drive remains 1:1 without a metal horn, belt or separate input shaft.

M3 left [7.92° or 17.00 mm at the tread](../modular-fit/twist.json) of ideal free reversal at the servo square alone. M4 has **zero nominal gap at the engaged bands**. The two seated squares and the six tread keys each show native solid overlap when turned by 0.1° either way relative to the mating part. That is a contact check. It cannot determine real lost motion under load. Even a small torque can produce elastic windup. Servo gearbox play, spline fit, clamp friction, tread shear and long-term set remain independent.

| Across flats, mm | Plug | Free sleeve ID / OD | Seat | Y span of sleeve |
|---|---:|---:|---:|---:|
| Servo | 14 | 13.8 / 19.1 | 19 | 56.9–64.5 |
| Wheel | 18 | 17.8 / 23.1 | 23 | 78.5–86.1 |

Both 7.6 mm long sleeves use matched rounded corners. Each drive band starts 2.65 mm thick in a 2.50 mm space, with 0.10 inner and 0.05 outer radial interference. The resulting 5.66% nominal squeeze is a trial value. A 5 mm central recess on each flat permits local material movement, leaving 2.05 mm minimum free wall. The rounded square area for corner centers at ±c and radius r is 4c² + 8cr + πr². With c of 6 and 8, free radii 0.90 and 3.55 and four 5 × 0.60 reliefs, the unstrained material occupies 1,157.08 and 1,479.32 mm³. The available annuli between radii 1 and 3.50 at the same centers hold 1,180.61 and 1,484.61 mm³. **The wheel sleeve has only 5.29 mm³ spare before axial bulging**, so try this one first. A small print error can consume it.

The nominal installed shapes omit material redistribution. Never print a STEP ending in `_contact`. Use the free STLs below. The keys on the 2 mm replaceable skin are now 6.6 mm across in 6.4 mm channels. The nominal diametral gap on the cylindrical seat is 0.4 mm. Check full-length sliding and key roll. Positive rigid collisions with the sleeves omitted at +8° input and +43° output are controls only. **Never run sleeve-free.** No torque limiting or shock protection is established.

## Changes to thin PETG sections

| Location | M3 | M4 |
|---|---|---|
| Hub pockets | 1.8 mm roof, about 1.76 mm to edge | Deleted with the separate hub, six dogs and six M4 screw sets per wheel. Integral Ø35 journal, Ø41 shoulder and 8.7 mm center web. A bad journal now costs a wheel. |
| Bearing lip | 0.20 mm beside drift port, 0.85 at countersink edge | Open drift slots, Ø83 over last 5 mm, 2.35 mm edge. Check the reduced arc of outer-race support at slots. |
| Retaining ring | 3 mm, 1.2 below button | 4.6 mm, 2.8 below button. The rim moves inboard 1.6 to keep width. |
| Trim bosses | Ø12, 1.8 mm backing | Ø13, 3.2 mm backing, M3×10. |
| Receiver hex | 1.4 mm full-depth capture | 2.4 mm on all six flats, 4.35 web behind the head seat. |
| Chassis | Independent feet and narrow guides | Retained 8 mm spine, 10 mm feet, 6.5 mm motor plate and 8.9 mm nominal cup wall. |

![Integral wheel and replaceable tread](M4/wheel.png)

## Print map and plastic budget

One of each row for the one-drive fixture. Double everything except the spine for two drives. Use the named bed face in each individual export's coordinates. The [register](register.json) binds the STL, STEP, installed role, orientation, quantities, time, profiles and evidence. The servo adapter's local round face points down. Right-side replication takes place in assembly.

| Part and STL | Bed face | Dense g | Editable model or source |
|---|---|---:|---|
| [Wheel including journal](wheel-d/wheel.stl) | Ymax, broad outside | 391.41 | [Wheel](wheel-d/wheel-d.limo) |
| [TPU tread](elastomer/tread.stl) | Ymin | 63.33 | [Elastomers](elastomer/elastomer.limo) |
| [Trim ring](trim-a/rim-ring.stl) | Ymin | 63.72 | [Trim](trim-a/trim-a.limo) |
| [TPU wheel liner](elastomer/liner.stl) | Ymin | 1.83 | [Free STEP](elastomer/liner.step) |
| [Receiver](socket-e/receiver.stl) | Ymin, motor mouth | 37.98 | [Receiver](socket-e/socket-e.limo) |
| [TPU input cushion](elastomer/cushion.stl) | Ymin | 1.43 | [Free STEP](elastomer/cushion.step) |
| [Garden adapter](../../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.stl) | Ymax, round end | 9.25 | [Original STEP](../../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.step) |
| [Bearing carrier](../modular-fit/lip/carrier.stl) | Ymax, lip | 166.79 | [Reinforced cup](../modular-fit/lip/lip.limo) |
| [Cap](../../work/DS12-6007-inline-2026-12-05/bench-r4/inboard-bearing-cap.stl) | Ymin | 11.36 | [Original STEP](../../work/DS12-6007-inline-2026-12-05/bench-r4/inboard-bearing-cap.step) |
| [Inner spacer](../../work/mechanical-review-2026-12-27/cup/short-inner.stl) | Ymin | 2.94 | [Inner STEP](../../work/mechanical-review-2026-12-27/cup/short-inner.step) |
| [Outer spacer](../../work/mechanical-review-2026-12-27/cup/short-outer.stl) | Ymin | 5.14 | [Outer STEP](../../work/mechanical-review-2026-12-27/cup/short-outer.step) |
| [Motor bridge](../modular-drive/frame-b/bridge.stl) | Ymax | 25.26 | [M2 bridge only](../modular-drive/frame-b/frame-b.limo) |
| [Shared spine](../modular-fit/test-c/spine.stl) | Zmin | 168.18 | [M3 spine only](../modular-fit/test-c/test-c.limo) |

Bambu X2D, 0.4 mm nozzle, 0.20 mm layers, PETG HF except TPU for AMS where labelled, 3 mm outer brim, 90-wall diagnostic limit. Dense settings fill most sections. Re-slice after any profile change. No supports approved or generated. All 13 installed STL types and four additional coupons are single closed meshes with no slicer warnings, support moves, bridge or floating-shell flags.

[Local extrusion endpoints](layers.json) identify the remaining overhang walls. Wheel layer 29 is at R4.20–6.24 below the washer, layer 172 at R120.18–121.00 on the tread stop. Receiver layer 82 at R3.56–5.58 backs the M6 head. Adapter layer 19 at R1.91–2.31 is near the spline. Inspect each for sag, strings, seat flatness and hole loss. The cropped land gauge flags layer 30. These are slicer layer numbers. No PETG reliability claim follows from a clean slice.

| Compared at equal dense settings | One drive with base | Two drives with base |
|---|---:|---:|
| [DS10 belt](../modular-fit/dense.json) | 1,210.21 g | 1,901.11 g |
| M3 direct | 941.57 g | 1,714.96 g |
| M4 reinforced | **948.62 g** | **1,729.06 g** |

The 25 installed printed pieces total 1,595.88 g PETG and 133.18 g TPU including individual plate brims. M4 adds 14.10 g to M3, or 10.32 g relative to M3 with the lip upgrades. The one-piece wheel saves 20.00 g per side against the old wheel plus hub. The thicker trim ring adds 22.10 g. The two-drive fixture saves 172.05 g (9.05%) versus DS10. The open spine accounts for the net saving. No guards, electronics, metal, motors, samples, failed prints or reprints are included.

## Hardware and service order

Each drive uses one INJS035-360 with its matching center screw, two 6007-2RS (35 × 62 × 14), one fully threaded M6×75 AF10 hex bolt with Ø12 × 1.6 washer and AF10 locknut, six M3×10 buttons and AF5.5 plain trim nuts. Also keep four M3×16 ear sets, four M4×30 foot sets and three M3×50 countersunk cap sets per side. Washer and locknut counts are in the [register](register.json). Verify real head profiles and thread engagement. The center screw and actual cable are missing from the geometric witness.

1. Follow the [small-fit sequence](bench.md) first. With the reinforced bearing carrier open at Y89, insert the outer bearing Y110–124 first. Guide both 7 mm spacers on a removable mandrel, then the inner bearing Y89–103. Close the cap from inboard with countersunk heads outboard and washers and nuts inboard. Use the Ø9 driver envelope before adding the wheel. Confirm outer-race contact at both drift slots and keep all clamp faces clear of seals.
2. The cap locates the outer stack. The lip leaves 35.3 − 14 − 7 − 14 = 0.30 mm nominal outward float. Match measured inner and outer spans. Only fit a measured outer-race shim if required. Reject preload, binding or more than 0.30 mm outer travel. The M6 clamp path is receiver, inner races and inner spacer, wheel shoulder, washer and nut.
3. After the gates pass, bench-load the six trim nuts from behind. Slide the skin from outside and start all six buttons through the ring before lifting. The plain nuts can fall out. Confirm the Ø5.8 driver fits. The head is 0.15 below the outer face and nominal thread projection is 1.6. Use a catch tray. Retention under vibration is unresolved.
4. Slide the integral wheel journal inward through the assembled bearings. Place the M6 head through the empty servo mouth of the receiver. Fit the violet liner from the wheel side, clock the plug, then slide the receiver and bolt through the center from inboard. Hold the head seated. Fit the washer and locknut externally via the Ø21.6 wheel mouth using a thin socket within Ø18 at Y139.6. Check the actual washer enters the Ø12.6 recess, the locknut fully engages and the tool disengages. Nominal head seat Y72.6, washer seat Y138, nut end Y145.6, bolt end Y147.6. Inspect the under-head fillet and verify the PETG hex holds during tightening and release. Install the pink sleeve last through the motor mouth.
5. On the independent motor plate, secure the case ears with the rear nuts before fitting the garden adapter and center screw. Check Ø7.5 ear socket and Ø5 center driver. With leads clear and disconnected, slide the motor shoe to its spine stop first. Align the cartridge and square by hand. Never pull a binding assembly home with the clamps. Center the shoes independently with matched removable strips, nominally 0.15 mm per side. Use the straight guide areas at absolute Y10.5–34 and 70.5–83. Fit the underside clamps with a Ø10 driver and a 7 mm wrench within 12.5 × 5.3. Lift strips out vertically. Target ≤0.10 mm resultant offset at both engagement ends through rotation, including tilt. Recheck after refitting.
6. For service, leave the opposite side installed. Support the wheel and catch the outer foot hardware. Slide the cartridge outward 64 mm. A sleeve may follow the peg. Recover it before opening the receiver. Remove the disconnected motor module outward 110 mm after releasing its foot. On the bench catch the hex head while removing the external nut and washer. Remove the receiver and liner, then withdraw the wheel before opening the carrier. For tread only, catch loose nuts and slide the skin outward 40 mm after removing the ring. Check side access before relying on in-place trim service.

**Width** is 296.6 mm nominal. Allow per side 0.30 outer travel, 0.15 bearing play, 0.40 installed position, 0.35 lateral runout and 0.20 skin or hardware variation. This gives 299.40 mm. Keep each side within 149.90 and the overall through both endplay extremes within 299.80 mm over a full hand revolution. All allowances await measurement. Reject contact even if width passes.

## Verification scope

[Desktop reopen](M4/desktop.json) verified the saved M4, 437 features, 38 views, 67 installed bodies, zero errors. The first [headless reload](M4/views.json) closed its pipe after saving. The independent desktop opened the file by name, checked the preserved views, visibility, geometry counts and unchanged hash. [Section reopen](joint-detail/reopen.json) verified 60 features and three views. The installed build was 4e5a3dfd, executable SHA-256 starting 17136cf2, 64 verified payloads.

| Selected native evidence | Operations including controls | Scope |
|---|---:|---|
| [Coupling](coupling.json) | 98 | Neutral contacts, deliberate free-state interference, reversals, insertion, head flats, rigid sweeps |
| [Wheel path](wheelpath.json) | 63 | Complete wheel contained in five coaxial volumes and their axial extension against fixed bearing and carrier parts |
| [Wheel, tire and access](axial.json) | 80 | Actual wheel and coupon equivalence at the tip, M6 land and tool, both reversals, all six trim locations and 40 mm tread travel |
| [Endplay](float.json) | 34 | ± handed configurations, 0.45 mm outward shift and aligned contact, Ø41 rotating envelope |
| [Service](service.json) | 81 | Both directions of outward withdrawal, actual two cases, spine, motor, previous hood, cradle, tray and battery references |

The **356 operations** include 122 designated controls. Empty native Common permits face contact. No distance outputs or isolated animation frames establish motion. The straight covers extend through travel, and seated versus free TPU are tested separately. A 0.35 mm enlarged parallel-axis peg clears rigid walls and the tie at aligned clocking. TPU side force is unknown. A 0.30 mm shorter clamped stack still clears the plug, a 1.10 mm change bottoms it. The rigid transit checks do not model forced insertion, sleeve migration, threads, hands, wiring, elastic deformation or the parallel electronics revision. [M2](../modular-drive/README.md) and [M3](../modular-fit/README.md) retain the unchanged ear, cap, clamp, bearing and gauge access checks.

**Rejected trials remain inspectable.** [Receiver C](drive.json) lacked the intended input backup contact. Receiver D added excessive overhang layers. Receiver E uses sloped flats and a blended taper. [Earlier wheel checks](wheelchecks.json) used receiver C and incorrectly expected a journal-only cover to bound the inboard rim and a 0.30 shift to bottom the wheel. The selected runs independently check the rim difference, cover the whole wheel, and include a real bottoming control. The wheel A–C superseded wheel STEP and STL files have an added .xz suffix. Decompressed hashes match the original records. All selected exports are directly usable.

Run `py -B design/modular-preload/verify.py` and `py -B design/modular-preload/test_m4.py` from the existing checkout. [Bindings](bindings.json) pin evidence. The [earlier checks](../modular-fit/validate.py) and `py -B tools/check_ci.py` cover prior work. Do not re-author over trials. Roller-300 owns this directory under a 32 MiB retained budget until superseded and unreferenced.

**Continuation** starts with the measured receiving record. Remaining risks include PETG creep, layer splitting at the one-piece journal, clamp and nut retention, 21 mm bearing spacing, TPU wear, twist and axial migration, shock transfer, fatigue, noise and guarding. No physical print, purchase, powered trial, structural or child-use qualification.
