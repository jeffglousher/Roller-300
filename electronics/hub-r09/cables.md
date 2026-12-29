# R09 · Pixhawk wiring and cable selection

**Adopted for both hubs.** Use the [Pixhawk DS-009 connector standard](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-009%20Pixhawk%20Connector%20Standard.pdf) for the controller interfaces it defines and [3.3 V Qwiic](../design-methodology.md) for short local I²C leads. R09 remains a Pi carrier and makes no claim of Pixhawk autopilot certification. Keep all five fitted connectors. No new PCB, adapter, soldering, crimping or wire rearrangement at home.

## Two external power inputs

Use the [brain power requirements](power.md) for either build. Keep **PI PWR** at the Pi and **FC POWER** at the Pixracer. The Pi's USB data port powers J8 through the short internal lead. J7 supplies the camera. Neither is an external brain power input. Use independent PWM and signal ground pairs to the vehicle. Keep the continuous high-current actuator feeds on the vehicle side of the bypass harnesses.

## Four internal leads per hub

| Label | Endpoints | Preterminated lead to check first |
|---|---|---|
| T2 | J4 to original TELEM2 or Pro **U3/T2** | Straight 1:1 JST-GH 1.25 mm, six positions. Check the Pixracer kit for [MRC0206](https://store.3dr.com/mrc0206-6-pin-jst-gh-to-6-pin-jst-gh/) before buying. Trial length 150 mm. |
| DEPTH | J2 to Adafruit 6574 CONN4 | [Pololu 5524](https://www.pololu.com/product/5524), 3.3 V Qwiic, JST-SH 1.0 mm, four positions. Trial length 160 mm. Verify the supplied bundle fits without squeezing it. |
| USB HOST | [Pi USB data port](https://www.raspberrypi.com/documentation/computers/zero.html) to J8 | Directional Micro-B OTG jumper, host end at Pi. Check the [StarTech UUUSBOTG8IN](https://www.startech.com/en-us/products/uuusbotg8in) 8 inch candidate for boot fit, slack and camera load. |
| FLOOR | Pi CSI to Camera Module 3 Standard | [Raspberry Pi camera cable](https://www.raspberrypi.com/products/camera-cable/), Mini 22 to Standard 15, 200 mm trial. Reject display cables. |

J1 mates directly to the Pi header. The TOPDON plugs directly into J7 with its weight on the cradle. Both LED banks and local sensors are already on the carrier. Keep these four leads captive when exchanging the hub. Check actual lengths, bends, latch access and strain relief with each controller and the cover fitted. The [fit study](fit.json) checks rigid plug envelopes only.

## Cable routing in the printed housing

[Revised Limo model](harness/Harness.limo) · [Controller and cap](harness/installed.png) · [Tie points](harness/restraints.png) · [Depth sockets](harness/depth.png) · [Edge crossing](harness/route.png) · [Native checks](harness/check.json)

The revised parts keep the carrier datum and the outer envelope. Dimensions below are nominal millimetres in the seated hub frame. The cable paths are estimates between wire exits. The views show rigid gauges. Confirm real housings, wire sections, bends, lacing and extraction before printing a full set.

* **T2 and FC POWER.** Two lacing shelves on the [rear panel](harness/Back.step) capture the telemetry lead above the controller. The straight segments through the assumed tie centres total 102.2 mm before bends. Keep the service loop between these shelves. Feed POWER through its own 14 × 7.5 opening and lace it to the lower tongue. Pi power uses the other opening. Route the two servo branches through the raised side exit. Verify flex and latch access with both controllers.
* **DEPTH.** Route under the servo leads to the tab on the [right guide](harness/Guide1.step), behind the thermal camera. Turn around the board through the 12 mm wide recess at X56–68 in the [cover](harness/Cover.step). This increases nominal edge clearance from 1.5 to 2.5 mm and leaves 1.5 mm of wall. Keep clear of the X70 deck post and both light guides. A candidate centreline measures 100.85 mm before a service loop. Check the real cable relaxed through this gap. Do not force it or modify the crimps.
* **Depth head.** The [Adafruit Rev B board](https://github.com/adafruit/Adafruit-VL53L7CX-Time-of-Flight-PCB/blob/main/Adafruit%20VL53L7CX%20rev%20B.brd) has two front-side SH sockets. Its CONN4 pads are ground, supply, SDA, SCL. Map board X to −Y and board Y to −Z, with CONN4 exiting toward +Y. The earlier 0.6 mm gap could not take a [2.9 mm side socket](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf#page=3). Move the depth board 3 mm aft and 0.715 mm up. The new [positive](harness/Depthstop1.step) and [negative](harness/Depthstop-1.step) stops support it while leaving room for the exit. X1 stays at Z160.8. Check both plug bodies and the 0.41 mm nominal clearance to the rearward ends of the X87 screw stems.
* **Optical path.** The [front mask](harness/Face.step) has a 14 × 15.4 mm opening. Projecting the full 3 × 6.4 mm rotated sensor package through the 4.5 mm setback with the [ST collector exclusion angle](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf#page=4) of 74° gives 2.11 mm horizontal and 1.11 mm vertical margin per side. This is an axial screen. Test all zones for clipping, reflections, orientation and bias with the actual module and both light banks.

The 868-feature derivative retains the 144 original bodies and adds three connector gauges. Limo replay reported no intersections in 267 nearby pairs involving the changed parts. The original [fit record](fit.json) covers the previous front sensor and aperture. Recheck the physical fit, cover movement, latch travel and cable pull before release. The four lacing points take soft ties through paired slots. Select ties under 3.6 mm wide and 2 mm thick, with clearance for printing. Keep their closures out of the camera and plug envelopes.

## Two six-pin plugs with different jobs

**A POWER plug in J4 could put regulated supply voltage on the Pi receive path through R6.** Use distinct text labels at both ends. Retain T2 inside the hub. Give FC POWER a separate captive route from the vehicle and restrict the free lengths so the two leads cannot reach the wrong sockets. Verify with both controllers, including underside POWER access on the Pro. If either can still reach, add a printed port guard before enclosure release. The GH latch alone cannot prevent a swap.

| Pin | Controller TELEM2 | R09 J4 on the same pin | Separate controller POWER |
|---|---|---|---|
| 1 | 5 V, potentially live | Unconnected | Regulated positive |
| 2 | TX | R6 → Pi RX, J1.10 | Regulated positive |
| 3 | RX | R5 ← Pi TX, J1.8 | Analog current sense |
| 4 | CTS | Unconnected | Analog voltage sense |
| 5 | RTS | Unconnected | Return |
| 6 | Ground | Ground | Return |

**T2.** DS-009 rev 0.1.0 p. 5 places the TX/RX crossover on the peripheral. The [carrier nets](pins.csv) implement it. Use all six straight conductors, no crossed serial lead. R5 and R6 are 1 kΩ series resistors. They provide neither voltage conversion nor galvanic isolation. Keep 3.3 V logic, common signal ground, no hardware flow control and separate power. The existing SERIAL2 MAVLink 2 plan stays unchanged. Check both power sequences and unpowered-peer backfeed.

The [original pinout](https://docs.px4.io/main/en/flight_controller/pixracer) and [mRo M10064C wiring sheet](https://docs.mrobotics.io/assets/PRP_visual-datasheet-7d9beca3.jpeg) identify the six-pin ports. On the Pro use **Serial 2**, avoiding the four-pin FrSky socket marked **Telemetry**. The [mRo kit list](https://docs.mrobotics.io/autopilots/pixracer-pro) lists two MRC0206 cables. Actual contents, lengths and continuity remain unconfirmed. Use the diagram for the received revision.

**FC POWER.** Keep the DS-009 analog POWER assignment on the Pixracer. Use both positive and both return conductors. With monitoring deferred, require pins 3 and 4 electrically open at the source. A six-wire stock cable is fine if the source leaves those positions unconnected. If a monitor drives them, qualify both 0–3.3 V signals and their calibration before mating. Disabling monitoring in firmware does not disconnect the pins. No raw battery feed here.

- [DS-009 pp. 8–9](https://raw.githubusercontent.com/pixhawk/Pixhawk-Standards/master/DS-009%20Pixhawk%20Connector%20Standard.pdf#page=9) specifies a nominal 5.3 V source with at least 2.5 A continuous capability. Check 5.0–5.5 V at the [original](https://ardupilot.org/rover/docs/common-pixracer-overview.html) and [Pro](https://ardupilot.org/rover/docs/common-pixracer-pro.html) inputs including drop and transients.
- [JST rates GH at 1 A with AWG 26](https://www.jst-mfg.com/product/index.php?lang=2&series=105). Even ideal sharing of 2.5 A would put 1.25 A through each positive and each return. **No 2.5 A harness rating is assumed.** Verify wire, crimp, current sharing, protection and temperature rise against actual controller and peripheral loads. Keep Pi and servo loads off this lead. Full DS-009 power compliance remains unproven.
- Identify the owned regulator first. If a prewired analog monitor is needed later, [Holybro PM02 V3](https://holybro.com/products/pm02-v3-12s-power-module) is a candidate for 3S with preinstalled XT60 and a GH lead. Check pack fit, polarity, scaling and the lead first. Its 5.2 V, 3 A maximum listing does not establish continuous harness capacity. Exclude the [digital PM02D](https://holybro.com/products/pm02d-power-module) for these analog inputs. No module selection or purchase is implied.

### Six-pin lead reach

[Annotated controller view](views/index.html) · [Native views 18–21](views/ports/Ports.limo) · [Reproduce the screen](views/check_ports.py)

**Keep both ends of T2 captive.** The trial 150 mm lead has 47.8 mm beyond the 102.2 mm model path before bends and strain relief. Keep the loop between the two upper restraints. If slack can slide through either restraint, the model gives no assurance against a swap.

| Last restraint | Straight to intended wire exit | Straight to nearest wrong exit | Extra length to reach the wrong point |
|---|---:|---:|---:|
| Upper, carrier end | J4 · 20.76 mm | POWER · 30.31 mm | 9.55 mm |
| Upper, controller end | T2 · 12.37 mm | POWER · 51.65 mm | 39.27 mm |
| Lower, supply feed | POWER · 14.53 mm | J4 · 34.15 mm | 19.62 mm |

These are straight-line estimates for the seated **Pro** gauges. The calculation uses the trial T2 wire exits and restraint centres, the centre of the rear face of the POWER plug gauge and a nominal supply centreline 1.5 mm above its tongue. Calculate differences before rounding. The smallest difference of 9.55 mm gives a reason to restrain the wire. A physical test must determine whether a plug can actually mate. Wire stiffness, boots, tie slip, latch travel, plug rotation and controller removal can change the result.

Before power, try each disconnected end against every unintended six-way socket with the actual leads, the cover off and the controller seated and lifted. Repeat on the original controller. Include other accessible six-way sockets such as GPS. Reject any unintended engagement or strain on a right connection. If the restraints cannot prevent a swap, add a captive keyed guard over POWER and repeat before release. Keep the guard removable for service with power disconnected.

## Vehicle connections and future expansion

| Label | Rule |
|---|---|
| PI PWR | Protected 5 V to the Pi PWR IN Micro-B port. Retain the separate 2.5 A design allowance and verify voltage under combined loads. Mark the similarly shaped OTG plug at the Pi. |
| OUT1 / OUT2 | Preserve the [INJS035-360 JR leads](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc). Use two independent PWM signals with ground returns. A pair of [single-servo receiver bypass harnesses](https://nsdrcscaleparts.com/products/receiver-bypass-harness-dual-servo-dual-bec) is a stock candidate. Check connector orientation, separate switched servo positive, independent channels, shared signal reference and peak ratings. Reject a signal-splitting Y cable. No servo current through either compute board. |
| SAFETY / SERVICE | Retain the original switch/buzzer harness and Micro-B service lead. Pro uses USB-C and a separately qualified CAN safety switch if required. Preserve the physical drive cutoff for both. |
| CAN | Prefer the Pixracer's existing port for future vehicle peripherals. DS-009 GH4 order is 5 V, CAN_H, CAN_L, ground. Require a twisted data pair, endpoint termination, verified supply budget and supported protocol. No new CAN hardware on this carrier. |
| Local I²C | J2 uses [QT](https://learn.adafruit.com/introducing-adafruit-stemma-qt/technical-specs) order ground, switched 3.3 V, SDA, SCL for the [6574](https://learn.adafruit.com/adafruit-vl53l7cx-time-of-flight-distance-8x8-pixel-camera/pinouts). DS-009 I²C uses GH4 in the order 5 V, SCL, SDA, ground with 3.3 V signals. Converting J2 would change power, pin order, footprint and the sensor lead. Keep the two buses separate. GH4 CAN and GH4 I²C are also incompatible. |
| Wheel inputs | J5/J6 stay unpopulated. Their three-pin GPIO assignment is private to Roller. Choose a matching preterminated sensor interface before populating either. |

## Acceptance before use

1. Compare [board checks](checks.json), [fitted parts](bom.csv) and [pin map](pins.csv) against these endpoints. The factory installs J4 BM06B-GHS-TBT and J2 BM04B-SRSS-TB.
2. For disconnected leads, verify pin numbers at both ends, end-to-end mapping and absence of shorts. Reject reversed, crossed or unidentified leads. Check both controller installations for misconnection, plug clearance and cover removal. Keep drive power disconnected.
3. Release only after the actual supplies, protected harnesses, telemetry in both directions, camera loads, stop behavior and [system checks](assembly.md#system-checks-after-design-release) pass. No physical tests or vendor submissions have been made.
