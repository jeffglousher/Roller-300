# Roller-300 · M3 mechanical fit review

**28 December 2026 · Unpowered only · Hold full printing.** The original offset clash is reproducible. M3 clears it on both sides, but a wider socket doubles ideal reversal play. Keep the reversed tie and test the smallest socket that fits the measured alignment. The unchanged garden adapter and independent bearing support remain the design references. No electronics changes.

[Native assembly](M3/Roller-300-M3-fit.limo) · [Axial sections and isolated intersections](sections/Drive-interface.limo) · [Editable receiver and spine](test-c/test-c.limo) · [Separate reinforced carrier](lip/lip.limo) · [Original M2 report and assembly sequence](../modular-drive/README.md)

![M3 modular drives](M3/assembly.png)

## Filament budget

Estimated deposited grams including individual plate brims. The assemblies each include one shared base. The one-drive test includes the complete base and left drive. DS10 has separately handed inboard caps and both rails per drive. All twelve M3 plate types count once in the trial. Double everything except the spine for two drives. Exclude coupons, scrap, hardware, servos, guards, electronics and future attachments.

| Bambu X2D, supports off | Left and base | Both and base | PETG for both | TPU for both |
|---|---:|---:|---:|---:|
| DS10 belt, 90 wall limit | 1,210.21 | 1,901.11 | 1,774.03 | 127.08 |
| M3 direct, 90 wall limit | 941.57 | 1,714.96 | 1,589.26 | 125.70 |
| M3 with separate reinforced carriers, same settings | 943.46 | 1,718.74 | 1,593.04 | 125.70 |
| DS10 belt, 5 walls | 925.90 | 1,448.61 | 1,321.53 | 127.08 |
| M3 direct, 5 walls | 605.21 | 1,137.28 | 1,011.58 | 125.70 |

**Use the dense estimate for planning.** At comparable high perimeter caps the two-drive saving is 186.15 g (9.8%) or 182.37 g (9.6%) with the reinforced carrier pair. The one-drive saving is 268.64 g (22.2%) before reinforcement. The dense M3 change from [M2](../modular-drive/print-register.json) alone adds 0.69 g for two drives at M2's 30/90 settings. The new receiver and spine account for that change. The 90 cap gives the same displayed M3 grams as the diagnostic 30/90 selection.

| Dense comparison | DS10 | M3 | Change |
|---|---:|---:|---:|
| Shared base | 519.31 | 168.18 | −351.13 g |
| Wheel, ring and skin, each | 362.83 | 415.39 | +52.56 g |
| Remaining printed drive, each | 328.07 | 358.00 | +29.93 g |
| Installed printed pieces, both sides | 35 | 23 | −12 |

The simpler drive actually adds 82.49 g per side including the wheel. The open spine supplies all of the net saving. This is a comparison of the two mechanical fixtures. The final chassis must still carry mounts and shielding. At five walls the apparent saving grows to 311.33 g (21.5%), but nine of twelve M3 parts have bridge or floating-shell flags. That estimate is unsuitable as a reliable print target.

[Dense slices](dense.json) · [Five-wall comparison](five.json) · [M3 replacements](test-c/plastic.json) · [DS10 quantities](../drive-stack-redesign-2026-10-18/DS10-parts-assembly-register.json). X2D main 0.4 mm nozzle, 0.20 mm layers, PETG HF and TPU for AMS profiles, 15% gyroid setting, 3 mm outer brim. Large perimeter counts intentionally fill most sections. They are diagnostic settings, not a strength recommendation. The same Bambu engine and bound profiles were used. Check [validation](validate.py) for the exact transformations, source digests and displayed gram totals.

## Where the two parts hit

| M2 at +0.22 mm X | M3 at the same offset |
|---|---|
| ![M2 offset section](sections/before.png) | ![M3 offset section](sections/after.png) |

In both native sections the servo is left and wheel right. X points up. Orange is the adapter, teal the receiver and grey the M6 tie. In the [section model](sections/Drive-interface.limo) the first view isolates both M2 collision solids. The other views show the joints. The displayed mesh is too coarse to measure the overlap. Read the dimensions and [native intersections](native.json) together.

1. **Top orange corner against teal wall.** The unchanged 14 mm rounded square has R1 corners. The 14.4 mm M2 socket has R1.2 corners with the same arc centers. Between Y56.3 and Y67.1, a +0.22 mm parallel shift consumes the 0.20 mm radial clearance and intrudes 0.02 mm at the leading corner.
2. **Bottom inner edge of the orange bore against the grey screw tip.** A 6 mm screw occupies the 6.4 mm center passage from Y64.6 to Y67.1. The same shift consumes the 0.20 mm radial gap on the opposite side. Both parts clear at nominal coaxial seating. The intentional spline fit at the servo is a separate receiving gate.

