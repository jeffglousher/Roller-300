# K26 · Unpowered twin-drive roller

Press **Ctrl+O** in Bambu Studio and open the [two-plate PETG project](plates/Roller-K26-Prepare.3mf) or the [four-part TPU project](../roller-k24/flex/K24-flex.3mf). Choose **Open as project** if prompted. Use **Prepare** to adjust objects and settings, then slice the plate again and inspect **Preview**. If the job opens in Preview only, check the filename. Files ending in `.gcode.3mf` are the sliced jobs.

![K26 assembled drive frame on its two bare wheels](review/pair.png)

[Parts and CAD sources](../README.md) · [Native assembly](review/Roller-300-K26.limo) · [Wheel history](wheel/Bare-128.limo) · [STEP](wheel/bare-128.step) · [STL](wheel/bare-128.stl) · [Access view](review/outward.png) · [Level view](review/level.png)

## Print record

On 2026-12-30 the X2D reported **finished** for `Roller-TPU-4.gcode_Roller K24-flex` at 100%, layer 132 of 132, with the print error indicator off. The submitted [TPU job](Roller-TPU-4.gcode.3mf) matches the K24 toolpath byte for byte (G-code SHA-256 `1a00c9c5ea9b57d12f79501fc4af562fde1df7378f921ccf11caa34c29014c6b`). The 6.22 g figure is a slicer estimate. Inspect both liners and both cushions after cooling. No physical fit result is recorded. At that checkpoint both PETG plates were staged and unsent, pending bed cleanup and PETG slot verification.

## Print order

| Run once | Editable single plate | Contents | Estimated grams | Time | Filament cost |
|---|---|---|---:|---:|---:|
| First | [TPU for AMS](../roller-k24/flex/K24-flex.3mf) | Two servo cushions and two wheel liners | 6.22 | 0:33:22 | $0.22 |
| PETG 01 | [Frame and drives](plates/01-Frame-and-drives.3mf) | One production frame, two lids, two adapters, two hubs, two spacers, two nuts, two pins and one fork | 177.16 | 6:49:14 | $2.48 |
| PETG 02 | [Bare wheels](plates/02-Bare-wheels.3mf) | Two identical Ø128 wheels with integral sockets | 55.79 | 1:42:48 | $0.78 |

The two PETG rows are the two plates in the main project. Print each once, clearing the bed between runs. The standalone files repeat the layouts for convenience. **PETG total 232.95 g and 8:32:02**, about $3.26 at the saved rate. With the inserts, 239.18 g and 9:05:24. Times exclude cooling, clearing and rejects. The wheel liners stay inside the drive. There is no rubber tread, separate rim, dummy bearing, test journal, extra center coupon, practice pin, battery or tray.

- X2D with 0.4 mm standard nozzle and textured PEI. Confirm the actual filament assignment. The four inserts use the K24 two-wall by-object process at 35 °C. Keep them on their own job. The submitted TPU package `Roller-TPU-4.gcode.3mf` contains the same G-code as the checked K24 slice. The print job name starts with Roller-TPU-4. Do not print it again if already received.
- PETG Basic uses 0.20 mm layers, one wall, 5% gyroid, five top and three bottom layers at 70 °C. Both plates use **by layer**. The 2 mm outer frame brim and 2.5 mm hub brims are intentional. No supports or prime tower. Each servo adapter sits inside the spacer opening on the plate. Separate them after cooling. Keep the lids roof down and wheels outboard face down.
- These are low-material fit pieces. Inspect for twist, sag, missing wall sections, poor bridges, crushed lands, damaged threads and whitening before assembly. The most exposed measured bridge intervals in the path screen were 27.06 mm on plate 1 and 21.03 mm on plate 2. These are intervals between prior-layer centerline crossings or endpoints, not measured unsupported spans. Adhesion and physical strength remain unknown.

## Hardware and fit

Use four real 6907-2RS bearings (35 × 55 × 10 mm), two INJS035-360 continuous servos with their matching center screws, twelve M4 × 20 socket caps, twelve flat washers, twelve plain M4 nuts and measured rigid shims as required. No metal horn, axle bolt or belt. Keep both servos disconnected. Use the [inspection sheet](fit.csv). The bare wheels are for resting the unloaded mechanism on a bench. Do not sit on it, carry a passenger, power it or test it as a ride-on vehicle.

