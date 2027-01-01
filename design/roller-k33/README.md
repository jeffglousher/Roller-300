# K33 · Two-drive chassis coupon for CyberBrick

**Superseded for the next trial.** Use the [K34 housing-only plate](../roller-k34/plate/K34-Housings.3mf) to reuse the drives and wheels. Skip the receiver shelf. The following full-set study remains for reference.

[Open the two editable PETG plates](plates/Roller-K33-Prepare.3mf) · [TPU for AMS](../roller-k28/plates/K28-Inserts.3mf) · [Native assembly](review/Roller-300-K33.limo) · [Bench sheet](trial.csv)

**Ready for a print and unpowered fit check. Powered testing remains on hold.** Nothing has been sent to a printer. No controller or power configuration has been changed.

![K33 twin drive with a removable blue shelf and an orange receiver case allowance](review/pair.png)

Use the two existing INJORA continuous servos and four real 6907 bearings. The frame and lids are exactly the standalone [K30 center section](../roller-k30/README.md). K33 adds a removable shelf and packages the full drive train. It omits the K31 side disks, electronics-arm reliefs, K32 pack, dock, outer chassis and wheel sensors. The 94 mm radius disks would project 30 mm below the bare 64 mm radius test wheels. This coupon tests the drive and housing. Its mass distribution, ground clearance and traction differ from those of the full vehicle.

## What to print

In Bambu Studio use **File → Open Project** or Ctrl+O and choose the project option. Use Prepare, confirm the loaded material and textured PEI plate, then slice the selected plate. Keep the placements, scale and layer profiles. Clear the bed between plates. The editable files contain no machine code. The [inspection record](slicing.json) contains offline toolpath hashes and estimates. The temporary Preview jobs have been released.

| Run once | Parts | Material | Estimate | Filament cost |
| --- | --- | ---: | ---: | ---: |
| [PETG 1](plates/both/top-1.png) | One lower frame, two lids, two nuts, two new pins, one release fork | 170.41 g | 6 h 05 min | $2.38 |
| [PETG 2](plates/both/top-2.png) | Two Ø128 wheels, two hubs, two inner spacers, two adapters and one shelf | 106.39 g | 4 h 16 min | $1.49 |
| **Both PETG plates** | **17 objects** | **276.80 g** | **10 h 21 min** | **$3.87** |
| [TPU if needed](../roller-k28/plates/K28-Inserts.3mf) | Two servo cushions and two wheel liners | 6.19 g | 33 min | $0.22 |
| **From scratch** | **21 objects** | **282.98 g** | **10 h 54 min** | **$4.09** |

Totals use unrounded material estimates at the saved rates. Allow extra time for cooling, clearing and inspection. These are bare PETG wheels with internal TPU inserts. There are no printed bearings or tires.

- **If the K30 assembly is complete**, print just the [shelf-only project](plates/K33-Shelf-only.3mf), 11.11 g and 24 min 27 s. Plate 2 already includes that shelf.
- **If you have the K26 drives and wheels**, use plate 1 and the shelf-only project. Estimate 181.52 g and 6 h 30 min. Keep the matching hubs, adapters, spacers and wheels after inspection. Use fresh pins. Do not mix earlier frames or lids with K30. Use K28 relaxed inserts if the older set binds. They have 0.05 mm more clearance per internal drive face.
- **If the receiver stays offboard**, omit the shelf, its ties and its four fastener sets. Reslice after any edit. Keep paired drives mechanically identical.

### Process and tradeoffs

X2D, 0.4 mm nozzle, PETG Basic, one wall, 5% gyroid, five top and three bottom layers, by layer, no supports or prime tower. Only the tall hubs have 2.5 mm outer brims. Keep the frame seam down, lids roof down and wheels outside face down. Each servo adapter is a separate part nested in a spacer opening. Separate after cooling. Preserve four 0.10 mm layers between 20.40 and 20.80 on the three housing objects, with 0.20 mm elsewhere. Check bed alignment carefully. Minimum margins are 1.28 mm on plate 1 and 5.00 mm on plate 2. Do not auto-arrange or add a frame brim without reviewing the placement again.

[TPU settings](../roller-k28/slicing.json) stay at two walls, 35% gyroid on the cushions and 45% on the liners, by object. Confirm the live AMS assignment. Keep both materials in separate projects.

An offline [grid trial](speed-study.json) saved 22 minutes but used 6.24 g more and increased the largest nut path interval from 18.14 to 28.18 mm. [Rectilinear](line-study.json) saved 33 minutes but raised the largest lid interval from 27.47 to 40.83 mm. These intervals measure distance between previous-layer path crossings or endpoints. They do not predict sag directly. Gyroid keeps the largest screened interval below 28 mm. No strength or service life follows from that check.

## Hardware for two sides

| Item | Quantity | Fit check |
| --- | ---: | --- |
| INJORA INJS035-360 with matching center screw | 2 | Confirm actual teeth, neutral and engagement |
| 6907-2RS, 35 × 55 × 10 mm | 4 | Two per hub, one 21 mm printed inner spacer, 31 mm center spacing |
| M4 × 20 socket head cap | 12 | Six per lid |
| M4 × 12 socket head cap | 4 | Optional shelf only |
| M4 flat washer Ø9 × 0.8 and plain nut 7 AF × 3.2 | 16 of each | 12 for the two lids, four for the shelf |
| Two nonconductive straps, insulated receiver case and strain relief | 1 set | Shelf slots 11 × 3.5, straight gauge 8 × 2 mm. Keep buckles and tails clear |
| CyberBrick receiver with core and paired controller, external protected power and independent cutoff | 1 setup | Confirm exact equipment, output waveforms and capacity before power |

