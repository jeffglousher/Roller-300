# R06 controller compatibility

**For review, 28 December 2026.** One original Pixracer and one mRo Pixracer Pro **M10064C** per the owner's order confirmation. Unit A and unit B below are two installations of the same hub. The C suffix identifies an ordered part. Actual PCB markings, firmware and fitted accessories still need inspection.

## What carries over

| Function | A · Original FMUv4 | B · mRo Pro M10064C | Consequence |
|---|---|---|---|
| Rover firmware | [Pixracer](https://firmware.ardupilot.org/Rover/stable-4.7.3/Pixracer/) · ID 11 | [mRoPixracerPro](https://firmware.ardupilot.org/Rover/stable-4.7.3/mRoPixracerPro/) · ID 1017 | Separate application images, bootloader checks, parameters, calibration and backups. Use the same source for custom Rover logic. |
| Processor | F427, 2 MiB flash | H743, 2 MiB flash | Extra compute margin is plausible on B. Measure loop load. Pi handles all images on both. |
| Inertial sensors | Two IMU families, MS5611 barometer, compass | Three IMU families, Bosch/TDK mix, barometer and compass | Third IMU is B-only. Inspect detected hardware and healthy estimator lanes. Do not promise three independent navigation solutions. |
| Drive | Six outputs | Eight outputs. Selectable PWM signal voltage on Pro target | Both use OUT1/OUT2. OUT1–4 share TIM1. Leave the other channels unassigned. Use stock 3.3 V signaling only after threshold tests. Servo power stays separate. |
| Pi interface | TELEM2, USART3 | U3/T2, USART3 | Both are SERIAL2 with the same GH6 pin order. No carrier jumper or separate radio. |
| POWER monitor | Voltage pin parameter 2, current 3 | Voltage 14, current 15 | Same physical pins, **different ADC numbers**. Verify voltage and current against the actual monitor. |
| Safety | Dedicated switch and buzzer port | Built-in buzzer. No equivalent wired switch input | Original switch harness stays with A. For B, qualify a supported CAN safety switch if that function is required. No assumption of equivalent arming behavior. |
| Expansion | One exposed CAN, GPS + I²C, RC input, FrSky, ESP-01 and debug connectors | Two exposed CAN, GPS + I²C, RC input, UART8, SPI6 and paired UART1/7 connector | Extra CAN, exposed SPI and outputs 7–8 available for later integration on B. Check bus termination, pins, UART inversion and firmware drivers. No new expansion loads in R06. |
| Service | Micro-USB, microSD, external buzzer path | USB-C, underside card and POWER, right-angle 3×8 header in reference photo | Different service leads. Keep side clearance for plugs and a removable controller for underside access. |
| Wi-Fi | Pi Zero 2 W | Pi Zero 2 W | Leave ESP-01 and external radios unused. Both use a unique vehicle ID, Pi hostname, pairing and MAVLink target. |
| Mount | 36 mm bare PCB, approx. 3.25 mm model bore | Package check reserves 36.6 mm square. Approx. 4.1 mm model bore | Same 30.5 mm nominal grid. Different centering and isolation hardware. Never force the board to fit. |

**What is confirmed for C.** The [historical C-specific PX4 port](https://github.com/PX4/PX4-Autopilot/pull/15939) identifies H7, three IMUs and eight outputs. The [mRo C photo](https://docs.mrobotics.io/assets/M10064C-2T-630baacd.jpeg) and [mRo visual wiring sheet](https://docs.mrobotics.io/assets/PRP_visual-datasheet-7d9beca3.jpeg) show the board marking, USB-C, header and two-sided connections. Use these for C connector identification. The [retired mRo page](https://docs.mrobotics.io/autopilots/pixracer-pro.html) mixes a D badge and C imagery. The [current 3DR pinout](https://docs.3dr.com/autopilots/pixracer-pro/) illustrates M10064D. Its package dimensions, kit contents and exact sensor suffixes cannot establish the received C assembly. Compare [original](https://ardupilot.org/rover/docs/common-pixracer-overview.html) and [Pro](https://ardupilot.org/rover/docs/common-pixracer-pro.html) Rover interfaces with the manufacturer sheets. The Pro Rover page repeats 2 and 3 for flow control. Both manufacturer diagrams put CTS and RTS on 4 and 5.

## Physical connector map for either controller

| GH6 pin | Controller TELEM2 to R06 J4, straight continuity | Separate vehicle POWER to controller POWER |
|---|---|---|
| 1 | Controller 5 V may be live, isolated pad | Regulated supply |
| 2 | Controller TX → R6 → J1.10 Pi RX | Regulated supply |
| 3 | Controller RX ← R5 ← J1.8 Pi TX | Monitor current analog |
| 4 | CTS isolated | Monitor voltage analog |
| 5 | RTS isolated | Return |
| 6 | Signal ground | Return |

**Misconnection risk.** Three red/black GH6 leads can look alike. Verify continuity, tag both ends and constrain POWER and T2 to their own routes. Pin 2 of POWER could put supply voltage on a UART. The Pro plug labeled **Telemetry** has four pins on UART8. Use **Serial 2** with six pins. Keep SPI, GPS, UART8 and Serial 1 out of this path. Use 3.3 V UART logic. R5/R6 are series resistors and offer no level translation or full isolation. Prove both power-up orders and each unpowered peer before plugging in a live link. Treat monitor inputs as 3.3 V domain. No direct pack voltage.

[Original serial mapping](https://ardupilot.org/rover/docs/common-pixracer-serial-names.html) and the [Pro user guide](https://docs.3dr.com/autopilots/pixracer-pro/) agree on SERIAL2. Candidate settings are MAVLink 2, 115200 baud, 8N1 with flow control disabled on both ends. Keep the Pi console off the verified hardware UART. Control and health traffic get priority. USB and CSI imagery stays on the Pi and Wi-Fi.

## Firmware evidence and acceptance

Both [original hardware definition](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_HAL_ChibiOS/hwdef/Pixracer/hwdef.dat) and [Pro definition](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/libraries/AP_HAL_ChibiOS/hwdef/mRoPixracerPro/hwdef.dat) refer to [registered board IDs](https://github.com/ArduPilot/ardupilot/blob/d9c5097c3d8333435712ffed86bca8ce00c4bb46/Tools/AP_Bootloader/board_types.txt). Both published builds identify ArduRover 4.7.3 at d9c5097c3d8333435712ffed86bca8ce00c4bb46. No board has been read or flashed.

The published [original features](https://firmware.ardupilot.org/Rover/stable-4.7.3/Pixracer/features.txt) and [Pro features](https://firmware.ardupilot.org/Rover/stable-4.7.3/mRoPixracerPro/features.txt) differed at two switches. The AK8963 compass driver is enabled on A and SD-card storage support on B. Both include logging and scripting flags, both disable the motor scripting binding. The storage flag alone says nothing about whether a card is present or logs are working. Keep the common drive logic independent of Lua, download size and optional sensors.

1. Under later authorization, identify each board, its application version and rescue image. Save full parameters, Pi cards and sensor calibrations per unit. Bench service separately with actuator power latched off and external feeds, UART and actuator leads removed. Never override a mismatched board ID.
2. Apply only reviewed common settings. Relearn orientation, trim, neutral, RC endpoints, drive polarity, ADC scale and sensor IDs per installation. Disable every unused output, including 7–8 on B. Verify mode, prearm, safety state, actual pulse level/rate, no-pulse response and stopped behavior before connecting a drive.
3. The independent drive disconnect must work even if software, CAN or Wi-Fi fails. Prove neutral and inhibit on stale input, Pi reboot, operator loss, video loss when required, wrong robot selection and stale return telemetry. Test with both hubs present. No automatic rearm. A buzzer, status LED or CAN switch cannot substitute for energy isolation.
4. If the Pro cannot implement equivalent safety behavior, leave B inhibited. Prove the procedure on each board before authorizing motion. See [control contract](../../control.md).
