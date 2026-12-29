# Roller K10 · Four AMS colors on two X2D plates

**29 December 2026 · Sliced offline for a disconnected bench mock-up.** No print was submitted, scheduled or started. The seven K10 parts retain their original orientation and geometry. The two extra rings are static models of the bearing envelopes. There is no complete wheel, frame, motor, metal hardware or powered test in this set.

[Open the plate map](plate-map.html) · [PETG slice](plates/01-K10-PETG.gcode.3mf) · [TPU slice](plates/02-K10-TPU.gcode.3mf) · [Editable PETG](plates/01-K10-PETG.3mf) · [Editable TPU](plates/02-K10-TPU.3mf) · [Verification](plates/verification.json)

## Choose one version per plate

Each pair contains the same parts. The .gcode.3mf files include Bambu Studio's saved toolpaths. Use the plain .3mf projects for edits or a fresh slice. Keep the saved placement and object order. Check the physical AMS assignments in Studio before any later print. The slots below were observed read-only on 29 December. A project filament index alone does not bind an AMS tray.

| Plate | Material and AMS slot | Sequential order | Filament | Time |
|---|---|---|---:|---:|
| 01 | 3 · PETG Translucent | 1–2 · Inboard and outboard dummy rings | 30.71 g | |
| 01 | 2 · Yellow PETG Basic | 3–5 · Pin, single inner spacer, wheel center | 15.56 g | |
| 01 | 1 · Black PETG Basic | 6–8 · Push fork, nut, tall hub coupon | 32.17 g | |
| **01 total** | **70 °C** | **Two color changes** | **78.43 g** | **3 h 48 min 13 s** |
| 02 | 4 · Blue TPU for AMS | Drive liner alone at 35 °C. Map its only logical filament to physical slot 4. | 1.61 g | 11 min 14 s |
| **Total** | | **9 pieces** | **80.04 g** | **3 h 59 min 27 s** |

Bambu Studio 02.09.02.62, X2D 0.4 mm, main nozzle, textured PEI, 0.20 mm layers, four walls, five top and three bottom layers, 15% gyroid. Supports and prime tower are off. There is a 3 mm outer brim except on the flat split pin and fork. Keep the actual bed type and nozzle matched. Recheck clearances and temperatures after any changes.

The slicer totals include about 0.70 g of brim and 0.90 g beyond main extrusion. Two 360 mm³ flushes were selected for the light-to-dark transitions. Each emitted 149.671 mm of nominal 1.75 mm filament. These numbers are estimates. Startup and calibration waste, switching jobs, cooling, electricity, losses and actual spool pricing may change the cost or elapsed time. At the installed profile prices of $13.99/kg Basic, $15.99/kg Translucent and $34.99/kg TPU, filament costs about **$1.21** across both jobs. All totals use unrounded values. The dummy pair accounts for about $0.49 of that total.

## Why split the jobs

[Two offline controls](controls.json) record the failed alternatives. Studio refused the initial nine-object layout with object conflict error −63. A widely separated TPU-first and translucent PETG pair sliced without an error, but the generated bed commands stayed at 70 °C through both objects. The loaded TPU preset specifies 35 °C. The selected layouts use only their respective 70 °C and 35 °C setpoints before shutdown. Let the bed cool, remove the finished pieces and clear the plate between jobs. The single PETG plate trades the earlier opportunity to reject the pin before spending material on the hub for one uninterrupted eight-object job.

## Inspect on the bench

1. Let the parts cool and remove brims. Look for sag across the nut and hub ports at object-local layers 30 and 300, wheel socket bridges on 45 and 47 and any fused split or missing pin perimeter. Check yellow against black for pigment carryover. The pin prints on its broad face. Inspect both legs before inserting it in the loose nut. Squeeze with the fork, push until the catches enter, then withdraw by the head. Stop at binding, cracks, whitening or permanent deformation.
2. The [native rings](rings/rings.limo) reproduce the nominal 35 mm bore, 62 mm outside diameter and 14 mm width at the two K10 stations. The pale swatch represents the clear spool. Expect visible walls and infill. These are one-piece, non-rolling samples for order and spacing only. Measure the cooled openings before sliding them onto the 34.90 mm journal. The nominal diametral gap is only 0.10 mm. Never force a tight ring or draw it on with the nut.
3. From the hub shoulder outward, fit dummy A, the single 7 mm yellow inner spacer, dummy B, the yellow center with its blue liner, then the black threaded nut. Check port alignment and fit the yellow pin only if both tips can emerge. Use the fork to release and remove the stack in reverse. A jam or a pass with printed rings cannot establish bearing fit. Repeat with two real 6007-2RS bearings before assessing bearing fit, seal clearance, retention, endplay or free rotation. Keep this test unpowered. Record actual results separately. Full [K10 instructions](../roller-k10/README.md) and [measurement sheet](../roller-k10/receiving.csv) are in the checkout. Follow the color legend above for these plates.

## Verification and custody

The sliced models were compared triangle by triangle with the arranged projects. Maximum coordinate change was below 0.000008 mm. Both jobs report zero slice warnings, zero support paths and no out-of-bed flag. The PETG first-layer footprint including brims has about 3.26 mm minimum edge margin. The 61.9 mm CAD hub prints last. Layer quantization puts its final path at 61.8 mm. Printed dimensions remain to be measured. All 692 PETG layers and 28 TPU layers were checked for sequence and layer heights. The split stays open between deposited centerlines on all 16 pin layers. Bridges, overhangs and floating vertical shell features still require inspection. No color, clarity, strength, flex life, load or child-use claim follows from slicing.

From this directory, run `py -B audit.py plates` against the delivered outputs and `py -B test_ams.py` for six rejection tests. To reproduce in a new folder, run `py -B arrange.py replay` followed by `py -B audit.py replay` with the same local slicer installation. The source K10 checks and 13 rejection tests passed again. The original K10 study, electronics and shared runtimes remain untouched. Roller mechanical retains this separate study under 64 MiB until the review package is superseded and no longer referenced. The next gate is a user-initiated disconnected print and measurement. No CAD or slicing job is left running.