The printed hub, nut and split pin retain the wheel. No metal horn, separate axle bolt, belt or second spacer. Check actual cap, washer and nut sizes against the kit. Do not count on the printed shelf to hold a test stand.

## Installation and receiving checks

1. With power disconnected, inspect both seams and the inverted lids. The servo bed bridges span about 20.63 mm. Check for sag and a flat land. Hand-seat the empty lids. Reject any rocking or gap that would have to be closed with screws.
2. [Fit the shelf](review/shelf.png) under the empty lower at X ±11, Y ±49. Feed the straps first. Insert four nuts from the adjacent side slots and hold them until engaged. Use M4 × 12 screws with flat washers from below through the 3 mm shelf. Check the [underside](review/under.png) for flat contact, full engagement and no crushing. Nominal screw-tip allowance is only 0.40 mm. Remove in reverse and catch the nuts.
3. Use the [K30 assembly sequence](../roller-k30/README.md#unpowered-fit-and-service-order) and [two-side sheet](../roller-k30/fit.csv). Check the bearings, spacer and hub first without the servo. Confirm free rotation before coupling. The modeled smooth Ø5.90 spline intersects the Ø5.70 adapter pilot by 0.10 mm radially on each side. Try the actual teeth by hand before using the factory screw. Never draw the adapter on with the screw. The case opening is 40.50 mm high with no nominal height allowance.
4. Fit both TPU inserts without folding. Check wheel runout, seated nut and pin recovery. Route both leads through the central opening before closing the lids. Keep bearing screws even, then seat the servo screws. Reject binding, loose hardware, cracking, over 0.30 mm axial travel, under 0.15 mm parking clearance or over 0.10 mm axis error. Recheck after 24 hours. Nominal width 295.80 mm plus 0.30 mm outward per side leaves 3.60 mm for all other variation, runout and measurement uncertainty. Measure the actual outside maximum through a turn. Limit 300 mm.
5. The orange block in [view 62](review/route.png) reserves **38 × 36 × 30 mm** for an insulated receiver case. The red blocks check two 8 × 4 mm straight wire passages. Confirm the actual core, plugs, bend radii and strain relief. Route over the top and away from both wheels. Strap the case without loading a connector or bare PCB. Check that it cannot slide. Release the straps and unplug before lid service. The orange and red blocks are gauges only.
6. At level, the shelf has 20 mm nominal clearance and the screw heads have 15.2 mm. Pitch toward the shelf can put its edge on the floor at about 17° even without flex or straps. For angle θ, edge clearance in mm is 64 − 44 cos θ − 75 sin θ. Inspect pitch with the complete temporary rig, cables and ties. Do not depend on the tether to hold the frame level. If it cannot settle and clear, keep the receiver offboard and the wheels raised.

## Before any powered test

This is a one-wall learning build. Reject cracked lands, poor bridge closure, softened threads, whitening, loose pins or case movement. Keep people off the coupon. Use a rigid independent support and guarded wheel clearance. The first test is for an adult builder with the wheels raised. No child use or floor release.

I assumed an X11 plus core on the shelf and power offboard. The [Bambu X11 sheet](https://store.bblcdn.com/s1/default/fe6984b2ca8845929a2b6984eea619aa/Remote_Control_Receiver_Shield_-_XA004.pdf) gives 30 × 29 mm for the shield, 5 V servo ports and a 3 A maximum for the board. That does not establish simultaneous startup capacity. [INJORA](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) specifies 4.8–6.0 V and 1500 µs at 330 Hz. Verify actual receiver variant, firmware, two independent servo channels, pinout, neutral pulse, frequency and current margin. Keep receiver input voltage off the servos. Do not parallel supplies or assume a brushed-motor program drives the servo ports.

Follow the [control checks](../roller-k23/BENCH.md#fixture-and-first-control-checks) with the K33 dimensions above. The shelf occupies the underside fixture holes. For a stand sharing those holes, remove the shelf and keep the controller offboard. Never stack both under the short screws. Check the cutoff and loss of signal before coupling. Verify each servo separately, then both raised. Record mirrored directions, no creep for 60 seconds, slow starts, coast after neutral, voltage and peak current. Stop for reset, jump on reconnect, sway, heat, pin movement or any rubbing. Avoid deliberate stalls and abrupt reversals. Balance, traction and braking remain unmeasured.

## Verification and reproduction

[Native model](review/Roller-300-K33.limo) reopened with 62 features, 62 views and zero errors. All original 58 views remain. Views 59–62 show this coupon. The [shelf history](shelf/Shelf.limo), [STEP](shelf/Shelf.step) and [STL](shelf/Shelf.stl) replay as one part with a closed export. Other STEP files in that folder are inspection tools.

[Native scan](review/scan.json) screened all 990 nominal pairs among 45 active bodies. It ran 121 close intersections, 59 positive controls and 28 additional nut route, driver and strap checks. No added conflicts. Two known spline flags remain. The first [interrupted scan](review/interrupted-scan.json) indexed a temporary result in the source metrics and stopped before counting rows. The corrected run reloaded the original model, checked every pair again and restored the sources. These are nominal static and straight passage checks. Cable bends, loose fastener handling, case fit, strength and powered behavior still require receiving tests.

The [slice audit](slicing.json) compared sources and placements to 0.0001 mm, checked layer membership, all four lower grooves, both lid pads, pin slots, six openings per wheel, four shelf bores and four slots. Both projects sliced without warnings or support paths. A fresh reslice reproduced the inspected paths. Run `py -B design/roller-k33/check33.py` for the retained checks or append `--reslice` to repeat the offline slice with the recorded engine. The check discards scratch jobs automatically. No physical fit, drive or acoustic result has been recorded.