1. Verify each adapter on its actual spline by hand. The two Ø5.90 smooth spline references overlap the Ø5.70 pilots by 0.10 mm radially. The real teeth, screws and clamping depth still need checking. Never pull the adapter onto the spline with its screw. Check each bearing on the Ø34.90 printed journal. Stop for tightness, shaving, cracks or play.
2. Start with one side. Slide bearing A to the inboard shoulder, the single 21 mm spacer next, then bearing B. Apply seating force only to inner rings. The centers are 31 mm apart. Keep the seals clear of the contact lands. Seat the small TPU cushion in the hub and the large liner in the wheel. Check for bulging.
3. Fit the wheel straight onto the hub, seat the printed nut by hand and check port alignment at the seat. Do not force a turn or back off to pass the pin. Fit the fresh flat pin and check both catches. Mark the hub, nut and wheel. Stop for a missed port or failed latch.
4. Support the assembly with the lid off. Trial the stack without the servo first. Center and lower the lid vertically, starting at least 12 mm above the seats. Align before lowering. The new disc occupies the space outside the lid, so avoid any lateral approach with the wheel fitted. Hold each side nut until engaged. Fit four bearing screws with washers evenly across diagonals. Check free movement, then remove the lid and lift the supported stack.
5. Couple the disconnected servo and stack, lower together with the lead clear, shim to measured fit and close the lid vertically. Start the four bearing screws, then both servo clamps. Stop for crushing, changed drag or pinched wiring. Repeat with the first drive installed. Expect 41.30 − (10 + 21 + 10) = 0.30 mm total pocket travel before real variation. Check both directions, no preload or rattle, no more than 0.30 mm total. Measure bearing internal play separately. Require at least 0.15 mm running gap through endplay.
6. **Reverse service.** Support the wheel independently. Pinch both catches with the fork and pull the pin by its head with 52 mm clear. Remove the nut and withdraw the wheel axially at least 24 mm, catching the liner. Once the wheel is off, undo the two servo clamps and four bearing screws while catching the nuts. Lift the lid vertically, then lift the drive. Replace disturbed pins. If removing a unit with its wheel still attached, remove the lid first. Keep the opposite drive in place and repeat the checks on each side.

## Geometry and limits

The bare wheel adds a 10.30 mm wide disc with six Ø26 windows on a Ø88 circle to the K24 center. The 7 mm outer ring runs directly on the bench. The original drive bore and shoulder stay intact. All added volume lies at least 129.95 mm from the midplane. The lid and frame finish at 127.50 mm. The nominal disc face at 130 mm leaves 2.50 mm. Vertical driver envelopes clear on both sides.

The axle sits 41 mm above the lowest fixed point with the frame level. The previous Ø50 center left the frame 16 mm below it. A 64 mm radius gives 23 mm nominal level clearance. The most distant fixed bounding-box corner lies 58.34 mm from the axle. At any pitch about that axis, the nominal rigid margin is at least 5.66 mm, before print error, runout, flex or loose wires. The two wheels do not guarantee the frame stays upright. Hold the assembly and check tip clearance before setting it down. No traction or load claim.

The nominal outside width remains 295.8 mm at the hub and nut. Allow 4.2 mm total for outward errors, including pocket travel, play, frame and print tolerances, runout and measurement uncertainty. Charging 0.30 mm pocket travel on each side leaves 3.6 mm combined for the remaining effects. Count each effect once. Measure across both sides at the worst outward positions over a revolution and reject above 300 mm. Check the future full wheels separately.

## Verification

- The [native reopen](review/reopen.json) retained 54 features, 43 views including the original 40, zero replay errors and an unchanged source. Views 41–43 show the assembly, level chassis and exploded access. The [pair scan](review/scan.json) screened all 666 pairs, intersected 102 close pairs and checked 37 positive controls. Only the two known servo proxy overlaps remain.
- The [service study](service.json) retains two blocked vertical paths with the lids installed. The [order check](order.json) confirmed actual interference at 14 mm of lift on each side. Both checks together include 67 operations and 31 controls. The approved bench order uses open saddles for vertical installation and straight outward travel for wheel removal. Continuous rigid envelopes cover the additional geometry. The [K24 centered lid proof](../roller-k24/closure.json) applies to the unchanged inner geometry. The extra material stays clear of a centered lid at all heights. This does not validate snap deformation or real hand access.
- The [Bambu audit](slicing.json) verifies both editable plates and their offline slice, physical part count, source placement within 0.0001 mm, no warnings, thread progression, locator paths, pin slots and 51 full-rim layers with all six holes on each wheel. Run `py -B check26.py` and `py -B audit26.py` here to check retained results. Generation scripts require fresh destinations.
- Physical fit, grip, impact strength, loaded fastener retention, creep, fatigue, quietness, braking and child use remain open. The one-wall parts are expendable. The next gate is a cooled dimensional check and unpowered fit. No electronics changes belong to K26.
