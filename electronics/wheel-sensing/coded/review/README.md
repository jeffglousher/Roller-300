# Review of the K23 single-reader wheel

**Keep one optical module on each wheel and the R10 hub.** The review changed timing, confidence checks and bench software. The print, mount envelope, power rails and wiring are unchanged. The design remains a coarse feedback channel. Do not use it as the sole source of motion interlocks or final docking position.

[Original evidence](before/verification.json) · [Current evidence](../verification.json) · [Comparison chart](comparison.html) · [Acquisition timing](../review.html) · [Bench instructions](../README.md)

## Independent findings and disposition

The independent source review challenged the initial five-interval decision. Both compiled decoders then received the same counterexamples in [review_checks.py](../review_checks.py). Angles refer to the printed pattern. All signals were simulated.

| Risk | Reproduction | Revised behavior |
|---|---|---|
| A wheel coasts and then turns back during startup | Right wheel starting white at 0, 25, 86.111, 125, 160 and 198.889 ms. True final angle 15.5° in reverse. Original reported 187° forward. | Withholds position, direction and speed. A diagnostic hint can still be wrong. Use hold during known transitions. |
| The sensor sees white as wider | Right wheel at 30 rpm from 114.5°, with white enlarged by 1.20° and black reduced equally. Original reported 29.5° in reverse instead of 155° forward. | The alternative timing explanation blocks the reading. Actual PETG bias remains unmeasured. |
| The levels are inverted | Flip the colors on the first five complete intervals for all 48 boundary starts and two directions. | Original locked on 44 of 96 windows. Revised locked on zero. Confirm signal polarity on the coupon before use. |
| Old speed survives a missed short interval | At 30 rpm and a 4.5° sector the next edge is due after 25 ms. The original timeout was 88.6 ms. | Once locked the nominal short-sector deadline is 31.25 ms. Polling out of order cannot restore stale speed. |
| The previous acceleration check measured sign and phase only | The old speed covered five uneven intervals and could lag through a ramp. | Compare with instantaneous speed at the same measured edges, report availability too. |
| A casual hand sweep cannot calibrate stripe width | The test piece begins white and ends dark. Only seven complete intervals are visible between its eight edges. | The new coupon check tests count, polarity and order only. Use a flush matte dark lead-in. |

## Reliability limits

The [comparison program](compare.rs) injects one unannounced reversal at 20 rpm, with 19 turnaround positions inside the next sector, all 48 starting boundaries and both directions. A wrong run is a run with at least one wrong angle or sign while reporting speed. Wrong samples count each such edge. Neither ratio estimates the probability of failure in service.

| Motion | Runs | Original wrong runs | Revised wrong runs | Original wrong samples | Revised wrong samples |
|---|---:|---:|---:|---:|---:|
| Reversal while tracking | 1,824 | 300 | 96 | 356 | 114 |
| Reversal after 1–4 startup intervals | 7,296 | 607 | 185 | 721 | 202 |

When given a hold spanning the entire transition and released just before the first return crossing, the revised reader reported no wrong tracking in this simulation. The simulator knew when to release. A servo command does not supply that information. The unannounced results are the relevant limit whenever the physical transition is uncertain. A single digital channel cannot distinguish all patterns of speed, slip or recrossing.

## Precision and cost in latency

The same traces include deterministic ±0.06° boundary placement variation and up to ±80 µs timestamp error. White widths shift by −0.20°, zero or +0.20°, with opposite black shifts. The larger optical offset case alone uses ±0.45° at 30 rpm. Ramps have constant angular acceleration over one revolution, tested separately speeding up and slowing down. Each pair of errors below uses only the edges reported by both versions. Coverage includes all crossings from the fifth interval onward, including periods spent acquiring or reacquiring.

| Simulation | Paired edges | Mean absolute speed error, original → revised | Coverage, original → revised |
|---|---:|---:|---:|
| Steady 5, 30 or 60 rpm | 37,245 | 0.123 → 0.040 rpm | 100 → 98.0% |
| 24 ↔ 42 rpm | 24,651 | 0.930 → 0.491 rpm | 99.9 → 97.3% |
| 12 ↔ 54 rpm | 19,026 | 1.776 → 0.571 rpm | 77.7 → 80.0% |
| Larger optical offset | 3,544 | 0.348 → 0.022 rpm | 43.1 → 98.0% |

The new speed estimate times adjacent light/dark pairs, which cancel a constant transfer of width between colors. It averages four intervals near steady speed and applies a constant-acceleration estimate when the two pairs differ by at least 2% of their mean. The estimate of the time to the next crossing uses that sector's width and the recent bias. Angular travel still advances only at accepted edges. Between edges the optional display projection assumes smooth rotation. It does not add real encoder counts.

The [reader](../reader.rs) accepts only a single plausible position. Every five-interval window must allow a time-per-degree spread of at most 1.20 with one shared optical width offset. Candidates within ±0.50° can be accepted. Inverted levels or an alternate fit out to ±1.50° can veto a match. These are design assumptions for bench qualification. A change in pair speed also defers a five-interval lock until another edge. During tracking the next interval must fit the predicted timing within 8–18% depending on speed trend. The deadline is 1.25 times the predicted duration with a 480 ms cap.

Of 96 ideal starting conditions, 44 acquired position in five intervals, 28 in six, 14 in seven and 10 in eight. The same lookup was confirmed at 5, 30 and 60 rpm. The maximum travel including a partial starting sector was 71.5° versus 51.5° originally. Very short corrections can end before a new position is available.

## Evidence and release

Run [verify.py](../verify.py) with the project Python and rustc. It compiles the preserved [original decoder](before/reader.rs) and revised source in temporary storage, checks mesh-derived edges and trigger polarity, tests both CSV paths and verifies the comparison and timing diagrams. The frozen files are evidence only. Use [the current instructions](../README.md) for operation.

The next gate is a two-color sample under both actual readers, followed by known-direction wheel traces with an external speed reference. Check clearance, the narrowest gap, lighting, runout, contamination, chatter, missed pulses, drift and realistic stop/restart motion. No hardware testing, driver integration or fabrication approval is implied.
