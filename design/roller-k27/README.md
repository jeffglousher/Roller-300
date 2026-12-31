# K27 · Which drive belongs behind the wheel?

**Keep K26 as the unpowered fit build.** This study changes only the input side. The first candidate to bench-check is one XL330-M288-T **if the measured wheel torque is low enough**. If it is too weak, keep the bearings and hub and size a geared motor with an encoder. If DroneCAN is required, start with a reversible motor controller and matched sensored motor. No purchase, print, electronics change or powered release follows from this study.

[Input options in Limo-CAD](study/K27-input-study.limo) · [One-piece adapter in Limo-CAD](adapter/K27-X330-adapter.limo) · [Current build](../roller-k26/README.md) · [Full wheel](../roller-k23/README.md)

![X330 above the keyed seat with the independent two-bearing hub](study/seat.png)

In input view 02 the dark servo is lifted off its orange seat. The red solid represents the **space for wires**. Purple marks the maximum adapter shape. The teal hub still turns inside two 6907 bearings. View 01 shows the [open frame](study/open.png), 04 lifts the lid and 05 shows the [alternate gearmotor](study/motor.png). Display offsets separate alternatives. Never install both drives in one pocket.

## What to keep

Keep 1:1 at the wheel, the printed hub, both 35 × 55 × 10 mm bearings 31 mm apart, the 21 mm spacer, removable wheel, nut and transverse pin. The two TPU for AMS inserts stay sacrificial. Wheel loads go into the bearing frame. The servo supplies torque. No new belt, through-axle, metal horn or hard stop. Check current [K26 fits](../roller-k26/fit.csv) first, especially the real spline pilot, screw depth, drag after tightening and release fork.

The two useful improvements are repeatable crawl speed under changing resistance and controlled deceleration without making the suspended body rock. Adding a bus alone guarantees neither. A shaft encoder measures the drive side of the TPU. A separate wheel reading can expose coupling slip, though neither detects floor slip by itself. Check direction through reversals independently. Keep the separate sensing effort intact.

## What the options buy

USD per actuator at the vendor's single-unit price, before shipping, programmers, leads, controllers or mounts. Check stock before planning a trial. ROBOTIS US flags lead time for both sizes. Specifications are at each listed voltage.

