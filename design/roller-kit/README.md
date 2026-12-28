# K3 · Roller hardware matched to the photographed kit

**Unpowered fit study, 28 December 2026.** [Native assembly](K3/Roller-300-K3.limo) · [Selected 3MF projects](Roller-K3-projects.zip) · [Parts and hardware](register.json) · [Slice checks](material-check.json)

Use the 3MF files extracted from the **K3 archive**. Start with both PETG HF gauges in `01-first-fit`. The register’s `archive_member` selects the issued plate. Its `project` field points to the original source for comparison.

The M4 × 20 socket screw in the DIVANC label replaces the two sizes of long clamp bolts and the M3 button screws. There is one separate M6 × 75 center bolt per wheel. Keep the servo manufacturer's own center screw. The kit has no source for either that proprietary screw or the long M6. The printed PETG Ø35 shaft remains integral with the wheel. The M6 holds the rotating assembly together through the bearings' inner races. The servo drives the two TPU interfaces at 1:1.

![Kit clamp positions](K3/slots.png)

## Pull from the kit

| Item | One wheel-free trial | Complete two-drive Roller | Label quantity |
|---|---:|---:|---:|
| M4 × 20 socket cap | 6 | 20 | 20 |
| M4 plain hex nuts | 6 | 20 | 90 |
| M4 flat washers, one per upper clamp bolt | 6 | 12 | 90 |
| Spring washers | 0 | 0 | 90 in M4 |

The full count includes trial screws reused after inspection. The full set leaves zero spare M4 × 20 screws. The remaining design uses no kit M2, M3 or M5. Each side uses two M4 screws through the servo strap and four through the two bearing keepers. Only the rolling configuration adds four around the ring. The ring screws seat directly against PETG in recessed holes, without washers. The kit label identifies lengths and nominal counts. Inspect remaining stock, pitch, straightness, head, thread length, washer and nut dimensions. The label does not establish the fit of any particular bag.

## Small external quantities

Two complete sides require twice the trial quantity. US Amazon could not be opened directly. The entries below are size-specific leads from indexed product data. Confirm the selected variant and quantity before ordering. Availability, brand and actual dimensions are unverified.

