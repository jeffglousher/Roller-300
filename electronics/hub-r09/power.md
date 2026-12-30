# R09 brain power

**Two vehicle feeds enter the removable brain.** The Pi feed powers the Pi, its USB host and the whole carrier. The Pixracer feed powers the controller and its qualified peripherals. Both controllers use the same arrangement. A physical drive cutoff removes power from the wheels while leaving both computers alive. Neither a battery lead nor a servo positive connection belongs on R09.

[Input and load review](power.html) · [Battery context](power-trace.html) · [Wiring](cables.md) · [Pin list](pins.csv) · [Calculations](power-budget.json) · [Acceptance](power-tests.csv)

**Design review only.** The power paths are checked against the KiCad files. The regulated sources, harness ratings, actual current, thermal behavior and power sequencing have no physical acceptance results. Source sizing and test targets below are design choices. No fabrication or powered operation is released.

## Vehicle power board

The [E04 revision C layout](../power/board/README.md) implements the three rails and battery monitor. [KiCad schematic](../power/board/Power.pdf) · [PCB](../power/board/Power.kicad_pcb) · [Assembly cost](../power/board/cost.csv). F0, the master, pack limits and the fail-off drive interlock remain external. E04 J4 carries positive out and back through the interlock. R09 J4 is telemetry on a different board. [E04 installation and protection](../power/board/installation.md) documents four one-shot fuses, hot-load limits and the external fail-off requirements.

Use **one factory-assembled board per vehicle**. The battery connects once through a pack fuse and accessible main disconnect. Fit the converters, PI PWR, FC POWER, two signal inputs and both JR servo outputs on this board. Keep R09 unchanged. Include the [analog battery monitor](../power/README.md) ahead of all converters. The existing POWER cable carries the measurements to the Pixracer. Rev C has no electronic trips. The [rated-load and reset review](../power/board/ratings.md) proposes two electronic wheel breakers with common shutdown and manual reset on the vehicle side. Keep the logic supplies independent of a drive trip.

| Function | Minimum implementation |
|---|---|
| Battery | One polarized 3S input. Protect against reverse polarity, excessive input voltage and pack undervoltage. Match the connector, limits and fuse to the identified pack and wiring. |
| Brain | One dual-output regulator with a separate output filter and protection for each feed. Keep the Pi and Pixracer voltage targets below. Shared silicon means a thermal fault can stop both computers. |
| Wheels | One drive regulator behind one physical, latching drive cutoff. Rev C targets 5.37 V before branch fuses. Route left and right commands separately to the two JR plugs. The board supplies both servo positives and both load returns. |

Route all converter inputs through [the sensing circuit](../power/Monitor.pdf). Provide FC_PG from the controller regulator alone. It must pull low while the rail is invalid. Check sequencing and require the [meter tests](power-tests.csv) on each build.

