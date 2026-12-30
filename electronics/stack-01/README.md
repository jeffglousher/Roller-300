# Roller 300 · S02 integrated fit study

**30 December 2026 · Unpowered engineering review. Hold fabrication, printing and operation.** Use [S02 in Limo CAD](S02.limo) and the [interactive native views](review.html). The mechanical team owns K21. Electronics owns the arm interface, hub, power board and vehicle cables. The older [S01 K20 trial](S01.limo) remains as a dependency of the mechanical fixture study. Its frame, shoe and single tie are superseded.

[Loaded](loaded.png) · [Battery and drive](cradle.png) · [Withdrawal](withdraw.png) · [Open hub](brain.png) · [Arm seats](arms.png) · [Mounts](hardware.png) · [Side](section.png) · [Placement data](joint.json) · [Clearances](delta.json)

## Assembly

World coordinates are in mm. X points forward, Y toward the left wheel, Z up. The axle is X0 Z123. Wheel and drive datums are unchanged. This study uses the K20/K21 direct-drive trial, separate from S31. Keep the battery on its side at X −128…19, Y ±25, Z36…80. Its estimated center is 65 below the axle. The charging face sits 5 behind the tire tangent at level. The A1903 box is vertical on the wall, X −151…−128. Two stops bear against the cradle bumpers. The pack carries no frame load. This contact set has zero designed compliance. The pack, charge contacts, connector offsets, wall orientation and seating force still need physical qualification.

The shared [frame](../../design/roller-k21/core/frame.step) has a flat floor at Z82 and a shelf below the old lead slot. The [cradle](../../design/roller-k21/lower/cradle.step) carries the [shoe](../../design/roller-k21/lower/shoe.step) on two rear runners. This avoids the earlier continuous 54 mm unsupported bridge. The two independent arms let the shoe slide out with the hub and power card seated. S02 uses the mechanical team's corrected STEP files directly. No extra holes were cut in those imports.

| Hardware | Interface and placement | Trial fasteners |
|---|---|---|
| Frame to cradle | X ±11, Y ±49. Washer seat Z71, nut pocket bottom Z86. | 4 × M4×20, 0.8 washer, side nut |
| Shoe to cradle | X −111 and −31, Y ±35.5. Bands at X −96 and −54. | 4 × M4×12, washer over shoe, nut underneath |
| [Left arm with G mount](Port-G.step) and [right arm](Starboard.step) | Four shared Ø4.5 holes X ±11, Y ±34. Foot Z34…40. | 4 × M4×16 from below with 0.8 washers, nuts above |
| R09 sole to arms | X45.812 and 95.812, Y ±38. Top Z115.2. | 4 × M3×16 with nuts. Fit before enclosing the hub. |
| E04 Rev G to left arm | X69 and 117, Z62 and 140. Board back Y62, populated side toward +Y. | 4 × M3×16 with nuts. Preassemble before fitting the arm. |

The hardware in the mechanical STEP fixtures is a clearance model. The arm screw and nut cylinders are nominal. Check actual head, nut corner, washer and socket dimensions, thread grip, pull-through and access. Use the arm and cradle subassembly off the frame to fit the upper foot nuts. The arms have one closed mesh and one STEP solid each. Their print orientation, root stiffness, overhangs and guards remain open. No fastener list here is a purchasing release.

## Service and fit

For the modeled removal, separate the robot from the dock, isolate power, release the pack-side USB-C connector toward +X and park the lead clear. Support the pack. Remove all four shoe fixings and pull the strapped shoe straight back 170 mm. View 05 shows the final offset with selected drive parts hidden. The test covers the entire straight travel using enveloping solids. The shoe runs on the cradle by design.

| Native check | Smallest relevant distance |
|---|---|
| Pack to frame / cradle / arms | 2 / 2 / 3 mm |
| Swept pack and shoe tongue to frame | 2 mm |
| Rear shoe wings to arms, straps to cradle | 6 / 2.1 mm |
| C1 release volume X19…75, Y ±21, Z41…75 | 7 mm to frame and cradle, **1 mm above shoe lip** |
| Ø9 post driver to well, side nut entry to slot | 0.7 / 0.1 mm nominal. Check print tolerance and real tools. |
| Sprung clearance to level floor | 25.2 mm at the arm screw heads. At ±10° the conservative lower bound is 7.4 mm. |

The native geometry test includes intentional contacts at zero distance. It assumes an unplugged, displaced PD cable during removal. It omits soft strain relief, the hand, buckle thickness, real radii, pack dimensional variance, wheel flex and frame deflection. A physical trial should first confirm a free slide, retention under braking, plug release and a clear service path. Check wheel, switch and cable guards, downward camera field, thermal view, lighting and ventilation before enclosing anything.

## Wiring boundary

