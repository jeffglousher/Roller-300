# Roller 300 electronics

**2 January 2027 · Start with [Roller 300 Current](current/README.md).** Build one small two-wheel robot with what is already at home. Target zero new purchases. Use the original Pixracer and its working ESP-01 link to Robot Studio first. The link supports observation and limited inspection. Driving still needs development and testing.

**[Roller 300 Future](future/README.md) is parked.** Revisit the reusable Pi carrier, separate power PCB, dock and sensor package after learning from Current. Keep the designs available without committing to either board or a battery.

[Stock record](inventory.csv) · [Unpowered twin drive](../design/roller-k39/README.md) · [Controller design history](control.md)

The stock record covers several generations. Quantities matching the original vehicle BOM include placeholders. The Current checklist governs the first prototype. The bench work in `pixracer-usb/` is maintained separately in the local checkout. Neither phase has a powered drive or fabrication release.

<details>
<summary>Historical R09 assembly and fit assumptions</summary>

The following is a previous build plan. Use the phase pages above for decisions. R10 supersedes the R09 wheel input population. The live PX4 observation work supersedes the earlier simulation-only status.

**[K19 integration review · 30 December 2026](stack-audit/README.md)** · [Native fit study](stack-audit/K19-fit.limo) · [Historical purchasing assumptions](cost-review/pcbway/README.md). The inventory, earlier harness sheets and costing records include older revisions. The rear battery and its C1 plug reservation intersect K19. No fabrication or powered operation is released.

**R09 assembly assumptions.** The board supplier delivers two fully soldered carriers, including every fitted connector and USB shield tab. At home, 3D print the housing and mounts, install the Pi and Pixracer and plug in the cameras and harnesses. No soldering or crimping at home. Use one carrier design and common housing for the original Pixracer in unit A and the mRo Pixracer Pro M10064C in unit B. Verify each controller's mounts separately. Keep drive power, protection and the replaceable vehicle adapter on the vehicle side.

[Home assembly](hub-r09/assembly.md) · [PCB assembly](hub-r09/factory.md) · [Carrier and cost review](hub-r09/README.md) · [Assembly views](hub-r09/review.html) · [Two-unit parts](hub-r09/components.csv) · [Controller differences](hub-r06/package/controllers.md) · [KiCad board](hub-r09/Hub.kicad_pcb) · [Connections](hub-r09/interfaces.csv) · [Inventory](inventory.csv) · [Control contract](control.md)

**I2 interaction draft** · [Four-mic voice bearing and 2.8-inch touch display](interaction-02/README.md) · [Options](interaction-02/options.html) · [KiCad schematic](interaction-02/Interaction2.pdf) · [Checks](interaction-02/checks.json). The USB array shares a proposed powered hub with thermal. The display reuses the spare B supply and I²C branch. Hub power, assembly fit and routing remain open. [I1](interaction/README.md) is superseded for planning. The R09 and E04 layouts are unchanged.

## Previous integrated build

**[E04 Rev G USB-C power board](power/rev-g/README.md)** is the current power draft. [Routed board](power/rev-g/Power.kicad_pcb) · [Schematic](power/rev-g/Power.pdf) · [Rear dock target](docking/side/README.md). One proposed A110B USB-C output supplies the board. It supplies PI PWR, FC POWER and two independently protected wheels. The Pi powers its USB host, CSI and the carrier. Keep the [Rev D and K12 study](power/usb-pd/README.md) for history.

Keep the [Rev C battery input](power/board/README.md), [power architecture](hub-r09/power.md), [battery diagram](hub-r09/power-trace.html), [tests](hub-r09/power-tests.csv), [mount](power/board/installation.md) and [cost estimate](power/board/cost.csv) as baseline records. Their XT30 input, cable assumptions and pricing apply to Rev C.

| Function | Selected hardware and responsibility |
|---|---|
| Drive | One Pixracer on isolators per unit. It owns custom control, mixing, arming, command expiry and neutral. Retain separate protected actuator power and physical drive cutoff. |
| Operator | The proposed Pi path uses Robot Studio on Windows over Wi-Fi to the Pi Zero 2 W. The Pi would translate fresh intent and return telemetry over one straight J4 to TELEM2 lead. This path still needs implementation and fault testing. |
| Forward sensing | Owned TOPDON TC002C Duo directly in J7 with a short OTG jumper from the Pi data port to J8. One Adafruit 6574 VL53L7CX on J2 below it. Two side-emitting white lamps at the front edge. Verify the routed USB pair on the chosen stack before fabrication. |
| Ground tracking | Camera Module 3 Standard on CSI facing down. Four white floor LEDs on one normally off circuit. Estimate travel only after testing exposure, camera timing and pitch compensation. |
| Local sensing | HDC2080 for enclosure temperature and humidity. INA219 for the depth supply. Use Pixracer motion data. |

The [design methodology](design-methodology.md) specifies Pixhawk DS-009 for vehicle interfaces and 3.3 V Qwiic for local I²C. See [what the carrier connects](hub-r09/README.md#what-the-carrier-connects) and the [cable list](hub-r09/cables.md). Keep the straight JST-GH six-pin telemetry cable captive and route the separate analog POWER lead from the vehicle. These plugs fit the same sockets but have different pin assignments. Give the wheels independent commands and one shared, protected drive supply with a physical cutoff.

Leave the second range port and accelerometer unpopulated. Reserve two inputs for optional wheel readers. Omit a second controller PCB, extra radio and IR flood. The [battery monitor draft](power/README.md) adds total current and bus voltage on the existing six-wire Pixracer POWER lead. The vehicle power PCB carries the sensing circuit. Earlier designs are archived locally. R05 supplied the checked electrical core. R09 retains the M5 interface, puts the Pi and every fitted part on top, moves one bridge fixing and supersedes the R08 assembly and cost assumptions. At home, plug both Micro-B leads and the camera ribbon into the Pi before seating it and fitting the printed bridge.

## Fit decision

Use the [native harness model](hub-r09/harness/Harness.limo) for the updated depth head, bracket, cover and cable routing. Its [review record](hub-r09/harness/check.json) supersedes the original depth-board position and front opening. The [earlier seated model](hub-r09/installed/Dock.limo) retains the original board and controller datums.

The [seated assembly](hub-r09/installed/Dock.limo) uses the original R07 dock frame. The complete gauge with camera rise measures 102.35 × 94 × 82.2 mm. On [M5](hub-r09/fit.json) translate the hub 33 mm aft. Four shallow recesses give the servo heads 2 mm nominal clearance. The vehicle holes are X −29 and 21, Y ±38. The camera rails use their own four M2.5 holes. Keep the forward half of the floor view for tracking. Refer to the [R09 pin map](hub-r09/pins.csv) and [lighting requirements](hub-r09/README.md#lighting).

**Hold fabrication.** Verify the TOPDON USB shoulder, offset lens, Pi capture and real cable routing. The nominal wheel margin is 1.53 mm. Check loaded clearance before freezing the cover. The single-sided assembly uses four copper layers and routes USB, both PWM banks and optional wheel inputs. Keep J5, J6, R18 and R19 unfitted. Verify the USB stack, current limit, reverse LED apertures and assembly process before release. The earlier two-color M4 optical wheel and coupon studies are historical. Recheck the track against the K3 wheel before selecting a reader.

</details>
