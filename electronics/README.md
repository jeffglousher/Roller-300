# Roller 300 electronics

**R09 is the active design.** The board supplier delivers two fully soldered carriers, including every fitted connector and USB shield tab. At home, 3D print the housing and mounts, install the Pi and Pixracer and plug in the cameras and harnesses. No soldering or crimping at home. Use one carrier design and common housing for the original Pixracer in unit A and the mRo Pixracer Pro M10064C in unit B. Verify each controller's mounts separately. Keep drive power, protection and the replaceable vehicle adapter on the vehicle side.

[Home assembly](hub-r09/assembly.md) · [PCB assembly](hub-r09/factory.md) · [Carrier and cost review](hub-r09/README.md) · [Assembly views](hub-r09/review.html) · [Two-unit parts](hub-r09/components.csv) · [Controller differences](hub-r06/package/controllers.md) · [KiCad board](hub-r09/Hub.kicad_pcb) · [Connections](hub-r09/interfaces.csv) · [Inventory](inventory.csv) · [Control contract](control.md)

## First build

[Power architecture](hub-r09/power.md) · [Interactive power paths](hub-r09/power.html) · [Test register](hub-r09/power-tests.csv). The removable brain requires PI PWR and FC POWER. The Pi powers its USB host, CSI and the carrier. The vehicle supplies the actuators separately.

| Function | Selected hardware and responsibility |
|---|---|
| Drive | One Pixracer on isolators per unit. It owns custom control, mixing, arming, command expiry and neutral. Retain separate protected actuator power and physical drive cutoff. |
| Operator | Robot Studio on Windows over Wi-Fi to the Pi Zero 2 W. The Pi translates fresh intent and returns telemetry over one straight J4 to TELEM2 lead. Robot Studio currently simulates the robot. Its physical link still needs implementation and fault testing. |
| Forward sensing | Owned TOPDON TC002C Duo directly in J7 with a short OTG jumper from the Pi data port to J8. One Adafruit 6574 VL53L7CX on J2 below it. Two side-emitting white lamps at the front edge. Verify the routed USB pair on the chosen stack before fabrication. |
| Ground tracking | Camera Module 3 Standard on CSI facing down. Four white floor LEDs on one normally off circuit. Estimate travel only after testing exposure, camera timing and pitch compensation. |
| Local sensing | HDC2080 for enclosure temperature and humidity. INA219 for the depth supply. Use Pixracer motion data. |

The [design methodology](design-methodology.md) specifies Pixhawk DS-009 for vehicle interfaces and 3.3 V Qwiic for local I²C. See [what the carrier connects](hub-r09/README.md#what-the-carrier-connects) and the [cable list](hub-r09/cables.md). Keep the straight JST-GH six-pin telemetry cable captive and route the separate analog POWER lead from the vehicle. These plugs fit the same sockets but have different pin assignments. Give both servos independent signal paths and protected power branches. The Pi has its own feed.

Leave the second range port and accelerometer unpopulated. Reserve two inputs for optional wheel readers. Omit a second controller PCB, extra radio and IR flood. Keep analog battery telemetry on the existing Pixracer POWER port and defer its monitor. Earlier designs are archived locally. R05 supplied the checked electrical core. R09 retains the M5 interface, puts the Pi and every fitted part on top, moves one bridge fixing and supersedes the R08 assembly and cost assumptions. At home, plug both Micro-B leads and the camera ribbon into the Pi before seating it and fitting the printed bridge.

## Fit decision

Use the [native harness model](hub-r09/harness/Harness.limo) for the updated depth head, bracket, cover and cable routing. Its [review record](hub-r09/harness/check.json) supersedes the original depth-board position and front opening. The [earlier seated model](hub-r09/installed/Dock.limo) retains the original board and controller datums.

The [seated assembly](hub-r09/installed/Dock.limo) uses the original R07 dock frame. The complete gauge with camera rise measures 102.35 × 94 × 82.2 mm. On [M5](hub-r09/fit.json) translate the hub 33 mm aft. Four shallow recesses give the servo heads 2 mm nominal clearance. The vehicle holes are X −29 and 21, Y ±38. The camera rails use their own four M2.5 holes. Keep the forward half of the floor view for tracking. Refer to the [R09 pin map](hub-r09/pins.csv) and [lighting requirements](hub-r09/README.md#lighting).

**Hold fabrication.** Verify the TOPDON USB shoulder, offset lens, Pi capture and real cable routing. The nominal wheel margin is 1.53 mm. Check loaded clearance before freezing the cover. The single-sided assembly uses four copper layers and routes USB, both PWM banks and optional wheel inputs. Keep J5, J6, R18 and R19 unfitted. Verify the USB stack, current limit, reverse LED apertures and assembly process before release. The earlier two-color M4 optical wheel and coupon studies are historical. Recheck the track against the K3 wheel before selecting a reader.
