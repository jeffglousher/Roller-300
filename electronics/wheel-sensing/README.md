# Roller 300 · Wheel sensing

**Current design for review.** Use the [coded recessed wheel and test piece](coded/README.md) with **one optical reader per wheel** and the three-pin R10 hub. The [timing view](coded/review.html) shows how stripe widths identify rotation. The uniform rim and dual-reader studies are historical. Use the coded print files for the new decoder.

**Historical lip study for K23 on K21.** Print the wheel and marks together. Use one fixed 3.3 V DFRobot SEN0017 V5 per side, and one preterminated lead from each reader to the Pi carrier. No magnets, attached disk, decals, extra microcontroller or sensor PCB fabrication. No soldering by the owner. K26 is a Ø128 mm unloaded bench disc and has no material at this radius. Leave it and the K24/K25 trial centers unchanged.

[Wheel and timing view](review.html) · [Three-mark test project](K23-coupon-optical.3mf) · [Full wheel project](K23-wheel-optical.3mf) · [Native wheel](wheel/Track.limo) · [Native test piece](coupon/Trial.limo) · [Verification](validation.json)

## Wheel and print

The [K23 plate source](../../design/roller-k23/plate23.py) selects the [shaft wheel STEP](../../design/roller-k12/shaft/wheel.step). The native derivative imports that solid, cuts 24 sectors and retains each cut volume as white PETG. Use this derivative in place of the single-color wheel on each side. Keep the hub, pin, ring, fasteners and TPU tire. The same part works on either side.

- Inboard lip at |Y| = 108.4 mm. Radius 116.0–122.2 mm, 6.2 mm wide. Each white sector is 7.5° wide with a 7.5° black gap. The pitch is 15°, or about 15.59 mm per half-period at R119.1. The 0.70 mm inlay follows the existing chamfer. The rotating outside envelope is unchanged by construction. Native replay recovered 25 bodies with closed material meshes. The mesh volume difference from the earlier tessellation is −0.0083%.
- In Bambu Studio, **Open Project** in Prepare. Confirm X2D, 0.4 mm nozzle, textured PEI, opaque black and opaque white PETG Basic assigned to parts 1 and 2 respectively, by layer, outboard down. Retain registration. Confirm filament availability, shrinkage compatibility, purge and tool mapping before any print. The second color is a requirement, not an inventory assertion. A whole-layer color swap would cover the gaps.
- Offline estimates include the prime tower and changes. No printer commands are included. The print files are proposals. No job was submitted.

| X2D project | Estimated PETG | Estimated time | White layers | Correct sample locations |
|---|---:|---:|---|---:|
| [Three marks](coupon-slice.json) | 4.83 g | 18 min 12 s | 10–13 | 90 / 90 |
| [Full wheel](wheel-slice.json) | 195.31 g | 5 h 30 min 29 s | 157–160 | 720 / 720 |
| [Original K23 wheel](../../design/roller-k23/wheel/verified.json) | 189.25 g | 5 h 14 min 38 s | None | — |

The change costs about **6.06 g and 15 min 51 s per wheel** in the saved estimates. The samples above check the closest deposited top-layer path for both tools at five locations per sector across three radii. The wheel's prime tower clears a conservative wheel and brim boundary by 9.27 mm. Both projects slice without reported warnings or supports and use four material changes. The earlier 2.5 mm sample produced only three white layers. This 2.6 mm coupon uses a 0.80 mm nominal inlay to match the wheel's four actual layers at 0.20 mm. Reslice and recheck if the process changes. These checks cannot measure optical contrast or bond strength.

## One reader and one harness per side

