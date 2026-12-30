# Roller electronics design methodology

Adopted for R09 and subsequent Roller hubs, 28 December 2026. Prioritize reliability, then performance, then ease of assembly. Reduce cost by removing jumpers, adapter boards and assembly operations while keeping protection and service access.

## Use Pixhawk for vehicle connections

Use the Pixhawk connector and pin assignment for each supported vehicle function. Start with an existing Pixracer port before adding a connector to the carrier. Keep the single Qwiic exception inside the housing for the depth module. It stays plugged in when changing vehicles. Fit no general-purpose Qwiic expansion port. Keep proprietary pin assignments off Pixhawk connectors.

| Where the lead goes | Default | Design rule |
|---|---|---|
| Pixracer and vehicle peripherals | [Pixhawk DS-009](https://github.com/pixhawk/Pixhawk-Standards/blob/master/DS-009%20Pixhawk%20Connector%20Standard.pdf), locking [JST-GH](https://www.jst-mfg.com/product/index.php?lang=2&series=105), 1.25 mm | Follow the pinout for the specific function. Use straight six-way telemetry with TX/RX crossed at the peripheral. Reserve the controller's analog POWER input for a matched supply. Prefer the controller's existing CAN port for distributed devices with supported drivers. |
| Short I²C connections inside the removable hub | [3.3 V Qwiic](https://www.sparkfun.com/qwiic), four-way [JST-SH](https://www.jst-mfg.com/product/index.php?lang=2&series=231), 1.0 mm | One straight cable, pins 1–4 ground, 3.3 V, SDA, SCL. Connect only verified 3.3 V devices. Keep the leads inside and restrain them at the structure. |

Keep the native interfaces required by the equipment. The Pi plugs into a header socket, cameras use USB and CSI, and the servos use their own JR leads. Do not use a sensor connector for actuator power or introduce another general-purpose connector family. Leave future private GPIO pads unfitted pending a compatible sensor design.

### Why Qwiic for this build

The selected [Adafruit 6574](https://learn.adafruit.com/adafruit-vl53l7cx-time-of-flight-distance-8x8-pixel-camera/pinouts) already mates to J2 using a [standard four-wire cable](https://www.adafruit.com/product/4210). SparkFun, compatible [Adafruit STEMMA QT and Arduino Modulino](https://learn.adafruit.com/introducing-adafruit-stemma-qt/sparkfun-qwiic) devices share that mechanical interface and pin order. Treat a verified 3.3 V QT device as a Qwiic peripheral. Stock one cable type. Reject 5 V pull-ups and verify the power domain, address and bus load of each new module. A larger 2 mm sensor family or a Pixhawk I²C adapter would add a different harness without improving this connection.

Keep the depth lead short and fixed. Power down before disconnecting. Leave room to grip both sides of the housing, pull on the plug and secure slack away from moving parts. For exposed or frequently serviced links, use the appropriate locking vehicle interface. For CAN, verify protocol, twisted pair, termination and bus power.

## Power and fault boundaries

Keep [two protected power inputs](hub-r09/power.md) on the removable brain. Model all carrier and USB loads inside the Pi input budget. Qualify both logic inputs while the actuators run continuously at high load, then verify starts, reversals and power interruption separately. Additional actuators require a supported signal interface, stop behavior and a qualified external power path. Reserve no motor power pins or converter on the brain.

| Feed | Supplies | Keep separate |
|---|---|---|
| Protected PI PWR | Pi PWR IN, carrier logic and lights via J1, camera via the Pi USB host | No parallel feed through J4. Keep J8 VBUS separate from J1 on the carrier. |
| Protected FC POWER | Pixracer POWER input and qualified controller peripherals | Use both supply and return contacts. Qualify the whole harness. Use pins 3 and 4 for [scaled current and voltage](power/README.md). Qualify the source, shutdown and receiver limits before mating. |
| Protected, independently switched actuator rail | Both stock servo plugs directly on the [vehicle power board](hub-r09/power.md#vehicle-power-board) | Only PWM and signal return reach each controller output. Keep servo load returns on the actuator wiring. No servo positive on the controller or Pi. |

These are separate positive feeds with defined signal references. Keep the Pixracer and Pi alive when drive power is cut. Size protection, wire and contacts against real loads and transients. A regulator's output rating alone cannot qualify a cable. Retain the independent cutoff, fault feedback and deliberate reset.

## Review every connection

1. First eliminate the lead. Use a direct socket or onboard circuit where it saves wiring and stays accessible. The factory solders every fitted component, header and shield anchor. Buy preterminated leads. Home assembly uses printed parts, fasteners and plugs.
2. Record endpoints, pin numbers, supply, signal directions, part, length and quantity. Check the actual PCB pads, fitted BOM and cable continuity. Never rely on wire colors alone. Reject a swapped pinout even if the plug fits.
3. Keep identical plugs with different functions apart. Mark both ends and use separate routes, restraints or guards. Require an unpowered wrong-socket reach test in the installed and service positions. Protect each wire at the PCB edge, isolate cable loads from the controller and provide a service loop.
4. Recheck the assembled stack with both controllers. Verify connector engagement, removal sequence, optical paths, loaded clearance and vibration. Check power sequencing, unpowered backfeed, telemetry and fault recovery before enabling motion.

See the [R09 interconnect map](hub-r09/README.md#what-the-carrier-connects), [cable guide](hub-r09/cables.md), [pin map](hub-r09/pins.csv) and [home assembly sequence](hub-r09/assembly.md). Changes to this policy require updating the affected maps and checks together.