The [Rev G export](G.step) comes from the [populated KiCad layout](../power/rev-g/Power.kicad_pcb). The [R09 harness](../hub-r09/harness/check.json) includes internal board, sensor and enclosure models. The Pi supplies Wi-Fi. The displayed controller is the Pro. The original body is hidden. Its isolators, leads and I/O need a separate physical check. Robot Studio and command-loss behavior are outside this CAD check.

| Route in [world coordinates](joint.json) | External chord sum | Boundary |
|---|---:|---|
| Purple PD | 208 mm | A110B C1 to J2. Specify an appropriate e-marked cable only after measuring both ends. |
| Gold Pi | 257 mm | J3 power-only USB-A to the Pi rear feed opening. Include the internal run, voltage drop and USB camera load. |
| Green FC | 198 mm | J1 GH6 power and analog sensing to rear opening, then Pixracer POWER. |
| Blue PWM1 / PWM2 / RUN | 123 / 135 / 92 mm | J7 / J8 / J10 to the hub side opening. RUN requires a qualified separate output. |
| Red J4 and gray J5 / J6 | Exposed plug gauges | Latching cutoff and two stock servo leads. Switch package, routes, final exits and slack are open. |
| J9 | Hidden service gauge | Bench fixture only. See [power board notes](../power/rev-g/README.md). |

These are polylines between boot ends and case boundaries. They exclude inside lengths, bend radius, slack and latch travel. Do not order cables from this table. Use the [R09 wiring specification](../hub-r09/cables.md). No change to either circuit or the factory soldering requirement. Keep the [electrical holds](../stack-audit/README.md#power-and-battery) for the pack's 14 V / 5 A contract, input protection, loaded Pi voltage, stalled servos, independent cutoff, resets and programming.

## Balance and docking

[Computed sensitivity](joint-static.json) uses sliced K21 estimates of 171.89 g for the frame, 92.26 g for the cradle and 24.46 g for the shoe. It uses solid centroids, a 510 g pack centered in its case, a 270.27 g hub and a 35 g power card. The 45–100% cases scale only the two unsliced arms against solid PETG at 1.28 g/cm³. The zero row omits all five supports to expose the original electronics-only estimate. These are sensitivity cases. Drive masses, fasteners, wiring, bodywork, traction and dock forces are omitted.

At the 70% arm case, the predicted rear face is **5.77 mm low**. An isolated [8 mm forward adjustment](trim-fit.json) with extended arm lands, extra holes at X53.812 and 103.812 and rerouted lead ends cleared 111 exact comparisons. The [same estimate](trim-static.json) puts the charge face **1.33 mm high**. The lens reaches X145.11 instead of 137.11. The move increases front exposure and changes the floor view. Keep the saved S02 datum until measured mass and balance justify moving the hub. The adjustment is a calculation and native fit test only. It is absent from both arm exports. A ±3° pitch alone shifts the rear face vertically by about 6.7 mm. Use alignment compliance and test repeated engagement before relying on a wall dock.

## Evidence and continuation

- [S01](assembly.json) combines R09, a temporary K20 derivative and the KiCad export. [380 exact tests](clearance.json) closed the first fit pass. Initial experiments identified a split support, a rib through the hub nuts and a Pi lead through the frame. The broad whole-assembly query timed out. Filtered per-pair native tests superseded it. The probe and trial files are historical diagnostics.
- The first K21 export snapped circles to X ±10, Y ±50 while the nut pockets remained at ±11, ±49. Independent screw gauges hit all four stations. Mechanical corrected the source with snapping disabled and added the arm holes. The [mechanical audit](../../design/roller-k21/centers.json) checked 52 native circles and 42 mesh rings. [Independent replay](axis.json) checks the saved profiles and selected station rings. The [mechanical slide study](../../design/roller-k21/slide.json) is complementary.
- S02 reopened with [1,550 features and 12 named views](joint-captures.json) and no feature errors. The 355 bodies include gauges, alternate hardware and hidden service items. The [delta test](delta.json) screened 9,378 installed and 8,163 access pairs, with 153 and 73 exact tests respectively. No positive overlap above 0.00001 mm³ in that set. Separated bounds excluded distant pairs. This is not an all-pairs product clearance certificate. Unchanged interfaces reuse the S01 check. Internal hub and drive contacts are separate. The [drive scan](../../design/roller-k21/scan.json) retains both known servo shaft proxy contacts. Confirm real spline engagement and retention. The trim experiment initially crossed leads, then passed with diagonal runs.
- Run `python -B verify.py` from here using the project Python with NumPy and the installed Limo environment. For a new revision, use a separate output directory. The sequence is export, kit, build, capture, axes, compare, capture with `--joint`, trim, balance and verify. Preserve the current S01 inputs for the mechanical team. The isolated desktop may need time to publish a new view. The capture helper resumes from hash-checked images.
- Next, obtain the loaded mass and connector dimensions, qualify the arm print and check a disconnected physical fit before selecting final trim. Electronics owns this folder with a 32 MiB retained budget until the team retires its references. No shared runtime, production CAD, supplier or hardware actions are part of this study.

