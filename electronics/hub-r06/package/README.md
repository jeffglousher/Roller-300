# R06 · Removable vehicle computer and sensor assembly

> Archived geometry. [R07](../../hub-r07/README.md) supersedes the tray, mounting datums, LED allocation and plug clearances below.

**Two copies of one assembly.** Build A around the owned original Pixracer and B around the owned mRo Pixracer Pro M10064C. Each gets the same Zero 2 W, one R06 PCB, the same printed tray and optical frame. Change the controller fastener set, service cable, safety accessory and firmware profile. Keep vehicle power, drive cutoff and the mating bracket with the vehicle. **Engineering review only. Hold PCB manufacture, printing and operation.**

[Interactive review](review.html) · [Native package](tray/Package.limo) · [Controller compatibility and pins](controllers.md) · [Two-unit component register](components.csv) · [PCB parts per unit](../core-base-bom.csv) · [Full wiring](../interfaces.csv)

## What each package provides

| Owner | Shared function in A and B | Evidence and remaining work |
|---|---|---|
| [Robot Studio](../../../../robot-lab/README.md) on Windows | Operator controls and display | Local source describes simulation. No live Roller device, measured feedback or thermal overlay is established. Add one explicit physical target and return channel inside the existing cockpit. |
| [Pi Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) | **Only Wi-Fi endpoint** on each robot. 2.4 GHz, 512 MB RAM. Timestamp observations and forward fresh operator intent to the controller. | One paired operator per robot. No direct connection to actuator PWM. Qualify antenna clearance, latency, memory, temperature and throughput under simultaneous USB, CSI and Wi-Fi load. |
| Pixracer with ArduPilot Rover | Custom drive, left/right mixing, attitude, arming, command expiry, failsafes, logging and outputs. | Boards supported in published targets. Installed firmware and custom behavior unverified. Test loss of host, Pi and UART separately. Pro adds capacity without changing the Pi interface. |
| [R06 core](../Hub.kicad_sch) | 40-pin bottom socket, J4 serial, switched 3.3 V depth port J2, mux reset, enclosure temperature and humidity, range-supply voltage and current | Schematic and copper checked. HDC2080 and INA219 cannot report pack charge, wheel current or Pi core temperature. Keep vent open. Verify sensor accuracy and shunt calibration. |
| [TOPDON TC002C Duo](../../thermal.md) | Forward thermal image via flexible OTG host chain from the Pi data port | One camera confirmed. Manufacturer lists Windows, iOS and Android. Community Linux work is preliminary. Prove USB enumeration, reconnect, frame age, temperature decoding and concurrent operation on this Pi. No other USB host port remains. |
| [Adafruit 6574](https://www.adafruit.com/product/6574) | One forward VL53L7CX depth head below thermal. I²C on J2. | 8 × 8 distance samples. Wide front coverage has blind corners. No side or rear coverage. Treat stale data as unknown. No certified collision protection. |
| [Camera Module 3 Standard](https://www.raspberrypi.com/products/camera-module-3/) | Downward view via CSI and mini-to-standard ribbon. Estimate floor motion using timed attitude. | Ideal footprint about 153 × 88 mm. A 10° pitch alone moves its center about 21 mm. Test texture, blur, scale and pitch correction. Neither controller supplies measured wheel speed. No absolute location or forward RGB view. |
| Floor illumination | Four underside white LEDs on one normally off channel, independent of the thermal camera | Locations modeled. LED current, driver, bias, routing and thermal test pending. GPIO18 on J1.12 is NC in the present [pin map](../core-pin-map.csv). Four 220 Ω branches would draw about 36 mA at 5 V with 3 V LEDs. Recheck worst case before selection. |
| Vehicle dock | Retained rail protection, power module, two actuator channels and returns, deliberate drive disconnect, vehicle-specific bracket | Wheel geometry, supply, actuator polarity, gravity return, stop distance and calibration belong to each host. No assumption that other vehicles use Roller's 3S pack or drive. |

**Control path.** Robot Studio sends fresh, addressed manual intent over Pi Wi-Fi. The proposed Pi service owns TELEM2 and translates to MAVLink 2. The Pixracer applies its own limits and mixing, and returns observed state. Accept a command only for the selected, armed vehicle. A simulated tick, camera thread or reconnect cannot renew control. Stop on expiry or loss of a required view. Restore motion only after neutral and deliberate rearm. [Command and telemetry contract](../../control.md)

## Physical boundaries

* **Inside the module** use one 1:1 GH6 link, one SH4 cable, one USB adapter chain and one CSI ribbon. Keep sensor wiring attached during removal. Mount the Pi by its four holes and support the R06 board with spacers. Keep the optical hardware off the header and USB plug. Replace two separate vehicle towers with two integrated fork pedestals.
* **At the vehicle** unplug Pi PWR IN, controller POWER, actuator signals and returns, plus any remote switch/CAN connection. The four dock holes are mechanical. There is no blind-mate electrical connector. The drive isolation control stays reachable with the module installed.
* **Power** enters through separate protected feeds. Reserve 5 V at 2.5 A supply capability per [Pi](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf), including its peripherals. Both controllers specify 5–5.5 V at POWER. Monitor current and voltage inputs are analog. A matched module and per-unit calibration are required. The high-current drive rail bypasses the carrier and controller. The exact pack, BEC, fuse, peak current, wire gauge and cutoff hardware remain open. [Roller rail requirements](../../installation.md)
* **PCB allocation** keeps U3 on I²C address 0x70, U4 at 0x40 and U5 at 0x41. GPIO17 controls reset. Enable J2 using GPIO27, select channel 0 and check the head at 0x29. On bus failure invalidate data, isolate, power-cycle and retry once. Keep J3 and U6 groups unpopulated. No second radio, IR bank, marker bank, second custom controller board or alternate PCB.

## What is missing for two units

The [35-line register](components.csv) lists counts per installation and totals. A question mark means uncounted. Service items include a conditional CAN switch. Each vehicle needs its own adapter and compatible power if used simultaneously. The [inventory](../../inventory.csv) tracks vehicle stock separately.

* **Already accounted for** are one controller of each type, one Pi with header and one thermal camera. Check available cards, headers, grommets, safety accessories, cables and regulators before buying anything.
* **For simultaneous full sensing** allocate one more Pi and one more TOPDON, two Standard floor cameras and two 6574 heads subject to stock check. Share the owned TOPDON between unpowered fit trials and sequential qualification before duplicating it. Four owned TOF400C modules remain spares. Neither robot needs a flight-controller Wi-Fi adapter.
* **To make later** are two carriers and two printed support sets. [Core BOM](../core-base-bom.csv) quantities are per board. Double to 36 components including 34 top SMT parts and two bottom sockets. Lighting hardware is additional. Each build requires a floor ribbon, one telemetry and one depth jumper, and a verified thermal host chain. Wheel drives, battery and protection are separate vehicle inventory. The existing Roller inventory is short one matching drive and has no qualified power set.


## Compact mounting study

[Installed](tray/installed.png) · [Common tray](tray/tray.png) · [Exploded](tray/lift.png) · [Native checks](tray/study.json) · [Hole survey](survey.json)

The active Limo model has 356 features. **Open views 06–10.** 06 and 07 select the Pro or original outline, 08 isolates the tray, 09 separates the upper group by 32 mm for inspection, and 10 shows the underside. Views 01–05 retain the source geometry for traceability. Never export all bodies together. P08, old tower gauges, marker lights, old controller block and the unused variant are hidden in each installed view. No source chassis or earlier CAD was edited.

| Item | Current nominal dimensions in mm | Purpose or qualification |
|---|---|---|
| Lift-off assembly | 116.5 long × 115 wide × 98 high | X −34…82.5, Y −58…57, Z 118…216. Includes proxy optics and selected connector volumes. Cable loops, screws, covers, vehicle dock and service sweeps are additional. |
| Tray | 71 × 115 × 17 with 3 mm web | Preserves Pi, controller and optics coordinates. Width drops from P08's 160 to 115 by removing the chassis-specific end returns. Requires a new vehicle-side adapter. |
| Dock | 4 × Ø3.4, rectangle 50 × 58 | X −20/30 at Y ±29. Underside Z147. Trial M3 pattern. Keep tools and nuts accessible with the PCB installed. The dock needs its own fit and strength checks. |
| Zero 2 W | 4 × Ø2.9 on 23 × 58 pattern | Board seat Z158.5. Match GPIO engagement and check the carrier's four upper spacers, pin protrusion, antenna, card and CSI access. |
| Controller | 4 × Ø3.4 on 30.5 square | Center (4,37), seat Z158. Preserve +X vehicle forward. Trial M2.5 centered original set or M3 through Pro grommets with compression limiters. Isolation hardware may change the seat height. |
| Optical fork | Two integral pedestals to Z164, Ø3 at X43 and Y ±29 | Retain front fork and shoe axes at X73. Show the rear long-bolt path through the pedestal. Check washer faces, screw lengths, vibration and thermal cradle retention. |
| R06 board | 87 × 98 L outline | Same KiCad STEP for both. Provision for one 20 × 22 thermal plug opening. No second controller PCB. |

**Why 30.5 mm.** The [original mRo guide](https://docs.mrobotics.io/discontinued/pixracer-r15.html) lists 30 mm. [ArduPilot](https://ardupilot.org/rover/docs/common-pixracer-overview.html) gives 30.5. The [older Pro page](https://docs.mrobotics.io/autopilots/pixracer-pro.html) lists 31.5 and the [current D documentation](https://docs.3dr.com/autopilots/pixracer-pro/) gives 30.5. I sectioned the [original mesh](https://docs.mrobotics.io/models/mRo_PixRacer.stl) and [Pro mesh](https://docs.mrobotics.io/models/PixracerPro.STL). Their four hole centers give **30.5 × 30.5** on each, with about 3.25 and 4.10 mm bores respectively. Units inferred from board size. Neither mesh identifies the delivered board. The right-angle header is visibly present on the C photo and outside the Pro mesh span. The model reserves a separate exit for it.

A 31.5 square would shift each axis by 0.50 mm in X and Y, or **0.71 mm radially**. An M3 screw centered in a Ø3.4 tray bore has only 0.20 mm radial margin. A 30.0 square gives a 0.35 mm offset before tolerance on A. Measure both diagonals, centers, bores and grommet sleeves before deciding on hardware. Change the printed post coordinates if needed. Do not stretch grommets or drill the controller.

## Checks and open decisions

| Priority | Result | Next evidence needed |
|---|---|---|
| 1 · Electrical safety | Common three-wire serial path and independent feeds. Different safety and calibration profiles. | Check labels and levels with drive energy isolated. Confirm independent stopping, brownout recovery, PWM neutral and loss behavior on both. No shared parameter dump. |
| 2 · Physical fit | All 33 additional native solid pairs had zero interference. Intended seating contacts were retained. The provisional Pi power plug clears the tray by 1.85 mm versus 0.10 mm at P08. | The Pro POWER gauge has only **0.76 mm** to the tray and 0.86 mm to the Pi. The assumed exit direction, offset, height and lead bend are unverified. Measure and recheck both boards with mated POWER, UART, actuator, USB, card and case. |
| 3 · Thermal and optics | Only 3.5 mm remains under the thermal boot in the inherited bridge geometry. Four emitters leave one of 187 modeled level points fully shadowed. | Confirm a flexible sideways exit, CSI loop and clips. Measure real illumination and field of view. The old hood clashes. Use an open fixture until an appropriate guard exists. |
| 4 · Installation | Both tray configurations screen clear of 77 [M3](../../../design/modular-fit/README.md) body bounds seated and during the modeled 44 mm upward sweep. Nominal sightlines clear. | No adapter, thread, pack, cable sweep or closed-shell proof. Check load path, stiffness, port access, heat, antenna clearance and loaded center of gravity. Retire the old P08 removal margin for this package. |
| 5 · Performance | Native KiCad ERC, DRC, parity and 137-contact comparison pass for the 18-part core. Only the lighting locations are in mechanical CAD. | Prove simultaneous capture and stop latency before the LED circuit and final layout. Test textured and glossy floors and distinguish true travel from body pitch. |

The plug blocks are **space reservations**, with no claim to exact connector coordinates. Component height boxes cover only selected areas of each board. The checks cover inserted bodies against neighbors plus the historic source tests. They cannot certify a complete assembly. The earlier [rejected grid-snap trial](snap-rejection.json) displaced seven hole centers. The corrected model disables circle snapping and checks saved centers from the native history.

## Reproduce and continue

Run from the local checkout with KiCad 10. All recorded model and capture checks are offline. The optional survey command also requires the exact Pro STL identified in [survey.json](survey.json) at a local path.

```powershell
py -B electronics/hub-r06/check_core.py
py -B electronics/hub-r06/check_m3.py
py -B electronics/hub-r06/package/check.py
py -B electronics/hub-r06/package/survey.py 'C:\path\to\PixracerPro.STL'
```

[Model authoring](model.py) uses the installed isolated Limo client and the preserved R06 model. A new study requires a new output directory. Never overwrite the retained evidence. Package owner is Roller electronics. Keep the R06 set within 16 MiB until superseded by reviewed native evidence. No outstanding jobs, runtime changes, hardware operations or orders. Next design input is a measured pair of controller stacks and a plugged Pi and thermal assembly. Finalize the dock and cable paths before freezing the PCB.
