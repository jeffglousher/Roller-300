# Roller 300 · One optical reader per wheel

**Selected engineering draft.** Use the recessed K23 wheel with unequal black and white sectors, one fixed SEN0017 V5 per side and the three-pin R10 hub. The same wheel fits either side. The earlier equal-width prints will not work with this decoder. All evidence here is offline. There is no hardware test, deployment or fabrication release.

[Timing and direction](review.html) · [Wheel in Limo CAD](wheel/Track.limo) · [Reopened inboard view](wheel/inboard.png) · [Axial view](wheel/axial.png) · [Sliced wheel](wheel-top.png) · [Checks](verification.json)

## What can be measured

- At rest the reader sees just one color. Start on the first observed boundary. Ignore any partial interval before it. The direction hint needs four complete intervals, or five edges. A unique estimate of signed RPM and wheel angle needs five complete intervals, or six edges.
- Once tracking, every accepted crossing gives an angular position relative to the printed zero and signed travel since the first edge of that segment. One turn has 48 crossings of unequal spacing. Each step corresponds to about 9.7, 15.0 or 23.6 mm of travel at the nominal Ø246 tread. Apply a measured loaded circumference before using wheel turns for distance. Slip and contact deformation affect ground travel.
- A cold start can require up to 44.5° for direction and 51.5° for position, including a partial starting sector, at steady speed. That is about 96 and 111 mm respectively. At 30 rpm the ideal upper times are 247 and 286 ms. At 5 rpm they are 1.48 and 1.72 s. A short docking correction can end before acquisition. There is no absolute turn count after a gap or reset.
- Report stale or conflicting evidence as unknown. A single optical channel cannot guarantee the sign of motion under arbitrary speed changes. A fast reversal can mimic the previous sequence. Use this for coarse feedback only. Keep docking stops, stall protection and drive authority independent of inferred direction.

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

## Decoder and bench replay

The [Rust decoder](reader.rs) checks both directions at every possible starting color and index. For a candidate it divides each measured duration by the corresponding nominal angle. The largest time per degree may be at most 1.20 times the smallest. Matching windows have to agree on direction. After five intervals only a unique phase is accepted. Tracking checks the next expected sector and computes signed RPM over the latest five intervals. The sign convention assumes identical wheels turned over on opposite sides. Confirm it physically by rolling forward.

With ideal data, comparing same-color starting points across 96 possible phases and directions gives a minimum competing ratio of 1.556 for the four-interval direction and five-interval position decisions. That exceeds 1.20². This separates accepted templates under the assumed timing tolerance. A wheel whose actual speed changes outside that tolerance can still produce a different valid sequence.

Use one Reader per wheel. Provide both edges with a monotonic nanosecond timestamp, per-line sequence number and color just entered. Poll between edges. A sequence gap, repeated color, non-increasing time, interval below 7 ms, timeout or failed match discards the estimate. In tracking the timeout is 1.45 times the expected longest sector duration, capped at 480 ms. Silence alone cannot distinguish rest from a lost signal.

Call `invalidate(now_ns)` for the affected wheel when a reversal is requested. This discards old tracking and queued events through that time. Subsequent sign comes from the wheel even if it coasts. Travel restarts at the new anchor. Never sum the whole segment total on every sample. Keep successive differences only while `start_ns` is unchanged. Do not bridge missing segments.

[Offline CSV replay](replay.rs) reads `ns,side,event,seq` on stdin. Side is L or R. Events are white or black with an unsigned per-line sequence, or reset and poll with the last field empty. Blank output fields are unavailable estimates. Compile with `rustc --edition=2021 -O replay.rs -o <temporary-path>`. This example uses an increasing sequence on the right wheel at +30 rpm. The last valid edge should report 34° and the final reset should clear it.

```csv
ns,side,event,seq
0,R,white,1
25000000,R,black,2
86111111,R,white,3
125000000,R,black,4
163888889,R,white,5
188888889,R,black,6
190000000,R,reset,
```

The Pi GPIO service, Pixracer reporting and Robot Studio display remain unconnected. Leave the [Rev G guard](../../power/rev-g/guard.py) unchanged. It expects one pulse per mark, a minimum command of 15 rpm and separate freshness and motion checks. Uneven mark spacing needs qualification before use. Never pass all 48 transitions as 24 pulses or use a simulated 5 rpm result to lower the motion threshold.

## Verification and next test

Run `python -B verify.py` in this folder with the project Python dependencies and rustc. It checks the expected receipt, native and print hashes, radial faces and polarity, R10 pads and populated parts, swept limits, reconstituted 3MF contents, and compiles and tests the reader and CSV path in temporary storage. It leaves the original wheel, CAD and printer sessions untouched.

- [Seven Rust tests](trials.rs) cover 4,032 simulated turns over both sides and directions, all starting edges, seven speeds from 5–60 rpm, ±0.20° alternating width bias and up to 80 μs synthetic timestamp offset. Maximum steady-speed error was 0.732% in these cases. The ramp test tracked 8,832 estimates at a 3% speed factor per interval.
- All 384 reset cases cleared the previous estimate, including subsequent coasting. In 1,824 unannounced reversal simulations, 356 individual samples still showed misleading tracking, with the latest at the second crossing. That observation gives no hard bound for other motions. All 96 simulated single missing pulse cases while locked dropped tracking. Other forms of lost motion can go undetected.
- Check the test piece first with each actual module, including the dark lead-in and exit, several speeds, both directions, room and onboard lighting, radial offsets and the 10.4–16.4 mm gap range. Require four clean white pulses per sweep and check the narrowest black gap. Inspect the recorded interval ratios before accepting the thresholds.
- After optical qualification, verify the wheel on a free spindle with an independent angular reference. Confirm 240 rising and 240 falling edges per ten rotations each way, correct sign on both sides, and reacquisition after coasting and reversals. Check for stationary triggers and actual loaded slip. Final clip design and live drive validation are separate gates.

[Wheel generator](make.py) · [Offline slicing](coded_plates.py) · [Path sampling](coded_paths.py) · [Native captures](wheel/captures.json) · [Validator](verify.py). Roller electronics owns this draft within the shared 26 MiB wheel-sensing budget until superseded and unreferenced.
