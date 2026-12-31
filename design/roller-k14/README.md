# Roller K14 · Replaceable TPU and a lighter frame

> Historical one-drive study. For the current two-drive fit, use [K26](../roller-k26/README.md).

[Interactive review and layer 13](review.html) · [Complete Roller](review/Roller-300-K14.limo) · [Free parts](survey/K14-free-parts.limo) · [Section](overview/K14-stack.limo) · [Fit card](PRINT.md) · [Register](register.json) · [Blank measurements](measurements.csv)

**29 December 2026 · One-drive unpowered trial.** Use the [K14 hub](hub/receiver.step) with its matching [small cushion](input/cushion.step). The K13 socket is too small. Fit the [large liner](output/liner.step) inside the unchanged wheel center. Use the [cut](mount/frame-coupon.step) from the [one-piece frame](mount/frame.step). Two real 6907-2RS bearings stay 31 mm apart. The five jobs include the strap, servo adapter, pin, gauges, both caps, 21 mm spacer and wheel center. Reuse the inspected K10 nut and release fork. No rim required.

![Free servo cushion on the left and wheel liner on the right](survey/wear.png)

## Where torque goes

The continuous servo turns a 14 mm printed peg. The small TPU insert drives the printed hub through the new 21 mm square, then the 25 mm output drives the lined 30 mm wheel socket. The bearings carry radial load separately. The TPU is replaceable. There is **no mechanical overload stop**. Wear, slip and tearing can cost drive. There is no evidence yet that the TPU will fail before the gears or printed parts. The existing fixed axial pads only park the bare hub when the center is removed. They must stay clear during rotation.

| Across the drive flats or along the axis, mm | Servo cushion | Wheel liner |
|---|---:|---:|
| Free inside / outside | 13.80 / 21.10 | 24.80 / 30.10 |
| Seated inside / outside | 14 / 21 | 25 / 30 |
| Free drive land / installed gap | 3.65 / 3.50 | 2.65 / 2.50 |
| Free thickness behind each pocket, before end leads | 3.05 | 1.50 |
| Root radius, four reliefs | 0.60 | 1.15 |
| Position from center plane | 58.10–65.70 | 124.35–129.90 |
| Two walls, gyroid | 35% | 45% |

Both inserts have 0.45 mm × 45° bevels on opposite ends. Push the outside lead into its socket toward the wheel. The inside lead receives the peg. Nominal squeeze at the lands remains 0.15 mm per side. The servo cushion gains 1 mm of free thickness. The larger pocket removes 1 mm of radial PETG at its corners, leaving a nominal minimum of 7.51 mm in the Ø41 barrel. The tapered roof starts at 66.75. The full section from 72.90 to 80.60 and all journal, thread and lock features remain. Check for roof sag, layer splitting, creep and pin damage.

## Load path and service

![Section through the open arch and bearing saddle](overview/foot.png)

The bottom opening spans 35.70 mm and rises at 45° from both sides to Z89.15. The two feet are 6 mm thick along the axis. The narrowest vertical section below the saddle is 6.25 mm. Tapered outside corners reduce the footprint. A disconnected outboard footprint at the bed joins through the arch. Check adhesion, curling and alignment of both feet, especially during closure around layer 177. The arch, foot roots, bearing clamp rigidity and resistance to lateral abuse need physical testing.

On both hands the bearing faces are 83–93 and 114–124 mm from the center plane. A single inner spacer spans 93–114. A Ø34.90 journal and Ø55.20 open seat accept nominal 35 × 55 × 10 bearings. Cap openings face outward at opposite ends, Ø50.40 across. The 41.30 mm captive length leaves 0.30 mm total relative to the 41.00 mm rotating stack. Check seal and abutment contact. Support the assembly while uncapped. The [fit card](PRINT.md) covers the six M4 × 20 sets, servo screw, alignment and reverse service. Remove the full wheel before lifting caps.

