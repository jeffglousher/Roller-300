# Roller K25 · One PETG plate for both drives

> This study uses wheel centers. For wheels that support the unloaded frame, use [K26](../roller-k26/README.md).

**Disconnected bench fit only.** The full frame and both drives use the [K24 assembly](../roller-k24/README.md) unchanged. One thin wall trades stiffness and durability for a low-cost fit check. Keep the servos disconnected. Do not run or load this build. No printer submission or physical result.

## Open in Bambu Studio

Open the [editable PETG project](twin/K25-Twin-PETG.3mf) as a project. Keep the arrangement and **by layer** sequence. [Inspect the saved slice](twin/K25-Twin-PETG.gcode.3mf) for the same layout. These two files represent the same job. Check the X2D 0.4 mm nozzle, textured PEI sheet and loaded material. Slice again after any edits and check warnings, first layer and clearances.

![Bambu Studio view of the shared frame, lids, drive parts and pin fork](twin/top.png)

| Run once | What it makes | Slicer mass | Time | Filament cost |
|---|---|---:|---:|---:|
| [K25 PETG Basic](twin/K25-Twin-PETG.3mf) | Full chassis, two lids, two wheel centers, two threaded hubs, two nuts, two pins, two spacers, two servo adapters, one release fork | 187.47 g | 7:10:05 | $2.62 |
| [K24 TPU for AMS](../roller-k24/flex/K24-flex.3mf) if needed | Two cushions and two liners | 6.22 g | 0:33:22 | $0.22 |
| Both | 19 installed parts and one tool | 193.69 g | 7:43:27 | $2.84 |

Already have two matching cushions and two liners in good condition? Reuse them and print just the PETG. There are no bearing examples. Each adapter sits loose inside a spacer on the plate with a calculated 3.64 mm radial gap. Separate them after cooling. The adapters go on the servo splines. The spacers sit between the bearings.

- PETG uses 0.20 mm layers, **one wall loop and 5% gyroid**, five top and three bottom layers, no supports or prime tower, 70 °C bed. Only the frame and tall hubs have outer brims, 2 and 2.5 mm respectively. Small features can still have solid fill. The lids print roof down.
- The four TPU inserts retain their own 35 °C, two-wall, by-object process with 35% gyroid for cushions and 45% for liners. The [two-material control](bed.json) changed filament once but commanded 70 °C throughout, despite the TPU profile requesting 35 °C. Clear and cool the sheet between jobs.
- Bambu [rejected by-object printing](twin/sequential.json) on the full PETG plate with object conflicts. Keep by-layer mode. The minimum rectangular plate margin from Bambu's first-layer bounds is 3.71 mm. Do not auto-arrange, enlarge brims or substitute another profile without rechecking.
- Compared with K24's full seven runs, the pair of jobs saves **241.80 g (55.5%) and 10 h 42 min 47 s** at the saved estimates. This includes skipping the journal gauge, locator samples and two practice pins. Time excludes plate handling. Cost excludes rejects and hardware.

## Fit order and stop conditions

Bring **four real 6907-2RS bearings** (35 × 55 × 10 mm), two continuous INJS035-360 servos with their original center screws, twelve M4 × 20 socket heads with twelve flat washers and twelve plain nuts, and shim stock as measured. Check actual quantities. No belt, metal horn or long axle bolt. The Ø50 wheel centers only test the joint.

1. Cool flat. Trim brims, check both hubs and nuts for incomplete turns, and look for sag, splits, curled corners and closed passages. Pay special attention to frame layer 65, lid layer 13, hub layer 329, pin layer 12 and the screw seats. Reject a damaged part. A single perimeter can buckle or split before a fit error becomes obvious.
2. Trial each adapter by hand on its disconnected servo. The smooth Ø5.90 proxy intersects the Ø5.70 pilot by 0.10 mm radially. Real teeth and center screws are still unverified. Never use the screw to pull the adapter on. Check each real bearing against its intended Ø34.90 journal. Stop for drag, shaving, cracking or a loose fit. Try the lid locators and nut pockets before assembly.
3. Follow [K24 assembly steps 3–9](../roller-k24/PRINT.md#fit-one-side-then-repeat-in-the-same-frame) with the actual parts. Skip its gauge and practice-pin steps. Seat bearing A, the single 21 mm spacer and bearing B. Install cushion, liner, wheel center and nut by hand. Never force the printed thread or back off the nut for pin alignment. Only two pins are included. Check the slot and catches before use and replace removed or whitened pins. Stop if the tool or catch flexes without releasing.
4. Fit the stack without the servo first, then with the disconnected servo. Repeat with the first side still installed. Hold each nut until engaged. Seat fasteners gently and stop for crushing, drag, bowing or lid lift. Check service access, pocket travel (0–0.30 mm without preload), running gap (at least 0.15 mm through endplay), actual runout and overall width (295.8 nominal, 300 mm maximum). Record in a copy of [the fit sheet](../roller-k24/checks.csv). This light shell can distort the readings. Repeat with the intended wall schedule before relying on them.

## Evidence

The [verification register](verified.json) binds the K24 sources, print transforms, paired project files, slicer, costs, controls and [path inspection](twin/paths.json). All 16 instances agree with their STL and saved slice within 0.0001 mm per coordinate. The slice has 452 layers and 2,298 object-layer groups, no warnings, supports, inner walls or tower. The audit covers both pin slots on all 16 layers, four frame pads and matching lid pockets, twelve washer-seat paths, and helical progression on hub layers 369–410 and nut layers 46–81. The angular profile repeats every 16 layers, consistent with 3.2 mm pitch. This is a path screen. Check printed threads, clocking and engagement by hand.

Largest intervals on straight bridge moves between previous-layer extrusion centerline crossings or endpoints are 26.94 mm on the frame, 27.06 mm on a lid and 26.08 mm on a hub. These are risk indicators. They ignore bead width, collinear contact and physical sag. Long bridges, sparse backing behind clamps, seam integrity, pin flex and thread wear remain open.

| Infill comparison with one wall | PETG | Largest interval | Decision |
|---|---:|---:|---|
| Gyroid 5% | 187.47 g | 27.06 mm | Selected for a light fit check |
| [Gyroid 8%](gyroid-8.json) | 210.83 g | 24.56 mm | Shorter frame spans, still a long lid interval, 67 more minutes |
| [Support cubic 5%](supportcubic-5.json) | 175.03 g | 33.71 mm | Larger intervals |
| [Zig-zag 5%](zig-zag-5.json) | 190.29 g | 82.73 mm | Long frame interval |
| [Grid 6%](grid-6.json) | 203.53 g | 82.72 mm | Long frame interval |

The lightning trial failed the path screen. Two invalid pattern strings were silently replaced with cubic. All three are excluded. The earlier [rejected layout](rejected/plate/slice.json) used rotated bounding-box centers for the lids and produced a G-code conflict. Its generator and project are archived under rejected with inactive extensions. Its sequential receipt records the original path. The corrected generator uses the lid datum.

From this directory run `py -B check25.py` and `py -B test_check25.py`. The latter tests omitted and substituted parts, bed mismatch, hidden infill overrides, a blocked split pin and a stalled helix. Use `py -B ../roller-k24/check24.py` and `py -B ../roller-k24/flex24.py` for parent verification. No reslicing is required. Keep the original evidence. The build and record flags are for fresh output directories only.

Next evidence needed is the cooled physical fit of the two drives. Strength, creep, fatigue, powered start and stop, tire clearance, noise and child use remain unqualified. Electronics and native CAD have not changed.