| Drive | Each | Control and speed | Mechanical finding |
| --- | ---: | --- | --- |
| [Current INJORA INJS035-360](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) | Owned baseline | RC input, 49–61 rpm at 4.8–6 V | Test neutral and backlash. Published 2.84–3.43 N·m is stall torque. Continuous capability unknown. |
| [Waveshare ST3215-7.4V, SKU 33014](https://www.waveshare.com/st3215-servo.htm?sku=33014) | $16.99 | Serial motor mode with feedback, 52 rpm at 7.4 V | Appealing 25T Ø5.9 output. The linked drawing identifies SCS215. Require exact case, ears, horn, screw and plug dimensions. |
| [ROBOTIS XL330-M288-T](https://robotis.us/products/dynamixel-xl330-m288-t) | $27.49 | Velocity control, 103 rpm at 5 V | Smallest change to the existing frame among the feedback options checked in CAD. Low torque and plastic gears are the tradeoffs. |
| [Pololu 20D #3708](https://www.pololu.com/product/3708) | $31.95 | Brushed, 250:1, 57 rpm at 6 V | No encoder on this part. Needs a driver, positive gearbox mount, D-shaft adapter and wire route. |
| [Pololu 25D #4826](https://www.pololu.com/product/4826) | $53.95 | Brushed with 48 CPR motor encoder, 80 rpm at 6 V | 69 mm body exceeds 57.5 mm center-to-hub space by 11.5 mm before leads or shaft. Needs repackaging. |
| [ROBOTIS XC330-M288-T](https://robotis.us/products/dynamixel-xc330-m288-t) | $103.39 | Velocity control, metal gears | Same seat study. [Manual](https://docs.robotis.com/docs/dxl/model_reference/x_series/xc_series/xc330-m288/) gives 81 rpm at 5 V and US store lists 65. Verify the unit. |

The [Waveshare specifications](https://docs.waveshare.com/ST3215_Servo) list 4–7.4 V and 5 kgf·cm rated load at **7.4 V** for SKU 33014. The 12 V version has a 6 V minimum. Do not extrapolate 7.4 V performance to the current rail. The [vendor CAD package](https://docs.waveshare.com/ST3215_Servo/Resources-And-Documents) has a 24.72 mm width on its drawing and 24.723 mm in native import, against a 20.4 mm passage. Both source files name SCS215. Treat this as a possible 4.32 mm shortfall, not proof that SKU 33014 collides.

The [20D drawing](https://www.pololu.com/file/0J1242/20d-metal-gearmotor-dimension-diagram.pdf) has a 20.4 mm maximum can width. The initial orientation failed native intersection with a small triangulation error and left zero nominal width margin. Turn the can 90° around the shaft to present 20 mm across the bed. At |Y| = 50.5 mm on the flange the Ø4 × 18 D shaft extends to 68.5. Opposed terminal ends leave only 2.6 mm between them. No connector, cradle or coupling is proven. Keep the two M2.5 mounting holes 15 mm apart in any redesign. The [#3720 encoder-ready variant](https://www.pololu.com/product/3720) extends 6 mm behind a 45.6 mm body. At this flange position its shaft alone crosses the midplane by 1.1 mm per side. A bolt-on encoder cannot be assumed to fit. Respect the #3708 gearbox limit of 5 kgf·cm, not its extrapolated stall figure.

## Select by measured load

The full Ø246 tread travels 1.92 times as far per revolution as the bare Ø128 coupon. For the same tractive force it also needs 1.92 times as much torque. At 10 rpm that means 0.129 m/s versus 0.067 m/s. Compare starts and stops at the same **ground speed**. Catalog speed is no-load or catalog operating speed, not the lowest sustainable crawl.

For a first screen measure **total** steady rolling resistance and peak breakaway force on a representative unpowered, mechanically suitable full-wheel fixture, drive disengaged. Repeat in both directions on the intended surfaces. Record representative test mass, tire, floor, pull speed, force and uncertainty. Do not load the one-wall coupon. At equal shares the ideal per-wheel torque is total force × 0.123 m ÷ 2. Add acceleration, rotating inertia, losses, uneven sharing and thermal reserve separately. For example, a 2 N steady pull already needs 0.123 N·m each before reserve.

ROBOTIS US estimates continuous torque as 20% of stall. For the [XL](https://robotis.us/products/dynamixel-xl330-m288-t) and [XC](https://robotis.us/products/dynamixel-xc330-m288-t) the estimates are 0.10 and 0.186 N·m. Ideal total pull at Ø246 is only **1.63 and 3.02 N** respectively before reserve. A pull near either number is a reason to reject that option. Below it, verify breakaway and a representative duty cycle before committing to the pair. Do not infer startup, stopping, wear, quietness or child-use suitability from the figures.

## Feedback and PX4

- Both the [XL manual](https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/) and [XC manual](https://docs.robotis.com/docs/dxl/model_reference/x_series/xc_series/xc330-m288/) describe RC-PWM input driving a velocity setpoint when configured for velocity control. The internal loop can correct for load. External speed, current and temperature readback requires a separate serial integration using half-duplex TTL Protocol 2.0. RC input alone gives no return channel. The devices do not speak DroneCAN directly.
- Treat startup as a design gate. ROBOTIS documents automatic torque enable when an RC protocol is detected at boot and fallback to Protocol 2.0 on newer firmware when the RC signal is missing. Verify actual firmware, power sequencing, levels, neutral, ramp limits, receiver loss, timeout, restart and independent isolation before any powered trial. Control mode and protocol require configuration. Never assume a hobby lead fits.
- Read-only comparison with [Rev G](../../electronics/power/rev-g/README.md) shows a [5.263–5.484 V design screen](../../electronics/power/rev-g/budget.json) and a [1.75 A factored hard-pull assumption](../../electronics/power/rev-g/loads.csv) per wheel. That is a budget, not tested capacity. Catalog stalls at 5 V are 1.47 A XL and 1.80 A XC. Check transients, both channels together, braking energy and thermal capacity at the actual voltage. The test controller and final controller are separate gates.
- [PX4's DroneCAN servo output](https://github.com/PX4/PX4-Autopilot/blob/main/src/drivers/uavcan/actuators/servo.cpp#L60-L66) sends unitless commands. A CAN label, magnetic encoder or 360° position range does not establish signed wheel velocity. The [Hitec MD950TW DroneCAN sheet](https://www.hiteccs.com/public/uploads/data_sheet/HRC_MD950TW-DroneCAN_Specsheet-1726255539.pdf) lists programmable travel to ±150° and continuous rotation as unavailable. The [family manual](https://www.hiteccs.com/public/uploads/ckeditor/64f8ce92514e01694027410.pdf#page=25) describes a speed mode. Require confirmation for the exact SKU and firmware before revisiting.
- For mandatory CAN, investigate a sensored geared motor with a [DroneCAN ESC](https://docs.px4.io/main/en/dronecan/escs) such as a [compatible VESC configuration](https://docs.px4.io/main/en/peripherals/vesc). PX4's signed raw command requires bidirectional support in hardware, firmware and configuration. It is not an rpm setpoint. Confirm actual voltage, wheel-speed loop, telemetry units, reverse sign and fail behavior on the exact PX4 target. This path needs fresh power and space allocation.
- If the goal is PX4 wheel feedback without CAN, PX4 main also documents the [Hiwonder encoder driver](https://docs.px4.io/main/en/peripherals/hiwonder_emm) with local speed control and wheel counts over I²C. Its supported motor profiles do not establish compatibility with the two Pololu units here. Check inclusion in the actual controller build. No controller or electrical changes are part of K27.

## Mechanical changes per side

1. **One PETG seat** ([STEP](study/keyed-seat.step) · [STL](study/keyed-seat.stl)). The 20 mm wide part keys into the existing servo ear slot with a 2.6 mm foot. The base is 5.5 mm thick. The 23 mm case sits between fences 23.5 mm apart. Nominal play is 0.25 mm per end and 0.2 mm per side where the bed is 20.4 mm. Rest a flat X side on the bed for constant-section layers. Check the foot, root, sidewalls and seat for shrinkage and twisting.
2. **One X330** with shaft axis X = 0, Z = 123 and output face |Y| = 48 mm. The case top is Z = 132.5. The [lid clamp](../roller-k20/joint20.py) starts at Z = 133.5 and overlaps only roughly 4 mm of the case length. The resulting 1 mm nominal gap and short contact patch leave the case free to rock. **Retention is incomplete.** Do not pull the lid down to take out this gap. Measure the pair and design a broader, positively retained lid land before power. Check lateral fit and reaction torque both ways.
3. **One PETG cross adapter** ([STEP](adapter/adapter.step) · [STL](adapter/adapter.stl) · [view](adapter/drive.png)). The input model uses a solid purple gauge. The separate part replaces it. Seat the Ø24 face on the print bed with the drive pointing up (+Y). A 3.5 mm base sits under the screw heads. Four Ø2.4 clearance holes open into Ø4.8 channels, leaving a 7.2 mm central core and the four rounded drive corners. Channels reduce flat contact and concentrate pressure at the edges. Check TPU extrusion, cuts, reversal play, layer separation and creep. Both parts are designed for support-free printing. No slice or print qualification yet.
4. **Four M2 tapping screws**, pending receipt. The [X330 drawing](https://www.robotis.com/service/download.php?no=1986) shows Ø1.6 pilots on a Ø12 circle, 3 mm maximum depth. The [XL packing list](https://e-shop.robotis.co.jp/product.php?id=417) includes M2 × 6 tapping screws. With the nominal 3.5 mm land, engagement would be 2.5 mm before variation. Confirm head profile, actual length, usable thread, pilot depth, screw retention and driver size. Ordinary M2 machine screws from the assortment are not equivalent. Use the existing factory output face. No added metal horn.
5. **One matching cable**, connector to be measured. The side pockets have rear-facing mating directions in the vendor model. The red 3 × 8 mm tail exits toward the center then rises. A wider exploratory route intruded at the rear idler. Neither the actual mated [JST EH](https://www.jst-mfg.com/product/pdf/eng/eEH.pdf) housing, wire bend radius, strain relief nor unplugging grip is established. Keep the frame intact until measured.

### Trial order and service

Bench-attach the adapter first. Index the horn holes to the four channels, 45° from the illustrated shaft phase, with the hub and wheel absent. Turn the coupled elements together when aligning the TPU. Keep the lead clear, seat the keyed base, lower the supported coaxial drive vertically and park the tail in the center. Fit the lid last. Verify clamping, both directions of endplay and lead clearance before accepting any mount. For service disconnect, support the wheel, use the [K26 pin and nut procedure](../roller-k26/README.md), remove the lid vertically and park it away, then lift the drive. Separate the hub and cushion before accessing the four screws. Repeat with the other drive in place.

The original 295.8 mm nominal outside span is unchanged by the inboard parts. Allowing 0.30 mm outward pocket travel per side leaves 3.60 mm combined for print and frame error, internal bearing movement, runout and uncertainty. Measure the actual outermost points over a revolution with both sides pulled outward and avoid double-counting play. Require ≤300 mm including uncertainty. Check the eventual full tire separately. The K26 one-wall parts remain for unpowered fit only.

## Evidence and remaining gates

| Native Limo-CAD work | Result | Boundary |
| --- | --- | --- |
| [Input reopen](study/reopen.json) and [adapter reopen](adapter/reopen.json) | 66 features and 7 views, 108 features and 3 views respectively. Zero replay errors. | Original [K26 model](../roller-k26/review/Roller-300-K26.limo) and its 43 views unchanged. |
| [Input checks](study/checks.json) | 85 empty nominal intersections and 28 positive controls. Both hands. | Seat shifted 0.40 mm or tail shifted 0.90 mm toward the center in X caused interference. No clearance inferred from an empty intersection. |
| [Adapter checks](adapter/checks.json) | 13 loose and 36 installed checks. Ø4.4 straight tool and Ø2.1 shank bounds cleared all four paths. A 0.4 mm tool offset and 0.5 mm sunken face were detected. | Reimported STEP contained in the solid input gauge on each side. Hub and seated TPU checked at nominal and ±0.30 mm separately. No thread simulation, preload, continuous endplay or torque claim. |
| [Failed initial assumption](study/entry.json) | Both cable sweeps cross the installed lid. Original verifier at commit `b7f7bae`. | Never lift the coupled drive through a fitted lid. |
| [Lid-first sequence](study/lid-first.json) | 38 checks including containment, self tests and lid-on obstructions. Both sides clear the frame in a centered 75 mm vertical travel with lid removed. The lid clears the seated inputs during its own vertical travel. | Filled swept bounds for new input parts only. The lead is a rigid route reservation. Lid must be moved away before drive withdrawal. The old [outboard checks](../roller-k26/service.json) are separate. |

The K27 model is a local input study. It omits the full wheel, fasteners, wiring details, clamp revision and powered test equipment. Check real assembled clearances, repeated removal, tool access, alignment, warm drift, coupling damage, faults and coast-down on a guarded unloaded fixture before considering any further trial. Record minimum repeatable speed, start lag, stop distance, body pitch and noise under the same conditions for each candidate using the existing [motion log](../roller-k23/results.csv). No physical fit, strength, fatigue, quietness, powered motion or child-use approval is implied.

### Reproduce

The [input manifest](study/views.json) and [adapter manifest](adapter/views.json) record source hashes, poses, runtime and saved views. On the recorded native runtime, run from the checkout root. The checks load copies, compare BRep topology and display meshes, restore each project and compare with retained evidence.

```powershell
py -B design/roller-k27/verify.py
py -B design/roller-k27/check_adapter.py
py -B design/roller-k27/entry.py
```

No vendor download is required for replay. For fresh authoring only, [layout.py](layout.py) expects the [shared XL/XC STEP](https://www.robotis.com/service/download.php?no=1987) as `xc.step` and the [Pololu 20D archive](https://www.pololu.com/file/0J1243/20d-metal-gearmotors-3d-models.zip) member `20d-metal-gearmotor-250-313-391-488.step` as `gearmotor.step`. Use a new destination for authoring. The [adapter source](adapter.py) creates the part and tool gauges separately.