The full envelope remains 296.60 mm nominal. Allocate per side 0.30 mm pocket travel, 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 joint, clamp and print variation. That totals 299.40 mm with 0.60 mm left to 300. Retain the individual limits and reject over 149.90 per side or 299.80 overall. Measure both hands under reversal on the eventual complete vehicle. The coupon cannot qualify width.

## Evidence and remaining gates

- Installed Limo-CAD build 4e5a3dfd73b0be2e1f7d81644f82136907d8363a replayed the four [input](input/build.json), [output](output/build.json), [hub](hub/build.json) and [mount](mount/build.json) documents. All five new print meshes are single, closed components. The [assembly](review/views.json) retains all 29 named views and 55 features with [zero reopen errors](review/reopen.json). Select 03 for the trial and 25 for assembly order. The [section](overview/views.json) adds views 16 and 17 for the socket and arch. The [free-part views](survey/views.json) use display offsets. Print only free TPU parts. The inherited K7 liner in the historical source list is unused. The register maps the K14 installed and free versions separately.
- The [installed inspection](installed.json) retained 55 positive controls and tested 185 unique candidates, 162 from 1,378 full pairs and 51 from 210 coupon pairs, with 0.501 mm bounds padding. Source metrics matched. Both smooth servo proxies still intersect their adapters. The unchanged [spline study](../roller-k11/mating.json) bounds those overlaps to the Ø5.90 proxy inside a Ø5.70 round pilot. Real teeth, screw length and seating need measurement. Do not force this fit. Thirty unconfirmed projected-hole warnings remain. Empty native intersections alone give no positive clearance measurement.
- [Joints and cuts](joints.json) show the intentional free squeeze, empty seated intersections, contact on ±0.5° relative rotation and rejection of the prior socket. The rejoined coupon halves reproduce the frame. Removed material stays inside the socket and below the saddle. [Aligned sweeps](dock.json) bound axial insertion and removal of the ideal seated shapes. The adapter and input envelope cover 14 mm withdrawal and 0.90 mm extra travel. The lined wheel stroke covers 24 mm. These checks cannot simulate TPU strain, trapped air or installation force. [Bearing controls](bearing.json), [wrong-size and core gauges](gauges.json), [vertical lift and fastener access](paths.json) and [wheel and cap removal](removal.json) complete 320 native checks with controls. Both axial pads engage between 0.59 and 0.61 mm of service travel in nominal CAD.
- [Bambu Studio results](plates/verified.json) use X2D 0.4 mm, by object, 0.20 mm layers, supports off, PETG four walls at 15% gyroid. K13 to K14 half-frame mesh volume drops 24.8% while sliced filament drops **136.62 to 125.69 g**, 8.0%. All five jobs together use **217.02 g, 9 h 09 min 39 s, $3.10** at saved profile rates. This saves 10.48 g and 22 min 27 s against [K13](../roller-k13/README.md). No submission. Inspect bridges, including the socket roof and side nut slots. Full-frame bed margins remain unverified.
- [TPU evidence](tpu-paths.json) shows sparse extrusion in 32 of 38 input layers and 22 of 28 wheel layers. The input's sparse filament length rises from 31.68 to 148.13 mm. A [35% control](control/result.json) on identical geometry leaves the input unchanged. The 45% wheel override adds 3.5% model extrusion over 35%. The thin relief centers can still fill with walls. Neither extrusion nor nominal gyroid implies a stiffness or damping value. Check backlash, twist, slip, migration, set and removal by hand at assembly, ten reversals and after 24 hours.
- Next gate is the disconnected fit trial with measured hardware. No physical fit, fatigue, noise, powered operation or child-use qualification. Electronics and the charger interface remain separate, including cable, optics and pitch clearance. The earlier belt studies and S31 remain intact.

Run `py -B check14.py`, `py -B slice14.py`, `py -B paths14.py` and `py -B review14.py` here for retained verification. Authoring and native inspections require unused destinations. Roller mechanical retains this evidence under 64 MiB until superseded and unreferenced.