The [TI TPS54394](https://www.ti.com/product/TPS54394) feeds both logic outputs in revision C. Check simultaneous load, temperature, tolerance, ripple and cable loss before release. Its [automatic overload recovery](https://www.ti.com/lit/ds/symlink/tps54394.pdf) cannot provide a latched drive stop. Verify that loss of control inhibits drive through recovery until deliberate reset and rearm. Keep cutoff feedback. No independent wheel fault detection or automatic paired trip is assumed.

Size the drive regulator for both wheels running together. Check a single-output overload with a protected dummy load. The shared limit must protect even the weakest single servo lead. If it cannot, revise protection before release. Check each logic lead separately too. The pack fuse alone cannot protect the regulated outputs. See [P01, P03 and P11–P12](power-tests.csv).

## Vehicle connections for one brain

| External lead | Where it ends | Requirement at the module |
|---|---|---|
| PI PWR, protected 5 V class | Pi Zero 2 W Micro-B **PWR IN**, pin 1 positive, 5 return | Provide 2.5 A continuous capability for the whole branch. Target 5.10 V delivered under load. Rev C starts at 5.166 V nominal before F2. Verify both light-load overshoot and loaded drop against P04. Use a provisional 5.00–5.20 V operating window at the Pi and meet the stricter downstream checks below. Include wire loss, tolerance, ripple, starts and load removal. |
| FC POWER, independently protected | Pixracer **POWER**, locking six-position JST-GH | 5.0–5.5 V at the [original](https://ardupilot.org/rover/docs/common-pixracer-overview.html) or [Pro](https://ardupilot.org/rover/docs/common-pixracer-pro.html). Retain the [Pixhawk source target](cables.md#two-six-pin-plugs-with-different-jobs) of 5.3 V and at least 2.5 A continuous capability. Pins 1 and 2 positive, 5 and 6 return. Wire 3 to scaled discharge current and 4 to scaled bus voltage. Verify both before mating. E04 F1 is 1.5 A nominal. The 3 A converter rating does not qualify the GH harness or this fused output for 2.5 A. |
| OUT1 / OUT2, signals leaving the brain | Two preterminated signal pairs to the power board | One PWM and its ground reference per output. Omit both controller servo positive contacts. The [stock servo leads](cables.md#vehicle-connections-and-future-expansion) plug directly into LEFT and RIGHT on the power board. |

**One battery is compatible with two independent outputs.** Give each feed its own positive, matching return, fault protection and load budget. The grounds have signal connections between them. Keep heavy returns on the vehicle and verify ground shift and current in the signal returns. A broken power return must not redirect load current through J4, USB shields or PWM leads. Protect against reverse polarity, overvoltage, overload and battery undervoltage upstream. The carrier has no protection stage for the incoming Pi header rail. Neither 3S nor FC POWER belongs on the Pi.

Use preterminated leads and retain PI PWR and FC POWER separately in the rear cap. Make the supply label visible at both ends. The [restraint study](cables.md#six-pin-lead-reach) found that the two six-pin functions can be confused. Power pin 2 in the wrong socket would apply supply voltage through R6 to Pi RX. Verify wrong-plug reach with power disconnected on both controllers, including service positions.

**Controller allowance.** The supply rating alone does not qualify the GH cable. [JST GH](https://www.jst-mfg.com/product/index.php?lang=2&series=105) lists 1 A with AWG 26. Two ideal current paths would take 1.25 A each at 2.5 A. Never assign that current to the plug from the source target. Measure individual conductor sharing, heat and drop at the actual load. Derate the complete harness and protect its weakest element. Budget controller, SD, safety device and any bus-powered peripherals separately on each build. Leave expansion unallocated until measured. Keep analog telemetry unavailable until a matched 0–3.3 V source and per-controller calibration pass. No raw battery sense wires.

## Inside the module

The [Pi port guide](https://www.raspberrypi.com/documentation/computers/zero.html) identifies the two Micro-B ports. Keep both internal paths connected for the full feature set. The directional OTG jumper does not provide a second vehicle supply. With J8 unplugged, J1 still supplies the local electronics and lights. The thermal camera loses both power and data. J5/J6 are empty footprints, but their 3.3 V pads remain live when the Pi is on. Keep mounting hardware insulated.

| From | Path and destination | Behavior |
|---|---|---|
| Pi 5 V | J1 pins 2 and 4 → SYS_5V → R12–R17 → D1–D6 | GPIO12 / pin 32 drives Q1 for the front pair. GPIO13 / pin 33 drives Q2 for the four floor emitters. R9/R11 bias both off. |
| Pi 5 V | SYS_5V → R4 → OPT_5V → U1 → V3A → J2 pin 2 | GPIO27 / pin 13 enables switched 3.3 V for the single depth module. R1 biases off. J2 pins 1/3/4 are ground/SDA/SCL. U3 channel 0 controls data. |
| Pi 3.3 V | J1 pin 17 → PI_3V3 → U3 mux, U4 humidity/temperature, U5 monitor and bias networks | On with Pi logic. Leave the U4 heater off. J1 pin 1 is unused. Use all assigned J1 grounds. J3, J5, J6 and their optional functions are unpopulated. |
| Pi USB data socket | OTG host end at Pi → J8 pin 1 OTG_RAW → U8 → OTG_LIM → U7 → CAM_5V → J7 VBUS | J8 pin 5 is ground. Data goes through J8 pins 2/3 to J7 D−/D+. GPIO16 / pin 36 enables U8. R22 biases off. U7 controls attach using CC1/CC2. J7 is a **camera output**. Keep J8.1 and J1 5 V separate on the bare carrier. Both draw from PI PWR once installed. |
| Pi CSI | Pi 22-way ribbon → Camera Module 3 Standard | The Pi powers the floor camera. Count it once, under Pi load. |
| Controller serial | TELEM2 or Pro U3/T2 → straight six-way → J4 pins 2/3 via R6/R5 to Pi RX/TX. Pin 6 ground | Pin 1 may be live in the cable. J4 pins 1/4/5 are open on the PCB. Ground is shared. The 1 kΩ series parts limit fault current but cannot guarantee powered-off isolation. |

**What the monitor sees.** [U5 INA219](https://www.ti.com/lit/ds/symlink/ina219.pdf) measures the range regulator input only. The bus reading is at OPT_5V. Add the signed shunt reading to estimate SYS_5V at R4 while operating. It misses the J2 output voltage, both cameras, LED and Pi current, FC supply, servos and pack. A dead Pi cannot report its own supply failure. Use external instruments for qualification. Raspberry Pi [excludes Zero boards from its usual low-voltage detector](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply).

## Pi input budget

The [Zero 2 W brief](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf) gives 5 V and 2.5 A. The [official Micro-USB supply](https://www.raspberrypi.com/products/micro-usb-power-supply/) specifies 5.1 V and 2.5 A. Use those as sizing references. Verify the actual Pi receptacle, contacts, preterminated cable and regulator at the combined load. The 2.5 A is for everything downstream together.

| Simultaneous load | Reserved at PI PWR | Basis |
|---|---:|---|
| Pi, Wi-Fi, microSD and CSI camera together | 1,200 mA | Provisional allowance. Includes compute, capture and encoding at once. |
| Configured thermal camera | 500 mA | Port budget. [TOPDON's Duo sheet, page 2](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf#page=2) gives 0.35 W, about 70 mA at 5 V. Descriptor, startup, calibration peaks and Linux capture remain open. |
| Depth breakout | 200 mA | [ST table 14](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf#page=18) gives a 150 mA IC peak screen including both 10 mA increments. Allow extra for the [complete breakout](https://learn.adafruit.com/adafruit-vl53l7cx-time-of-flight-distance-8x8-pixel-camera/pinouts). |
| All six LEDs | 150 mA | Very conservative. At 5 V and assumed 3 V forward drop, about 55 mA. At 5.25 V, 220 Ω minus 1% and even zero forward drop, the six resistors bound current to 145 mA. This bound does not qualify short-circuit heating. |
| Carrier conversion and control | 40 mA | Provisional 5 V equivalent for U1 overhead, Pi 3.3 V conversion losses and loads, pull-ups and drive. |
| USB switches | 10 mA | Provisional overhead for direct camera attachment. No powered cable, hub or accessory allowance. |
| **Total** | **2,100 mA** | **400 mA unallocated**, before measurements. Reserve this for uncertainty. |

No value here guarantees measured headroom. Measure simultaneous steady loads and fast peaks separately. Use the maximum sustained vehicle load with the cover fitted. If a measured value exceeds its allowance, repeat the sum and voltage checks. Avoid adding Pi USB output or CSI current twice.

## Limits that determine release

### Thermal camera

* Keep CHG and CHG_HI low for standard USB current. [U7 TPS25810](https://www.ti.com/lit/ds/symlink/tps25810.pdf#page=14) advertises the standard mode with a typical internal limit of 1.7 A. R09 relies on **U8** for the tighter limit. Observe USB enumeration and suspend rules. Accept only the declared, configured load up to [500 mA for USB 2.0](https://compliance.usb.org/index.asp?Format=Standard&UpdateFile=Policies). Reject a peripheral that requires higher current or charging negotiation.
* [U8 TPS2553-1](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=16) equations 1–3 and R20 at 43.2 kΩ ±1% give **544 / 605 / 673 mA** minimum, nominal and maximum estimates. Verify limiter extremes and separate upstream fault capacity. The USB overcurrent signal is shared with U7. Overcurrent latch-off in the -1 part does not latch every U7 event, nor does it survive an enable toggle or power cycle.
* C11 and C13 sit behind U8 and ahead of U7. A high-capacitance case of [11 µF](https://product.samsungsem.com/mlcc/CL21A106KAYNNN.do) plus [264 µF](https://www.tme.eu/Document/de86f96f0b660508317e8e96ae92fa58/T520V227M010ATE045.pdf) takes about **2.70 ms** to 5.25 V at a constant 544 mA less 10 mA. The earliest U8 overcurrent deglitch is 3 ms. This estimate cannot establish a timing margin. Scope U8 enable, OTG_RAW, OTG_LIM, CAM_5V, current and fault together with camera attached and detached. Check effective input bulk against U7's 120 µF minimum and C12 at the cold output. Reject nuisance trips or host resets.
* Design for **5.00 V or more at J8 under load** and **4.75–5.20 V at J7** after valid attachment. These are project screening limits. The camera's own narrower limits, if any, also apply. Meet the J8/J7 limits even if PI PWR itself passes. Measure voltages across each local supply and return. A 5.10 V loaded Pi gives 100 mV to reach J8. A [203 mm, 28 AWG trial jumper](https://www.startech.com/en-us/products/uuusbotg8in) alone models at 53 mV at 510 mA with both copper conductors at 70 °C. Its plugs and the Pi path consume part of the remaining 47 mV. The feed to the Pi has a separate loss budget.

| Assumed outer copper | J8 → J7 positive drop at 500 mA | Remaining from 5.00 V for contacts and return | Remaining from 4.95 V |
|---|---:|---:|---:|
| 35 µm | 179 mV | 71 mV | 21 mV |
| 25 µm | 210 mV | 40 mV | **−10 mV** |

The [analytical check](power_check.py) sums all KiCad segments on OTG_RAW, OTG_LIM and CAM_5V including spurs and parallel paths as if in series. It assumes [copper](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular31e2.pdf) at 70 °C, 20 µm via plating and 1.6 mm via length. Use 510 mA before U7, 500 mA after, and the U8/U7 high resistance figures of 135/55 mΩ. At the illustrative 70 mA camera load the same positive path is about 27–31 mV. These scenarios exclude pads, contacts, return resistance, transients and process variation. Confirm finished stack, cable and a full-load measurement. Do not compensate by tying J1 to J8, increasing the USB current limit or exceeding the source window.

### Depth and lights

At 200 mA through R4, 100 mΩ gives 20 mV and 4 mW. U1 at the 5.25 V analysis corner and nominal 3.3 V output dissipates about **0.386 W** before quiescent current and trace corrections. The [AP2112 SOT25](https://www.diodes.com/assets/Datasheets/AP2112.pdf#page=3) 184 °C/W reference suggests roughly 71 °C rise in that sustained scenario. This is board-dependent. The package rating alone cannot establish continuous capacity in the closed module. Measure U1, depth regulator input and output at the sensor, pull-ups, thermal drift and U4 bias with both light banks at full duty. Check regulator derating, actual LED current and resistor temperature. Reject thermal cycling, clipped depth startup or readings outside component limits.

## Start, stop and recovery

These are required behaviors. The current carrier implements bias resistors, the I²C switch, the USB power switches and fault indications. The Pi service, motion interlock, cutoff feedback and physical fault behavior are still unproved.

1. **Off and service.** Disconnect drive, both feeds, service USB and other powered devices. Check for residual voltage and a wrong six-pin connection before remating. For controller USB recovery isolate the controller from POWER, J4 and the vehicle. For Pi service isolate its normal supply and OTG path from alternate sources. Never parallel service and run supplies. The cold J7 socket is output only.
2. **Boot with drive inhibited.** Apply protected PI PWR and FC POWER. No sequencing dependency is acceptable for safety. Either may start first or fail alone. Before opening the link, confirm both endpoints healthy and disable the serial console. Request dark LEDs, U8 off, U1 off and all mux channels deselected. Check bootloader, kernel and reset pin levels. Pull-downs cannot override an actively driven GPIO or a hung Pi.
3. **Bring up one load at a time.** Check U4 and U5. With U3 disconnected, enable U1 and verify the head, then select channel 0. Start CSI. Enable U8 with GPIO16, await valid Type-C attach and USB enumeration, then start imaging and lights. Qualify both cameras, Wi-Fi and continuous full illumination together. Enable drive only through the [separate control contract](../control.md) after fresh neutral and deliberate arm.
4. **Accessory fault.** Latch a low GPIO26 event in software before removing USB enable. The line can clear as power disappears. Stop capture, record the fault and leave the port off pending deliberate recovery. A hanging depth bus calls for U3 reset via GPIO17 before removing depth power. Verify rail discharge and isolate failed branches. A shunt read is not short-circuit protection. An unavailable required view must inhibit drive.
5. **Power fault or stale control.** On loss of Pi commands the controller must expire the command and disarm. On controller loss or reset require independent drive isolation. Confirm no unintended motion from stale PWM, residual power or restoration. Verify one-sided power at J4 in both directions. If injection exceeds component limits or powers the unpowered board, hold release for a partial-power-safe interface. Require operator reset, fresh neutral and a new arm. Never resume stored motion.
6. **Normal shutdown.** Stop, disarm and physically cut drive first. Turn off optional loads, stop recording, flush storage and halt Linux before dropping normal power. Account for abrupt pack loss and test recovery. No onboard UPS, battery protection or automatic safe shutdown is implied.

## Platform boundary

Treat both wheels as **simultaneous continuous high-load actuators**. At the vehicle boundary require uninterrupted controller and Pi operation during hot running, starts, reversals, cutoff, fault clearing and recovery. Confirm cooling and a safe continuous duty point for the servos themselves. [INJORA](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) gives 4.8–6.0 V and stall torque. It does not establish the needed continuous current, peak current or continuous torque. Verify the entire external feed at thermal equilibrium and both plugs, plus short peaks separately. Exact feed hardware stays outside this design.

For a future actuator, assign a supported command channel, signal level, reference, stop behavior and a separately qualified vehicle load path. Repeat common-source disturbance and thermal tests. Keep new motor loads off J1, J2, J4, J7, J8 and FC POWER. Any added brain-side sensor must fit its own branch and the measured parent budget. No spare power allocation follows from an unused signal pin.

## Evidence and continuation

The first decision for the current layout is to confirm the finished copper and candidate leads against the full USB load. Record end-to-end drops, including the Pi power lead, with the actual load and return paths. If the path fails, check the shortest compatible preterminated OTG jumper and reduce interconnect loss before revisiting the board. Keep the independent actuator supply and power distribution design outside this work.

Run `power_check.py` with KiCad 10 Python and `-B` from this folder. The default is read-only. It matches [the existing audit](checks.json), 259 pin identities, fitted parts and the physical nets, then compares the [saved calculations](power-budget.json). Use `--write` only to refresh this report after reviewing changed assumptions and the parent audit. The [test register](power-tests.csv) is deliberately pending for both variants. Record controller revision, cable IDs, loaded pack range, regulator identity, temperature, duration, waveforms and results per build. Recheck stack and electrical limits before fabrication, then verify on authorized first articles before operation. No live test, hardware order, firmware update or release is implied.
