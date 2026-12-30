# Roller 300 · R07 removable computer and sensor module

**Review one package for two builds.** Unit A takes the original Pixracer. Unit B takes the mRo Pixracer Pro M10064C. The Pi Zero 2 W, custom Pi carrier, optics and case are common. Keep the drive electronics, pack protection, reader clips and mating bracket on the vehicle. Hold fabrication and power-up.

**Current mechanical revision** · [Direct USB-C dock and integral M4 encoder](dock/README.md) · [CAD review](dock/review.html) · [Native module](dock/module/Dock.limo) · [Revised carrier](dock/Dock.kicad_pcb) · [Components](components.csv) · [Connections](interfaces.csv) · [Controller differences](../hub-r06/package/controllers.md). The direct dock supersedes the elbow, old lid and applied label. Earlier model and checks are retained only to reproduce the baseline.

## What goes where

The removable face has three levels. The TOPDON looks through an open collar. Two side-emitting LEDs on the lower face of the carrier point straight out beneath it. A recessed central slot serves the range head. The underside holds the downward camera between four light guides. One carrier feeds all six emitters directly, eliminating separate front and floor light boards and their cables. The carrier sits between the Pi below and the isolated Pixracer above. The case takes the loads through seats, stops and the sole. Complete the restraints before building.