M3 changes the mouth to 14.8 mm across flats with R1.4 corners. The M6 now enters from the servo side with its head behind the square at Y68.6, leaving 1.5 mm axial space beyond the peg. The washer and locknut go on the wheel side. Narrowing the spine channels to 42.30 and 54.30 mm halves the nominal play of each foot to ±0.15 mm. Opposite seating can still give 0.30 mm relative shift. Guide clearance alone cannot control vertical offset, tilt or runout.

Native CAD tested +0.22 and +0.30 mm on both sides. A deliberately excessive +0.45 mm offset hits. A separate 0.35 mm expansion around the peg covers every parallel transverse direction at aligned clocking during axial disengagement. Its intersection with each new mating solid is empty on both sides. The receiver moves outward away from the peg shoulder. The offset result does not cover relative twist, a cocked shaft, deflection, contact pressure, or the missing servo center screw. Empty topology can include touching faces. No distance witness is used.

### Why the wider square remains a trial

[Rotation checks](twist.json) bracket first contact with the actual adapter. A centered corner projects 6(cos θ + sin θ) + 1 mm onto a socket flat. First contact occurs at 7.2 or 7.4 mm respectively. Multiply twice that angle in radians by the 123 mm wheel radius to estimate unloaded tread travel between opposite contacts.

| Socket | Clear in both directions | Interference in both directions | Total ideal play | Tread arc |
|---|---:|---:|---:|---:|
| M2 | 1.9° | 2.0° | 3.89° | 8.34 mm |
| M3 | 3.9° | 4.0° | 7.92° | 17.00 mm |

This is the square joint alone. Gear lash, the hex coupling, friction and elastic windup remain unmeasured. The larger dead zone can cause a clunk when direction changes. Retain the bolt reversal, measure registration at both ends of engagement and trial the smallest practical close-fit receiver with that bolt arrangement. Use 0.10 mm resultant as a provisional alignment target. Reject drag, visible side loading, poor refit repeatability or excessive take-up. Do not rely on servo bearings to center the wheel.

## PETG details and build register

[Base register](../modular-drive/print-register.json) and [original assembly instructions](../modular-drive/README.md) apply with the following substitutions. Each replacement has one closed STL component. The reinforced carrier is a separate test part. The saved M3 assembly and its 1,714.96 g total retain the original carrier.

| Qty for one / two | Replacement | Bed face | Dense g each |
|---|---|---|---:|
| 1 / 1 | Spine [STEP](test-c/spine.step) · [STL](test-c/spine.stl) | Z minimum | 168.18 |
| 1 / 2 | Receiver [STEP](test-c/receiver.step) · [STL](test-c/receiver.stl) | Mouth, Y minimum | 38.66 |
| 1 / 2 | Optional reinforced carrier [STEP](lip/carrier.step) · [STL](lip/carrier.stl) | Lip, Y maximum | 166.79 |
| 1 / 2 | [Combined tie witness](test-c/axle.step) | Purchased, never print | — |

Other parts retain their original orientations. Lay the servo plate, hub and wheel with their outboard faces down. Place the donor's round end down in its own export coordinates. The cap, spacers, TPU sleeve and trim ring start on their inboard faces. All twelve dense M3 slices have zero support moves, bridge flags and floating-shell flags. Check overhangs at adapter layer 19, receiver layer 82 and wheel layer 172. None have been printed. No supports approved.

- Main sections are substantial. The spine is 8 mm, both feet 10 mm, motor plate 6.5 mm and cup nominal wall (80 − 62.2) / 2 = 8.9 mm. The thin detail at a pocket or tool hole governs local printability.
- **Bearing lip.** A Ø3 drift port at radius 29.45 leaves only 29.45 − 1.50 − 27.75 = 0.20 mm beside the lip opening. At a countersink the outer edge is 40 − 35.8 − 3.35 = 0.85 mm. The [carrier trial](lip/lip.limo) opens both ports to the center and grows the outer diameter to 83 over the last 5 mm. The countersink margin becomes 2.35 mm. The 62.2 seat stays unchanged. The dense slice adds 1.89 g per side with zero flagged layers. The new lip loses some outer-ring support at the two slots. Confirm that the drift touches outer-race metal only and inspect lip cracking and bed squish.
- **Remaining thin spots.** The trim screw recess leaves 1.2 mm beneath its head. Hub nut pocket roof is 1.8 mm with about 1.76 mm at the closest outer corner. Receiver head capture has only 1.4 mm of full-depth flats. Check print continuity, nut breakout, head rotation, under-head fillets and clamp creep with hardware coupons. The replaceable 2 mm tread is intentionally flexible TPU. Verify key fit, retention and out-of-round on the actual wheel.

