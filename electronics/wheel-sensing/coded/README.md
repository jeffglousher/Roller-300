# Roller 300 · One optical reader per wheel

**Selected engineering draft.** Use the recessed K23 wheel with unequal black and white sectors, one fixed SEN0017 V5 per side and the three-pin R10 hub. The same wheel fits either side. The earlier equal-width prints will not work with this decoder. All evidence here is offline. There is no hardware test, deployment or fabrication release.

[Timing and direction](review.html) · [Wheel in Limo CAD](wheel/Track.limo) · [Reopened inboard view](wheel/inboard.png) · [Axial view](wheel/axial.png) · [Sliced wheel](wheel-top.png) · [Checks](verification.json)

[Independent review and changes](review/README.md) · [Compare both decoders](review/comparison.html) · [One-command checker](measure.cmd)

## Start with the test piece

1. Confirm the sensor reads the white filament high and the black filament low at the same height. Slide the [test piece](K23-coupon-coded.3mf) past the sensor from a matte dark lead-in to a dark exit. The first white mark reaches the cut edge, so support the lead-in flush with the track. Use the planned 13.4 mm gap, then recheck near 10.4 and 16.4 mm, at ±1 mm radial offset and with the robot lighting on and off.
2. Expect four clean white pulses. Those are eight edges and **seven timed intervals**. In one sweep direction their angular spans are 4.5°, 11°, 7°, 7°, 4.5°, 4.5°, 11°. The trailing dark area has no final transition. A hand sweep checks count and contrast only. For timing, use independently measured motion. At a constant 60 rpm the three nominal durations are 12.5, 19.44 and 30.56 ms.
3. After contrast and clearance checks, try the wheel on a free spindle. For a one-turn trace record at least 49 edges from a starting boundary to the same boundary one turn later. Confirm the expected direction on each side. Verify 240 rising and 240 falling transitions in ten rotations, then test pauses, coasting, reversals, interference and load. Keep the drive disconnected for manual checks.

## Replay an offline capture

Run these commands in this folder with Rust and Python available. The first uses the included [synthetic CSV](review/demo.csv). The others illustrate your own captured filenames. No printer or GPIO access is involved. The Windows launcher uses the local project Python if present and falls back to Python on PATH. The [portable launcher](measure.py) takes the same arguments.

```powershell
.\measure.cmd
.\measure.cmd sample.csv R coupon
.\measure.cmd left.csv L forward
.\measure.cmd right.csv R reverse
.\measure.cmd left.csv L trace
```

The wheel check expects one smooth, continuous sweep and the physical direction you observed. It reports the number of edges, turns, acquisition time in intervals, RPM and timing range or the first failed row. Coupon mode checks count, polarity and order only. Trace mode outputs all states for that side, including pauses, holds and resets. The capture service is still to be built.

Use `ns,side,event,seq` with monotonic nanoseconds, L or R, the color **entered** and an unsigned per-line sequence number. Time both polarities. The first observed edge anchors the clock. Never use a delayed GPIO reread as an event level. The [example turn](review/demo.csv) should acquire after eight intervals at 54° on the right and finish at 30 rpm. Use trace mode for these control rows with an empty fourth field.

| Event | Meaning |
|---|---|
| white / black | Timestamped edge. The fourth field is required. |
| poll | Read the state after draining earlier events in timestamp order. |
| hold | Suspend reporting throughout an anticipated direction change. |
| reset | Discard prior events, release a hold and acquire a new segment. |

## What the estimates mean

- One color at rest cannot identify an angle. A direction hint can appear after four intervals. A unique RPM and position estimate takes **five to eight** full intervals on the tested steady traces. The diagnostic `direction_hint` can be wrong during acquisition. The `direction` column stays empty until tracking. From an arbitrary starting point the largest nominal wait for position across all ideal starts was 71.5°, or about 154 mm of rolling distance. At 30 rpm that is 397 ms. At 5 rpm it is 2.38 s. Acceleration, dropped events or an ambiguous signal can lengthen the wait indefinitely.
- Tracking gives 48 unequal steps per turn. The nominal Ø246 tread travels 9.7, 15.0 or 23.6 mm per step. `angle_deg` is the last measured boundary, relative to printed zero, increasing with vehicle-forward movement. `travel_deg` accumulates only within one uninterrupted segment. Use differences only while `start_ns` stays the same. Measure the loaded circumference separately. Wheel slip remains invisible.
- `projected_deg` is an optional estimate between edges. It disappears when the next crossing is due. It cannot advance measured travel. Silence clears the speed by 1.25 predicted intervals, capped at 480 ms. A quiet input can mean stopped, very slow, disconnected or obscured.
- Use `hold` for the entire known reversal and `reset` only when the transition has ended. A command by itself cannot establish when the wheel reversed. If no other evidence is available, treat the estimate as uncertain. Reversing without warning can still give a temporarily incorrect angle or direction. A short docking correction can end before the reader acquires position.
- No live controller changes. Keep drive authority and protection with Pixracer. The [Rev G guard](../../power/rev-g/guard.py) expects 24 pulses, commands of at least 15 rpm and independent freshness and motion checks. Do not use all 48 crossings as rising pulses or inferred motion as a safety input.