| Feature | Proposed assignment in both | Limit or release check |
|---|---|---|
| Operator and drive | Robot Studio on Windows ↔ Pi Wi-Fi ↔ MAVLink 2 via J4 ↔ Pixracer custom Rover logic ↔ left and right continuous servos | Robot Studio's inspected path is simulation. A real paired link and independent command expiry remain to be implemented. Pixracer owns arming, mixing and stop. |
| Front thermal | Owned TOPDON TC002C Duo on Pi USB OTG, plug down into J7 with an internal OTG link to J8 | [Camera kit and Linux checks](../thermal.md). Inspect the actual adapter, native capture modes, USB load and Wi-Fi throughput. Keep ordinary plastic out of the long-wave path. |
| Front depth | [Adafruit 6574](https://www.adafruit.com/product/6574) VL53L7CX on J2 | 8 × 8 zones. A [60° square field](https://www.st.com/en/imaging-and-photonics-solutions/vl53l7cx.html) spans the 296.6 mm M4 track envelope only about 257 mm from the lens. Near corners and the rear remain blind. |
| Lower vision | [Camera Module 3 Standard](https://www.raspberrypi.com/documentation/accessories/camera.html) on CSI, wide axis across the wheels | Relative displacement on textured floors with calibrated height, attitude and time alignment. No absolute fix. CSI and the only USB data port are assigned. There is **no forward visible-light camera**. |
| Local sensors | HDC2080 at 0x40 monitors case air. INA219 at 0x41 measures the range branch. Pixracer supplies attitude | Keep vents clear. The shunt excludes the pack, servo, Pi, LED and USB loads. Leave the spare J3 group and U6 unpopulated. |
| Service | Lift the cover to reach the controller. Keep distinct firmware, safety accessories, calibration and USB recovery leads | Original Micro-B and separate safety/buzzer. Pro USB-C, underside card and POWER, extra CAN and two extra outputs. Reserve a CAN path if an external Pro safety switch is needed. |

### Package and access

Follow the [M4 placement and printed cradle](dock/README.md). Install the module with a −33 mm shift along X. The vehicle interface stays on the 50 × 76 grid. The four new cradle holes are separate. Keep +X forward, +Y left, +Z up.

Use the six-pin controller serial outlet toward −Y, drive leads toward +Y and power toward the rear as routing targets. Verify board arrow, real port positions and attitude after rotation on both versions. Relearn orientation and calibration before any motion. The current blocks bound selected plugs. The dual-row header, USB extension joints, SH4 bend, complete CSI loop, dock, seals and withdrawal sweeps need real dimensions. The 0.1 mm case seams and screw caps illustrate splits. They do not establish printable clearance or fastening.

Fit the Pi, lens and light guides to the sole first. Latch CSI before lowering the carrier and verify full header engagement. Seat the controller without loading the Pi socket. Connect and secure both board cables and the optical heads before closing the face. Route protected feeds through the rear, drive leads through the side. Capture cable pulls on the structure. For recovery isolate drive, remove external feeds and peer leads, then open the cover. Remove the controller if needed to reach its card. Keep the physical drive cutoff accessible.

## Lighting and localization

* **Front** reserves two [AA4040VWD1S](https://www.kingbrightusa.com/images/catalog/spec/AA4040VWD1S.pdf) white right-angle sites at X90, Y ±29 facing +X into 19 × 4.2 diffusers. GPIO13 on J1.33 selects this bank. Use it for human visibility. Visible light adds no detail to thermal imagery. No IR flood.
* **Floor** reserves four [AA3528VWD1S](https://www.kingbrightusa.com/images/catalog/SPEC/AA3528VWD1S.pdf) sites at X61 and 81, Y ±22. GPIO18 on J1.12 selects this bank. Four Ø6.4 × 25.05 guides put light beside the lens without wires or a second board. Use opaque sleeves, a matte lens well and diffusing ends. Confirm coupling, glare, floor shadows and self-heating. Aim the rear pair of diffusers forward to avoid spine shadow in the tracking area. Use steady light during exposure.
* **Supply** branches from protected SYS_5V before the depth shunt. Each emitter gets its own resistor. One low-side N-MOSFET per bank, specified at 2.5 V gate drive, with a 1 kΩ gate resistor and 100 kΩ pull-down as starting values. At 5 V, assumed 3 V forward drop and 220 Ω, estimate 9.1 mA each, 18.2 mA front and 36.4 mA floor, about 0.27 W together. Check worst-case forward drop, current at rail limits, boot bias, brownout, thermal rise and emission before fixing values. GPIO only drives the gates.
* **Motion** uses the floor lens at local X70, installed X37, Y0, Z147.8. The full level 66° × 41° view spans about 192 × 111 mm. Track only the forward half after undistortion, about **192 × 55 mm** from X37 to 92.3. This keeps at least 5 mm nominal X separation from the potential chassis shadows. Verify the mask using real imagery and retain margin for alignment. At 640 pixels across, 0.30 mm per pixel is the ideal sampling. At 0.786 m/s, one pixel of translation takes about 380 µs. Test blur, rolling shutter and light uniformity. At 10° nose down the optical axis hits X15.9, a 21.1 mm apparent shift from rotation alone. Correct rotation and lever arm using timestamped attitude. Reject bad texture, specular floors, uncertain height, stale timing and excessive tilt. Report invalid estimates explicitly.

## Wheel monitoring without a servo change

**Reserve two protected digital inputs. Omit the readers initially.** The optional [two-color print and three-cycle sample](dock/README.md#printed-encoder) fit the M4 wheel-d inboard lip. Keep the reader on a removable vehicle bracket.

1. Verify actual PETG reflectance with the sample. Test seam alignment and runout with the full wheel only after qualification.
2. Aim the reader at R119.1. The M4 nominal gap from Y ±95 to the inboard lip is 13.4 mm. Verify the [reader](https://wiki.dfrobot.com/sen0017/) and shaded bracket before adding any dependencies.
3. Propose J5 left to GPIO5 / pin 29 and J6 right to GPIO6 / pin 31. Use protected 3.3 V, return and one conditioned input per side with bias, series resistance, hysteresis and transient protection. Verify the [stock digital cable](https://www.dfrobot.com/product-124.html), pin order and plug envelope before selecting keyed headers. Reject 5 V at GPIO. Keep J5/J6 distinct from the servo leads. Reserve the pins even if the connector needs to move.
4. Count one rising edge per pair with monotonic timestamps. At 24 pairs per revolution, nominal travel is 32.2 mm per edge on Ø246 wheels. Expect 4 Hz at 10 rpm and 24.4 Hz at 61 rpm. Compare against a known turn count before calibration. Missed, stuck and stale inputs mean unknown. One channel gives speed magnitude only. Wheel slip breaks the distance estimate. Use the floor camera to cross-check, never to certify a stop.
5. Keep control independent of Linux. Leave Pixracer outputs 5/6 free. A future direct [RPM input](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_RPM/RPM_Pin.cpp#L28-L38) would require qualified wiring and input setup. The examined driver rejects intervals of one second or longer, so a single magnet misses most of this servo's range. Even 24 pairs have that limit at 2.5 rpm. The proposed Pi counter can report its own age. [Signed wheel encoders](https://ardupilot.org/rover/docs/wheel-encoder.html) would require A/B signals per wheel and additional inputs.

## Standard connections and battery deferral

Use preterminated leads by function. Keep four internal interfaces, one straight GH6 serial lead, one SH4 range jumper, one directional USB OTG lead and one CSI ribbon. No custom Pixracer board or extra battery socket. The [connection schedule](interfaces.csv) and [controller table](../hub-r06/package/controllers.md) give port ownership.

| Connector | Assignment | Constraint |
|---|---|---|
| J4 JST-GH 6 ↔ TELEM2, Pro U3/T2 | FC pin 2 TX → R6 → Pi 10, FC pin 3 RX ← R5 ← Pi 8, 6 GND. Isolate 1/4/5 | 3.3 V UART. Pin 1 may be live. Pro's four-pin Telemetry is a different port. Label both cable ends and separate routes from POWER. Test each unpowered peer. |
| Existing Pixracer POWER JST-GH 6 | 1+2 regulated 5–5.5 V, 3 current, 4 voltage, 5+6 returns | Keep 3/4 open until a matched 3.3 V-domain analog module is qualified and calibrated. Voltage/current ADC parameters A 2/3, B 14/15. Never connect raw 3S here. Identical shell to J4 with incompatible pinout. |
| Pi Micro-B PWR IN and data | Separate protected 5 V, plan 2.5 A capability including peripherals. Data port to J8 by OTG lead, TOPDON directly on J7 per [USB pin plan](dock/ports.csv) | Confirm [supplied adapter](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo_User_Manual.pdf#page=9) and plug geometry. Use the [mini 22 to standard 15 CSI ribbon](https://www.raspberrypi.com/products/camera-cable/) for the lower camera. |
| J2 JST-SH 4 | 1 GND, 2 switched 3.3 V, 3 SDA, 4 SCL. GPIO27 enable, GPIO17 mux reset. U3 at 0x70, channel 0, head 0x29 | Confirm jumper polarity and bus pull-ups. Invalidate on failure, isolate, retry once, flag unavailable. |
| Servo leads | OUT1 left and OUT2 right with returns. Feed each JR positive and return separately from protected 4.8–6 V actuator rail | No servo current through the carrier or controller. Verify actual neutral, logic threshold, simultaneous stall/transient load, regulator and cutoff. [Power requirements](../installation.md) |

Defer battery telemetry only. Identify the pack, protection, undervoltage behavior, fusing and independently latched drive cut before operation. Keep power readings unavailable without a calibrated monitor. Require neutral, disarm and deliberate re-enable after lost or stale command, expired return telemetry, wrong robot selection or loss of a required view. Test Pi reset and serial failure independently. See the [control contract](../control.md).

## Verification and next release gates

* [Dock evidence](dock/screen.json) covers the M4 installation and the revised optical gauges. The new carrier has cable relief, four Ø2.9 camera holes and the port reservations. USB circuitry remains pending.
* [KiCad core](Hub.kicad_sch) checks cover [18 fitted parts](core-base-bom.csv), eight omitted parts and [137 contacts](core-pin-map.csv). Pins 12/29/31/33 remain NC. The six LEDs, two drivers and J5/J6 are **proposed**. No new lighting or wheel circuits have been routed. Complete these only after verifying the optics and plug envelopes. Repeat ERC, DRC, schematic parity, STEP fit and assembly review after layout.
* For the second copy, stock shows one additional Pi and one additional thermal camera needed for simultaneous use. Two floor cameras are missing. Check the two depth heads, cards, sensors, adapters, safety kits, regulators and leads against stock. Roller still needs a second matching drive. [Inventory](../inventory.csv) separates these from optional readers. No purchases or fabrication.
* First verify TOPDON seating, CSI and Pi host compatibility together, then actual mounting grid, header insertion, service path, positive restraints and antenna clearance. Verify loaded center of gravity and passive restoring torque with pack installed. Qualify power and fail-safe operation before motion. Validate both image streams, Wi-Fi latency, floor exposure and thermal drift together.

Run `py -B dock/check.py` for the current geometry. The original `validate.py` and `check_core.py` retain the pre-dock evidence. Use `py -B ../check.py` for the historical vehicle bindings.