## Assembly changes and hold points

1. Begin with [receiving coupons](../modular-drive/coupons/coupons.limo). Measure case, spline, center fastener, bearing chamfers, two race widths and spacers. Check shoes, guides, receiver and head pocket on small samples. Keep the foot stop positions and independently center both shoes with matched strips nominally 0.15 mm per side, adjusted to measured dimensions. Remove the strips vertically. Verify clamped registration before and after a refit.
2. Trial the cup and bearings first. Keep the M2 outer-stack allowance of 0.30 mm. Match race spans, check free rotation after clamp-up and avoid preloading bearings or pressing on seals. Confirm removal via both open ports on the separate carrier. Defer the larger wheel and fixture until small fits pass.
3. On the bench secure the hub to the wheel with nuts captured during assembly. Fit hub through bearings, insert an M6 × 75 fully threaded hex bolt through the receiver mouth and seat the receiver on the hub tenon. The bolt points outward. Hold its head seated while fitting the Ø12 × 1.6 washer and AF10 locknut through the Ø26 wheel opening. Use a socket within Ø18. Verify the head cannot spin in PETG during tightening or release. On removal, catch the head with the cartridge off the motor. Never force the peg home using the clamps.
4. The idealized head is AF10 × 4, seat Y72.6, thread end Y147.6, nut end Y145.6. A hypothetical ±0.6 mm length range puts the tip at Y147.0–148.2. A 1.8 washer and 6 mm nut could leave only 1.2 mm projection at minimum length. This is a sensitivity calculation. Measure actual locking engagement, head relief, socket depth and projection. The [DIN 933 example](https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/Hex-Bolt-Full-Thread-M6x75-Bright-Zinc-Plate-8.8.html) identifies the intended form. No particular lot is accepted. The simplified witness omits threads, tool internals and fillets.
5. Leave the opposite side installed. Remove the outer shoe clamps and slide the complete cartridge outward 64 mm. Unplug and clear the motor lead before withdrawing the motor module 110 mm. Reverse for installation. Views 22–24 and 28 illustrate service. View 28 is an exploded relationship diagram. Never push an assembled washer and nut through the bearing bore.
6. Width is **296.6 mm nominal**. Per side allocate 0.30 float, 0.15 bearing play, 0.40 installation error, 0.35 runout and 0.20 skin or hardware variation. This gives 299.4 mm overall. Retain the 299.8 mm receiving ceiling and 149.9 per side through a complete hand revolution at both endplay extremes. All allocations and actual hardware remain unmeasured. Check the bolt end independently.

## Evidence and continuation

[Assembly reopen](M3/reopen.json) recorded 411 features, 28 views and zero errors, with 77 installed bodies in view 19. The first 18 named views are preserved. [Native sections](sections/reopen.json) reopened at 36 features and three views with zero errors. Installed build 4e5a3dfd, executable SHA-256 starting 17136cf2, 64 payloads verified. Native controls and outcomes by scope follow.

- [Joint, guide and tool checks](native.json) contain 122 Booleans including controls, comparisons and rejection probes. [Rotation](twist.json) adds 11. These use new document-local identities.
- [Carrier](lip/recheck.json) adds 30 checks. [Travel](travel.json) adds 67 including a continuous annular envelope around the added flange material over 64 mm travel on both sides against the spine, motor region and retained hood, tray, cradle and battery references. It also checks gauge extraction. These checks supplement the unchanged M2 evidence. They do not qualify future electronics, a complete loaded assembly, or arbitrary motion.
- Preserve [first transition](first/build.json) with unintended snapped geometry, [second transition](test-b/plastic.json) with eight receiver overhang layers and the selected [third transition](test-c/build.json) with explicit sketch points. [Initial carrier run](lip/local.json) stopped on a duplicate sketch name after slicing. [Initial travel run](paths.json) stopped on a duplicate control label. Their running flags are interrupted records. Both jobs exited. Only the independent completed retries count as native checks.

Run `py -B design/modular-drive/validate.py` and `py -B design/modular-fit/validate.py` from the existing checkout. [Bindings](bindings.json) pin the evidence. Roller-300 owns this 8 MiB retained study until superseded and unreferenced. No runtime changes, electronics changes, print, order, powered test or child-use approval. Next engineering gate is the measured joint and bearing trial, followed by a full repeat of installation and removal on the selected parts. Preserve the outstanding risks of direct shock transfer, short bearing spacing, PETG creep and layer splitting, lock retention, tread lift, fatigue, pinch protection and noise.