## Print and fit

| Editable two-material project | PETG with purge | Slicer time | Changeovers |
|---|---:|---:|---:|
| [Four-mark test piece](K23-coupon-coded.3mf) · [CAD](coupon/Trial.limo) | 8.22 g | 29 min 36 s | 4 |
| [Full coded wheel](K23-wheel-coded.3mf) | 214.22 g | 6 h 09 min 40 s | 4 |

The [printed sequence](pattern.txt) starts white at local +X. Read it in increasing polar angle toward −Z around the axle at X0, Z123 mm. Even sectors are white. Codes 0, 1 and 2 mean 4.5°, 7° and 11°. Each appears 16 times. Each color covers 180°. On the R97 mm track the three arc lengths are 7.62, 11.85 and 18.62 mm. The shortest mark and the shortest gap must both be optically distinguishable. The test piece contains the first eight sectors, with all widths in each color.

Keep the [original single-reader mount](../recessed/mount.json) on the fixed chassis. Optical axes face outboard along ±Y from X65, Y ±114.1, Z195 mm. The 8 mm track is 19.1 mm inside the wheel lip. Nominal face gap is 13.4 mm. Screening allowances are ±1 mm radial and ±3 mm axial. The coded mesh has at least 5.9 mm modeled clearance to all 26 gauges over a full sweep and straight withdrawal. The smallest lead clearance to installed parts is 1.288 mm. The [original alignment notes](../recessed/README.md#alignment-and-service) cover the bracket corridors and cable lengths. Retention clips, runout, actual spot size, cable bends and service access need physical confirmation.

Use the two opaque PETG materials registered together, outboard face down, 0.4 mm nozzle and 0.20 mm layers. The [test piece](coupon-slice.json) and [wheel](wheel-slice.json) both sliced without warnings or supports. Four white layers occupy layers 61–64. The layer 64 color checks matched all 120 sample locations on the test piece and 720 on the full wheel. These are path checks. Infrared reflectance and adhesion remain unknown. Verify the file suffix **-coded.3mf** because the slicer inherits the recessed project title.

## R10 connections

Use the existing [56-placement R10 board](../../installed-s05/hub-r10/Hub.kicad_pcb) and [pin export](../../installed-s05/hub-r10/pins.csv). One preterminated lead on each side. No Y harness, B channel or extra carrier parts. BCM22 and BCM5 remain available for future audio enables. The R11 dual-reader change is archived.

| Side | Hub socket | Series resistor | Pi header | BCM |
|---|---|---|---|---|
| Left, +Y | J5 | R18, 1 kΩ | 18 | 24 |
| Right, −Y | J6 | R19, 1 kΩ | 16 | 23 |

Each hub JST SH has pin 1 ground → reader 3, pin 2 Pi 3.3 V → reader 2, pin 3 signal → reader 1. Reserve 20 mA for the two readers per the [electrical plan](../README.md#one-reader-and-one-harness-per-side). Check numbering, continuity, logic level, polarity, disconnected state and servo interference. Keep these inputs at 3.3 V. The identically numbered Rev G sockets are servo power outputs.

## Verify

Run `python -B verify.py` with the project Python dependencies and rustc. The [checks](verification.json) cover the saved native and print hashes, radial faces, R10 pads, swept limits, reconstructed 3MF contents, Rust tests, CSV handling and comparison with the preserved original. The test executables use temporary storage. No measurements from real sensors are present.

[Wheel generator](make.py) · [Offline slicing](coded_plates.py) · [Path sampling](coded_paths.py) · [Native captures](wheel/captures.json) · [Validator](verify.py). Roller electronics owns this draft within the shared 26 MiB wheel-sensing budget until superseded and unreferenced.