| Per trial | Both | Item and candidate pack |
|---:|---:|---|
| 1 | 2 | INJS035-360 and the matching center screw, verify on the actual servo |
| 2 | 4 | 6007-2RS, 35 × 62 × 14 mm, both seals. [Amazon pair](https://www.amazon.com/dp/B0819YT84G) · [Part number reference](https://maxtran.com/2pack-timken-6007-2rs-double-rubber-seal-bearings-35x62x14mm-pre-lubricated-and-stable-performance-and-cost-effective-deep-groove-ball-bearings/) |
| 1 | 2 | M6 × 75 fully threaded external hex head, 10 mm across flats, one Ø12 × 1.6 flat washer per side. [Amazon four sets](https://www.amazon.com/dp/B0DSKYZ5JP) · [Pack index](https://epricehistory.com/4-pack-hex-head-screw-bolt-nuts-flat-lock-washers/item/5nz18en3mk8) |
| 1 | 2 | M6 × 1.0 non-flanged nylon locknut, target 10 mm across flats and 6 mm high. [Amazon part search](https://www.amazon.com/s?k=Dorman+784-752D) · [Dorman 784-752D three-pack](https://www.dormanproducts.com/p-101137-784-752d.aspx) |

The 65.4 mm grip runs from Y72.6 to Y138. The washer, 6 mm nut and 2 mm nominal thread projection account for the remaining 9.6 mm. The lock washer and ordinary nut in a general bolt kit cannot substitute for that locknut. Check the actual under-head fillet and flat washer against the Ø12.6 recess. Check the bolt seats in the 10.35 mm hex pocket, the nut engages the locking element, the bearing races turn freely, and the Ø18 tool clears. No separate drive shaft, horn, belt or purchased coupler is needed for this design.

## Bambu TPU for AMS

| Plate in the K3 archive | Function | Per part | Wheel-free trial | Both drives |
|---|---|---:|---:|---:|
| `02-drive/liner.3mf` | 18 mm output square to wheel center | 1.83 g | 1 | 2 |
| `02-drive/cushion.3mf` | 14 mm servo adapter to receiver | 1.43 g | 1 | 2 |
| `05-full-only/tread.3mf` | Replaceable traction skin | 56.60 g | 0 | 2 |

Use **Bambu TPU for AMS** for all three, including both sides of the coupling. The receiver, adapter, wheel journal and all other prints use Bambu PETG HF. Each project uses one filament. Before printing, verify the physical AMS slot matches the selected material. For the TPU plates, confirm the X2D 0.4 mm preset, 230 °C nozzle and 35 °C textured PEI bed. The [Bambu TPU for AMS data sheet](https://store.bblcdn.eu/s8/default/0b83dc5419534babb4287686cb8c7375/Bambu_TPU_for_AMS_Technical_Data_Sheet.pdf#page=1) lists 68D hardness, drying at 70 °C for 8 h in a forced-air drying oven, sealed storage below 20% RH with desiccant, and glue on PEI. Keep supports off. Stop for review if the print needs them.

**Try the output liner first.** Each [relieved drive band](../modular-preload/README.md) is 2.65 mm free in a 2.50 mm gap. The intended 0.15 mm squeeze per face (5.66%) is untested with this firm TPU. The output liner has only 5.29 mm³ of nominal space left for material movement. After the gauges pass, use the PETG receiver and wheel center with the liner, then check the cushion with the adapter and receiver before printing the frame coupon. Keep the motor disconnected. Measure the parts, fit each by hand, mark the mating squares and reverse gently by hand. Record free motion, twist and return, then remove and refit. Stop for binding, rolled edges, axial bulging, slip, permanent set or failure to seat. Never draw a tight coupling together with the M6 bolt. Adjust the fit only after measuring the interference. Backlash, shock absorption and recovery remain unverified.

Leave the tread for the full wheel. Confirm it seats over all six keys and clears the ring without bulging. Recheck width, indoor grip, floor marking and rolling noise on the actual material.

## First fit and service

1. Measure a nominal M4 × 0.7 with a Ø7 × 4 head, 3 mm key, 7 mm across flats × 3.2 nut and Ø9 × 0.8 washer. [M4 dimensional reference](https://alternametals.com/fasteners/m4). The printed passages are Ø4.5 with 7.4 × 3.8 side slots. Print the two small station cuts in folder 01 first, 4.10 g including brims. Both are native intersections of actual parts. Inspect the slot roof for sag and the bore for obstruction. Use a temporary 0.30 mm flat gauge between the two test pieces to represent the strap's nominal gap. Insert the nut from the side. Center it with a blunt tool, hold it until threaded and check full engagement and removal. The nominal 0.20 mm per flat leaves some adjustment. Forcing the nut to the backstop can leave it off center. Stop if it jams, spins, strips or lifts the roof.
2. Follow the [M5 unpowered receiving gates and rotating stack order](../roller-coupon/fit.md) for the shared servo, TPU fit, M6 clamp, bearing, lead and measurement checks. Substitute K3 hardware, K3 printed pieces and these fastening steps. Confirm the real round Ø5.70 garden adapter on the actual spline, both TPU fits and center screw before larger pieces. No printed spline teeth. No powered or slip test has been performed.
3. For the wheel-free trial, use project folders 02 to 04. Bench-assemble the receiver, central tie, both bearings and spacers and the K3 center. Fit the washer and locknut last on the output. Check turning without the servo, then dock and lower as a unit. Independent supports stay. Y95 and Y117 keepers have their lips facing away from each other. Fit the servo strap with measured stops and packing. Retain the M5 alignment target of ≤0.10 mm resultant at both ends. Do not use screws to draw together a binding shaft or deform the case.
4. Load the side nuts and engage each M4 screw with one flat washer from above. Keep access to each pocket until the nut has caught. No bottom hardware. The nominal 20 mm covers 0.8 washer, 9.8 upper grip including any motor gap, 4.6 PETG roof, 3.2 nut and 1.6 projecting thread. Nominal tip clearance in the blind hole is 2.6 mm. Measure the actual stack before tightening. Support the assembly, catch each nut on release, lift the keepers and strap and remove the coupon drive vertically. Loose nuts can escape during service.
5. For a later full rim use folder 05 in place of 04. Assemble tread and ring **off the vehicle**. Slide on the relaxed TPU skin with all six keys aligned. Insert each nut from the inboard face and hold it in the pocket while starting its matching screw. Seat the screw directly on the ring. The ring seat at Y144 and nut face at Y132.9 leave 5.7 mm thread beyond a nominal 3.2 nut, recessed about 1 mm behind the boss. The head ends 0.30 mm below the outer ring. Check clearance on the real screws and witness-mark every fastener. Remove the wheel before servicing these nuts.
6. Use the [pilot exchange in the M5 card](../roller-coupon/fit.md) for full wheel installation. Keep the outer washer and locknut off until the pilot is out and the journal seated. Hand-support the loose spacer. Reverse this order to withdraw the complete wheel outward 72 mm. K3 nominal installed width is 296.60 mm. Inherit the per-side allocation of 0.30 outer float, 0.15 bearing play, 0.40 position, 0.35 runout and 0.20 skin or fastener variation. Budgeted 299.40 mm. Measure at both extremes over a revolution, ≤149.90 each side and ≤299.80 overall. All physical values pending.

## CAD and slicing record

[Production frame and exact center cut](relief/relief.limo) · [Selected frame STEP](relief/frame.step) · [Coupon STEP](relief/frame-coupon.step) · [Keeper sources](mounts/mounts.limo) · [Wheel, center, ring and tread](rim-b/rim-b.limo) · [Station cuts](station/station.limo)

The [saved assembly](K3/views.json) has 55 bodies across both configurations, 53 installed in view 01 and 21 in view 03. [Desktop replay](K3/reopen.json) confirmed all 11 views and zero errors. View 08 exposes the nut slots. View 11 illustrates the rim, with each screw and nut moved as a unit for display only. Assembly and native STEP/STL exports are separate. Use the register and archive for selection. The archive carries K3 labels and corrects the inherited Generic PETG filament ID (`GFG99`) on the issued plates. The packaging check allows only those changes to the reviewed sources. The original meshes, placement, process settings and previous findings remain available.

The [local re-slice](material-check.json) verified the X2D output from every issued 3MF. Three plates reported `TPU-AMS` / `GFU02`, the other fourteen reported PETG HF / `GFG02`. All 17 retained their geometry and placement within 0.0001 mm. Two exploratory PETG replays differed from the original estimate or path summary on the outer keeper and full wheel. The complete saved run matched all 17 original mass, time and feature summaries. The initial slice screen allows one second of variation and the greater of one move or 0.1% per feature. It requires identical grams, flagged layers, layer count and support count. K3 verification additionally requires an exact match of the saved times and feature summaries. Run `py -B design/roller-kit/material_check.py --reslice` for a strict local replay. This offline check does not test AMS feeding or actual fit.

| Selected set | PETG HF | TPU for AMS | Total | Time estimate |
|---|---:|---:|---:|---:|
| One unpowered trial | 219.90 g | 3.26 g | 223.16 g | 8 h 28 min |
| Complete mechanical set | 918.67 g | 119.72 g | 1,038.39 g | 30 h 51 min |

Estimates use separate plates with brims. The receiving pieces, scrap, hardware and any guards are additional. The trial frame in folder 04 is 131.23 g and the full frame in folder 05 is 257.43 g, Z down rotated 45° for the latter. X2D, 0.4 nozzle, 0.20 layers, four walls, 15% gyroid. No support moves or slicer warnings. Sparse infill produces floating-shell and bridge paths. The two side-slot roof levels add overhang-wall paths at frame layers 323 and 374. Inspect both. Check the washer face at layer 13, the full wheel stop at 155, garden adapter at 19 and receiver at 82. Any support needs approval. No print submitted.

![Both drives](K3/roller.png)

### Verification and open risks

The selected ledgers contain 392 native operations including 145 controls. All matched their expected topology. The five conflicts from earlier geometries remain separately recorded. Nine negative tests exercise the saved evidence reader in `py -B design/roller-kit/test_k3.py`.

- The [wide pedestal](fit.json) contacted the old cradle over X −23 to −20 at Z99 to 102. [K2 relief](revision.json) preserves the previous width to Z105 then flares at 45°. It rechecks both halves, the old cradle, tray, battery and hood, vertical entry and bearing travel. Electronics unchanged.
- The [first ring](rolling.json) blocked each of four nut insertion paths at R112.4. The [selected wheel](final.json) moves the axes to R111.1 and checks the full nut and screw approaches, direct seated fits, tread slide and reversal contacts, true center cut, washer and tool, both sides and axial rotation envelope. No selected result relies on an unreliable distance witness.
- [Final mounting checks](mounting.json) include the actual station subset, guide with bare bolt, deliberate washer obstruction, each nut path, top tool and installed screw on both hands. The [source checks](verify_k3.py) bind native exports to the assembly and the two configurations. Run `py -B design/roller-kit/verify_k3.py` from the repository root.
- Four ring fasteners replace six. The ring grows from 4.6 to 8 mm to fit the heads. The outboard print face moves inward 3.4 mm, tread width changes from 33.5 to 30.1 mm, spoke depth from 15 to 11.6 mm and center web from 8.7 to 7.3 mm. The inboard tread stop, overall radius and bearing journal stay in place. Treat the altered edge and material distribution as a new interface for any optical integration. Do not mix wheel or skin revisions.
- Shorter bolts place the clamp load through local slot roofs. Plain kit nuts are restrained against turning by the flats but the screws have no validated anti-loosening provision. The trial requires inspection before and after each fit. Check seam alignment, PETG creep, case clamping, pocket pull-through, bearing roundness, screw retention under reversal, ring lift between screws and wheel stiffness before any operating decision. Actual dimensions, spline transfer, grip, fatigue, noise, shock loads and child-use safety are unresolved. The native fastener envelopes omit threads, fillets and drive recesses. No powered test, purchase or child-use release.

Roller-300 mechanical owns this directory under a 32 MiB retained budget until superseded and unreferenced. Preserve the failed studies and local source. The next physical step is the small fit station with a measured kit fastener, with the drive unpowered.
