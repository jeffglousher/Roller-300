# M5 · Integrated Roller and exact half-frame trial

**Mechanical design candidate · 28 December 2026 · Unpowered fit review only**

[Open the native Roller](M5/Roller-300-M5.limo) · [Open the half-frame X2D project](samples/frame-coupon.3mf) · [Trial assembly and measurements](fit.md) · [Parts, hardware and hashes](register.json)

| Full Roller | Trial with production wheel center |
|---|---|
| ![Assembled M5](M5/roller.png) | ![One drive installed](M5/coupon.png) |
| [One continuous frame](integral/frame.step) | [That frame cut at Y0](half/frame-coupon.step) |
| ![Two servo cradles and two lower bearing saddles](M5/frame.png) | ![Exact half](M5/cut.png) |

Both servo cradles and both lower bearing housings are integral to **one PETG body**. Only the servo strap and two bearing keepers per drive come off for service. This removes the separate motor bridge, lower carrier, base joints, ear screws and sliding feet. The M4 direct drive, axle height and wheel interfaces stay in place. The bracket seats the servo case and its lower ear. Confirm case clamping and lead exit on the actual servo.

The trial body is the native intersection of the production solid with the positive Y half-space. It retains the full width, Z54 bed, motor floor, ear slot, cable relief, rails, shoulder stops and six vertical holes. No test-only bosses or base. The wheel center is a separate Ø41 × 65.7 axial cut of the full M4 wheel, including the real square, journal, shoulder and M6 land. There is no rolling surface in this trial.

## What the plastic estimate means

Bambu Studio 02.08.02.61, X2D 0.4 mm, 0.20 mm layers, **four walls, 15% gyroid**, five top and three bottom layers, 3 mm outer brim. PETG HF with TPU for AMS for the sleeves and full vehicle tread. Separate editable projects, one instance per plate. Toolpaths were measured locally. Machine code has been discarded. No support generation or printer submission.

| Compared set | Previous estimate | Matched four-wall setting | M5 at four walls |
|---|---:|---:|---:|
| Wheel-free trial | 500.87 g | 231.31 g | **225.85 g** |
| Full frame and both complete drives | 1,729.06 g | 1,014.31 g | **1,069.04 g** |

The earlier 15% sparse setting was paired with a 90-wall diagnostic limit, filling much of the interior with perimeters. The trial saves 275.02 g overall (54.9%). Of that, 269.56 g comes from changing the profile on P1 and **5.46 g** from the new geometry at equal settings. The previous trial used a whole spine. For a complete vehicle the integral body and new retainers **add 54.73 g (5.4%)** at matched settings. The benefit is a single alignment datum and fewer structural joints. A broken mount now means replacing the frame.

The bare production frame is **265.20 g**. The half is **134.11 g** or about 4 h 25 min. A new end wall, placement and brim prevent an exact halving. The complete single-drive trial uses **222.59 g PETG + 3.26 g TPU**, about 9 h 2 min. The other 91.74 g includes all keepers and the wheel center drive. The full mechanical print set is 25 pieces, 935.86 g PETG and 133.18 g TPU, about 32 h 15 min. Estimates exclude receiving samples, hardware, fixture, electronics, covers, waste and failed prints. [Matched P1 slices](p1-matched.json) reuse unchanged identical inputs. The matched M4 total counts its original spine once and two drives with the wheel, ring and tread in place of each trial center.

## Print map

Open the individual editable projects below in order of fit risk. Follow [receiving gates](fit.md) first. Do not print the vehicle for the coupon. Re-slice on any material, geometry, placement or setting change. The STL files are in assembly coordinates.

| Trial part, one each | Bed face | g |
|---|---|---:|
| [Garden servo adapter](drive/donor-servo-adapter.3mf) | Round end, Ymax | 6.15 |
| [Pink input cushion, TPU](drive/cushion.3mf) | Ymin | 1.43 |
| [Receiver](drive/receiver.3mf) | Servo opening, Ymin | 18.87 |
| [Violet output liner, TPU](drive/liner.3mf) | Ymin | 1.83 |
| [Inner spacer](drive/short-inner.3mf) | Ymin | 2.94 |
| [Outer spacer](drive/short-outer.3mf) | Ymin | 5.14 |
| [Inboard bearing keeper](retainers/keeper-in.3mf) | Lip on bed, Ymin | 11.51 |
| [Outboard bearing keeper](retainers/keeper-out.3mf) | Lip on bed, Ymax | 11.35 |
| [Servo strap](samples/servo-keeper.3mf) | Zmin | 3.85 |
| [Wheel center](drive/wheel-center.3mf) | Washer end, Ymax | 28.67 |
| [Frame coupon](samples/frame-coupon.3mf) | Zmin, open seats up | 134.11 |

The four coupling parts alone are 28.28 g. Check the real servo, hardware, gauges and sleeves before the frame. The production set substitutes [one long frame](samples/frame.3mf) for the cut and [wheel](drive/wheel.3mf), [ring](drive/rim-ring.3mf) and [skin](drive/tread.3mf) for the center on each drive. The 84 × 254.60 × 79.20 frame lies flat at 45° about Z, with a 239.43 mm square bounding box before brim. Check bed exclusion zones, first layer, corner lift and end-to-end warp.

All 15 selected slices matched source geometry and showed zero support moves and no slicer warnings. The frame, cut and three keepers showed no overhang-wall paths. Splitting the first cap into two different retainers puts both inner lips on the bed. Each keeper uses a peaked roof over the transverse fastener holes. The unselected single cap had five overhang-wall layers. Its project and the earlier half-spine remain only as comparison evidence. **Use the register for selection.**