| Quantity per robot | Selection | Status |
|---|---|---|
| 2 | [SEN0017](https://www.dfrobot.com/product-85.html/) V5, fixed threshold, 28 × 10 mm | About $9.60 for two at the listed two-piece price. Check revision, plug and optics on receipt. |
| 2 | Factory-crimped three-wire lead, hub [SHR-03V-S-B](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf) to Gravity digital 3-pin | 150 mm nominal both sides. Confirm Gravity mating key and measured lengths before ordering. No verified stock crossover assumed. |
| 2 | Shaded fixed clips on the stationary structure, one per side | Measure the actual pickup, optical center and strain relief before releasing the clips. |
| 1 set | [R10 hub](../installed-s05/hub-r10/Hub.kicad_pro) J5, J6, R18, R19 | Already populated in the factory draft. R09 excluded these. |

**Use the hub connectors only.** Rev G power-board J5 and J6 carry servo power and are unrelated. The [Gravity cable](https://www.dfrobot.com/product-124.html/) has a different controller end. The [module schematic](https://dfimg.dfrobot.com/wiki/17031/SEN0017_line-tracking-sensor_schematics_1.0.pdf) and [pin specification](https://wiki.dfrobot.com/sen0017/) give this contact map. Verify by contact number and continuity before power.

| Hub J5 left or J6 right | Reader | Function |
|---|---|---|
| 1 | 3 | Common ground |
| 2 | 2 | PI_3V3 only |
| 3 | 1 | Digital signal, black low and white high |

Left (+Y) goes through R18, 1 kΩ to J1 pin 18, BCM24. Right (−Y) goes through R19, 1 kΩ to J1 pin 16, BCM23. Both Pi inputs need explicit pull-down and hysteresis. With the 3.3 V supply, DFRobot lists under 10 mA per reader. Reserve 20 mA total, then measure including indicators. Never supply 5 V to these heads in this design. The resistors provide series impedance. There is no dedicated transient clamp or level translator here. Keep leads internal, restrain them clear of drive conductors and avoid hot-plugging. Verify the returned levels, overshoot, disconnect state and servo/LED interference before accepting this circuit. The [Pi RP3A0 GPIO limits](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) are 0.9 V maximum for low and 1.6 V minimum for high with hysteresis. Use ≤0.5 V and ≥2.4 V at the Pi as bench margin targets and stay within the 0–3.3 V domain. Hold release if the actual output cannot meet them.

## Fixed hardware and service

Target each optical center at X80, Y ±95, Z211.232 mm. Aim outboard normal to the lip at R119.1 around the axle X0/Z123. Start with 13.4 mm between optical face and surface. A ±3 mm allowance gives 10.4–16.4 mm against the [manufacturer's 10–20 mm range](https://wiki.dfrobot.com/sen0017/). The 6.2 mm radial band is narrower than the head. At ±1 mm radial error a centered spot has only 4.2 mm of fully contained width. The published range does not establish that the spot fits. Qualify it.

The [isolated Limo check](mount.json) matched all 352 S05 poses. It screened 23 new gauges against 314 installed bodies, omitting the two original IO plug placeholders at the lead starts. Use the [separate R10 plug study](../installed-s05/port-fit.json) for their insertion space with the [R10 designation swap](../installed-s05/README.md). These are physical space reservations. They do not establish snap fit, final clip geometry or connector threading.

- Head and boot space is X73–87, |Y|73–95, Z174–218.23 mm. The bracket corridor starts 0.30 mm off the housing. The track sweeps a full circle outside the frame and both lids with ≥56.66 mm radial margin even allowing 1 mm radial deviation. All new gauges remain inboard of |Y|95. Moving a full wheel straight outward increases that separation. Ring screws and the center pin retain their existing outboard approach. Check actual driver and service motion with the clip installed.
- Left routes through the existing servo opening below its lead bundle. Right uses the rear opening beside the Pi path. The first left route intersected PWM1. The corrected 2.4 mm diameter cable gauges had no detected overlap. Minimum modeled clearance is 1.288 mm at the left wall. Chord lengths from the upper plug allowance to the head reserve are 86.82 and 126.62 mm. Keep slack restrained inside the stationary housing. Check bend radius, plug passage before closure, strain relief and removable wheel access using actual parts.

## Counting and acceptance

The Pi timestamps both transitions independently on each wheel. Use rising-to-rising periods for speed and both transitions for motion freshness. At 24 pulses/revolution, rpm = 2.5 × frequency in Hz. A full pulse represents 32.20 mm of nominal Ø246 tread travel. One channel cannot distinguish forward from reverse, detect tire slip or prove motion under sustained electrical noise. A stopped wheel and an unplugged reader can give the same static level.

The unchanged [Rev G example](../power/rev-g/guard.py) still rejects a nonzero command below 15 rpm. [Offline comparison](signals.py) uses the R10 KiCad netlist and replays the original tests, then tests a separate 5–60 rpm proposal with both transitions for the watchdog. At 5 rpm a rising edge arrives every 500 ms, exactly the old timeout. Either edge nominally arrives every 250 ms. The trial qualifies a change after 3 ms stable, faults intervals below 12 ms and preserves the 500 ms active no-motion limit and 150 ms stale limit. All 784 phase, speed, pivot and fault cases passed in simulation. No hardware or controller behavior changed.

Before any firmware release, send separate monotonic counts, capture ages, validity and sequence to the Pixracer. Reject duplicates and stale reports. Never use an old edge, a neutral coast or the other wheel to satisfy a commanded wheel. Keep arm, neutral, fault latch and power cutoff with Pixracer. Validate actual acceleration, slowest repeatable speed and latency before allowing crawl. The simulation has ideal square waves, immediate delivery except forced staleness and no servo or stopping-distance model.

1. First qualify one sample with each actual reader under controlled bench conditions. Use the intended filament pair, finish and purge. Sweep all three marks at 10, 13.4 and 17 mm with ±1 mm radial offset. Repeat in room light, with each onboard lighting zone, and with light dust. Start and end over dark material. Require exactly three high intervals, clean logic margins and no extra edges. Check flatness and adhesion.
2. After that passes, evaluate one full wheel unpowered. Check loaded runout, endplay, no contact, clip retention, plug service, tool access and straight withdrawal. Hand-turn ten revolutions each way. Require exactly 240 rising and 240 falling edges per reader per direction, including the seam, and zero on the stationary wheel. Repeat with both wheels. Reject missed marks, doubles or false stationary edges.
3. Before motion, qualify independent channels, stuck levels, disconnects, stale messages and recovery on an isolated test setup. Verify current and stall protection separately. A missing-pulse timer cannot replace overcurrent protection.

## Reproduction and custody

Run `python -B validate.py` with the project Python, KiCad 10 and the saved local profiles. It verifies hashes, meshes, project contents, recorded clearance and slice evidence, reexports the netlist and runs the offline tests. For a fresh study in an isolated copy, use [track.py](track.py) with argument `wheel`, [coupon.py](coupon.py), [optical_plates.py](optical_plates.py) with arguments `coupon wheel`, [mount.py](mount.py), then `validate.py --record`. Use empty wheel and coupon output directories for regeneration. The slicer wrapper keeps commands in a temporary folder and removes them on exit.

Roller electronics owns this local review under 26 MiB until superseded and unreferenced. Original mechanical sources, print queue, shared CAD, Pi, Pixracer and PCB files remain unchanged. No parts were ordered. Next gate is physical contrast on the three-mark coupon and confirmation of module and plug dimensions.
