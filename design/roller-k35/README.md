# K35 · Lightweight two-drive fit coupon

**[Open the editable Bambu Studio project](plate/K35-Light.3mf)** · [Native assembly, views 63–66](review/Roller-300-K35.limo) · [Plate layout](plate/top.png) · [Receiving sheet](../roller-k34/trial.csv)

One PETG lower and two identical lids. Reuse the two complete Ø128 K26 wheel drives with continuous servos, four 6907-2RS bearings and existing TPU. No new electronics mounts or hardware. This is a disposable fit coupon. Keep the K31 chassis and K30 housing design unchanged.

![The lids lifted above the relieved lower](review/printed.png)

## What to open and print

Open the 3MF as a **project**. It contains all three editable meshes. The saved file opens in Prepare. Use Slice plate to regenerate Preview after editing. The desktop slice showed 42.79 m of PETG Basic, 128.66 g, 4 h 46 min and $1.80. No job was sent.

- X2D main extruder, 0.4 mm nozzle, textured PEI, by layer, one wall, 4% grid at 22.5°, three top and two bottom layers. Supports, brim and tower off.
- Keep the diagonal layout. Minimum sliced bed margin is **1.28 mm**. Check the plate position before printing. Lower seam down and lids roof down. Preserve the four 0.10 mm layers between 20.40 and 20.80 mm for the clamp height. All other layers are 0.20 mm.
- Inspect the grid crossings for nozzle contact and the long bridges for sag. Check the washer lands for crushing and the exposed curved ribs for lift or splitting. Do not carry the coupon by those ribs.

## What saved plastic

| Same X2D engine | Top / bottom | PETG | Time | Peak interval¹ |
|---|---:|---:|---:|---:|
| [K34 original, 5% gyroid](../roller-k34/plate/audit.json) | 5 / 3 | 175.11 g | 6 h 08 min | 27.47 mm |
| [K35 cuts alone, 5% gyroid](trials/geometry.json) | 5 / 3 | 157.32 g | 5 h 50 min | 26.11 mm |
| [K35 5% gyroid](trials/lean.json) | 3 / 2 | 138.22 g | 5 h 14 min | 30.00 mm |
| [K35 5% grid](trials/grid.json) | 3 / 2 | 140.26 g | 4 h 56 min | 23.14 mm |
| **[K35 4% grid](trials/fast.json)** | **3 / 2** | **128.65 g** | **4 h 46 min** | **21.17 mm** |
| [K35 3.5% grid](trials/mid.json) | 3 / 2 | 125.39 g | 4 h 41 min | 23.79 mm |
| [K35 3% grid](trials/three.json) | 3 / 2 | 118.71 g | 4 h 31 min | 28.05 mm |

¹ Largest interval along a tagged bridge move between crossings or endpoints on the previous layer. This is a screening measure. Actual PETG sag remains unmeasured. The 3% grid and thinner 5% gyroid variants exceeded the existing 28 mm screen. Moving from 4% to 3.5% saved only 3.26 g and 5 min 43 s while increasing this interval. The selected [offline slice](plate/slice.json) saves **46.46 g (26.5%) and 1 h 21 min 41 s (22.2%)** over K34. The cuts account for 17.79 g and 18 min 32 s. The remaining savings come from the process settings. The desktop estimate differed from the offline display by 0.01 g.

## Geometry and service

[Assembled](review/assembled.png) · [Underside](review/under.png) · [Lower](review/frame.png) · [Editable lower](parts/frame.limo) · [Editable lid](parts/lid.limo) · [STEP and STL](parts/)

Four windows open the lower over the hub and spacer areas. Each lid has a tapered opening above the drive and one between the bearings. The four R94 ribs retain their outside curve and a 9 mm band at the seam. The open ends print upwards without closing a new horizontal roof. Four unused arch attachment bosses were removed. The coupon can no longer accept the upper arches.

The [native subtraction checks](review/fit.json) compare both delivered STEP solids to their parents. Inside ±43 mm of the central plane, removed material is confined to the hub, spacer and lid window zones. The bearing seats at 31 mm centers, locating keys, clamp pads and twelve M4 stations are preserved. No material was added. The [K34 clear paths](../roller-k34/README.md#validation-and-limits) for the separate lids, side nuts, tools and open-lid drive transfer therefore still clear for the same rigid parts and poses. These paths were inherited by subtraction. K35 did not repeat the full moving service study. Keep the earlier lid-on lift failures as exclusions.

1. Disconnect power. Check all four seats and both empty lids after cooling. Check for cracks, loose strands, rocking and bridge droop. The 40.50 mm servo opening has no nominal height allowance. Reject a lid that needs screws to pull it into place.
2. Follow the [transfer sequence and parts list](../roller-k34/README.md#reuse-and-transfer). Remove each lid completely before lifting its drive. Keep the two bearings and spacer supported. Restore the leads and fasten each lid with six M4 × 20 socket caps, Ø9 × 0.8 flat washers and plain M4 nuts. Keep tape and wiring clear of all openings, the seam, nut entries and wheel sweep.
3. Check free bearings, seal clearance, pin engagement, endplay ≤0.30 mm per side, parking gap ≥0.15 mm and alignment within 0.10 mm at both ends. Nominal width is 295.80 mm. After 0.60 mm combined outward travel, 3.60 mm total remains for runout, variation and measurement uncertainty. Verify ≤300 mm through a turn and repeat after 24 hours.

## Evidence and limits

The [assembly reopened](review/reopen.json) with 54 features, 66 named views and zero errors. Only the frame and lid definitions changed. The [static scan](review/scan.json) screened 666 pairs, ran 102 close intersections and 37 positive controls, then restored the assembly. The two existing Ø5.90 smooth spline references overlap Ø5.70 pilots by 0.10 mm radially. Verify actual teeth by hand if disturbed. The nominal floor gap remains 23 mm. The native frame cleared at ±16.5° pitch and hit at ±17.5° with the nominal wheels.

The [toolpath audit](plate/audit.json) matched all three meshes to the native exports within 0.0001 mm. It checked all four bearing pockets, both servo bridges, clamp steps, locators, the screw and washer openings, window centers and rib edges. No slicer warnings or support paths. The longest servo bridge move was 20.63 mm. Run `py -B design/roller-k35/check35.py` to check retained evidence or `py -B design/roller-k35/audit35.py` to repeat the offline slice in temporary storage.

**Unpowered fit only.** The apertures expose rotating parts. The sparse ribs can snag, crack or flex. The one-wall parts have no load rating. Strength, creep, noise and stopping remain untested. Guard the openings and wheels and use independent support before any separately approved [powered bench test](../roller-k23/BENCH.md#fixture-and-first-control-checks). No floor driving, rider load or child use is cleared.