Sparse interiors still produce bridge and floating-shell paths. The cut has bridge classifications on layers 51, 66, 150, 186, 191, 341 and 392, and floating-shell paths on 119 layers. Inspect top surfaces over infill and the curved saddle for sag. Check the adapter bore at layer 19, receiver head seat at 82, wheel center washer region at 29, and full wheel at 29 and 172. The projects contain no supports. Inspect the actual print before judging PETG reliability. [Frame paths](samples/plates.json) · [Keeper paths](retainers/plates.json) · [Drive paths](drive/plates.json).

## What is installed

![Open seats](M5/open.png)

![Coupling and bearing stack](M5/coupling.png)

The continuous servo drives the orange garden adapter, pink 14 mm square interface, gold PETG receiver, violet 18 mm interface and teal wheel center at 1:1. The two TPU sleeves have 0.15 mm nominal squeeze per face at the contact bands. CAD shows the seated envelopes. Print the relaxed forms. The design eliminates nominal free gaps at those bands. Gear play, TPU windup and set, actual backlash and shock response remain unmeasured. **The round printed adapter has no spline teeth. Actual fit and retention are open gates.** No horn, belt, separate input shaft or purchased flexible coupler is in M5.

Per trial, use one INJS035-360 with a measured matching center screw, two 6007-2RS 35 × 62 × 14, M6×75 full-thread hex axle set, two M4×100 strap sets, four M5×90 keeper sets. See [register](register.json) for washer and nut envelopes. The complete vehicle doubles those quantities and adds six M3×10 trim sets per wheel. Long bolts are top-loaded, locknuts underneath. Verify stock dimensions, driver access and actual case packing. M4 and M5 in the hardware file names are thread sizes.

The chosen section keeps 11 × 14 mm connecting rails, 9.5 mm servo walls before holes, 10.9 mm material beside the widest seat before holes, an 11 mm keeper flange and a 5.9 mm radial crown. The M4 holes leave only 2.50 mm side ligaments at the nominal case walls. M5 holes leave about 2.65 mm toward the seat and 2.75 mm outward. The nominal M4 washer has just 0.25 mm to the outside edge. Inspect these local regions and the ear relief. Also check layer splitting at shoulders, bearing ovality, clamp creep, long-bolt bending, rail-root flex, frame warp and separation of the two keepers. Four walls is a fit trial profile. No strength margin or child-use qualification is inferred.

## Native verification and limits

- [Assembly](M5/views.json) and [independent desktop reopen](M5/reopen.json) recorded 59 features, 59 bodies across configurations, 10 named views, zero feature errors, unchanged hash and six native captures. View 01 has 57 installed bodies. Views 02, 03, 04 and 10 show the whole frame, installed coupon, open seats and bare cut. Views 05–09 are service illustrations. The M6 witness is omitted as a unit in view 07. The real bolt stays captive during axial pull. Old S31, M4 and P1 projects and views remain unchanged.
- [Native production source](integral/integral.limo) · [frame STL](integral/frame.stl) · [native planar cut](half/half.limo) · [coupon STL](half/frame-coupon.stl) · [keeper source](caps/caps.limo) · [wheel cut](cuts/cuts.limo). The combined review imports STEP solids. The authoring files retain construction history. The full-frame and cap studies include unrelated comparison bodies. Select the individual named exports through the register.
- [Seat and crop checks](seats.json) found zero residual solids in both directions, including the rejoined halves. Continuous vertical bounds cleared both sides. Deliberate low seats and excess bearing travel were rejected. The [first run](geometry.json) used a side name reserved for positive controls. The recheck names the two directions separately and reran all 104 operations.
- [Motion and surroundings](travel.json) recorded 244 operations. One wrong-stage test collided with the installed M6 washer and nut at Y138–145.6. Retain the finding. By design the pilot cannot coexist with this hardware. The other groups cleared both bolt patterns and sockets against the frame, installed mounts against four historical rigid references and the swept wheel against the housing. Service assumes overhead access and bottom access with covers removed. No parallel electronics changes or clearance guarantee against future electronics.
- [Rejected pilot control](guide.json) expected contact 0.10 mm too early in the Ø35.4 counterbore. [New pilot checks](pilot.json) verified clearance at 0.10 and 1.90 mm, interference at 2.10 mm, bare-tie passage, rejection of retained hardware, and the vertical center drop. [Staged withdrawal](staged.json) independently checked the locked obstruction, the open shank, square alignment, withdrawal and both hands. The guide and wheel never share the bore. No distance witness or interpolated snapshots are used as a clearance proof.
- Across the selected seat, travel, pilot and staged ledgers there are 429 native operations including 137 controls. The bad sequence remains recorded. Only the corrected order is proposed. Unchanged [M4 contact checks](../modular-preload/coupling.json) and [P1 servo checks](../modular-bench/servo-fit.json) apply to those shared parts. Build 4e5a3dfd, executable SHA-256 beginning 17136cf2, 64 verified payloads. Check locally with `py -B design/roller-coupon/check_m5.py`. The check reads saved evidence without authoring or slicing.

**Next physical gate** is the receiving fit sequence in [fit.md](fit.md). Confirm alignment, cable, ear and clamp shims, withdrawal, seal clearance and endplay by hand. The nominal installed width of 296.60 mm budgets to 299.40 mm and remains unmeasured. No powered release, printer submission or hardware order. Structural, durability, noise and child-use qualification remain open.
