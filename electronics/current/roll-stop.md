# Roller 300 Current · First roll

**Goal** — From rest, move forward briefly, end the command on the Pixracer's own clock, then measure the coast and settling motion. Use the original Pixracer and fitted ESP-01. The existing link provides observation and limited inspection. No driving permission or timed motion has been installed.

## One attempt per deliberate start

1. First replay this sequence with outputs disabled. A fresh, deliberate start sets a fixed deadline on the Pixracer. Apply a small forward demand to both wheels with signs and neutrals calibrated per side. Reduce the demand smoothly to neutral by the deadline. Repeated packets cannot extend the run.
2. Release, stale operator input, lost link, an invalid attitude estimate or a controller fault must end the attempt early. Require a fresh enable from neutral after any stop. A telemetry heartbeat, radio reconnection or reboot must never start motion. Keep an independent physical drive cutoff.
3. Before powered work, complete the [power, restraint and unpowered fit checks](README.md#before-powering-the-wheels). Verify neutral and fault behavior on a restrained fixture first. The K39 fit parts have no powered release.
4. For a supervised floor trial, use a fixed side view, a visible rim mark and a floor reference. Record the instant of neutral, travel after neutral, time to rest, maximum body angle and whether a wheel is still turning. A neutral command can leave the robot coasting. A quiet gyro can coincide with steady forward motion.

## What the Pixracer can measure

Mount the controller rigidly to the central body, with its orientation known and as close to the axle as practical. With forward, right and down axes, rotation about the wheel axle is pitch. Wheel rotation relative to the body is invisible to the body IMU. It can measure body rocking or tumbling even when both wheels turn. It cannot certify distance or a complete stop by itself.

Use the existing attitude and gyro data for small swings. For large rotations use PX4's [vehicle_attitude quaternion](https://github.com/PX4/PX4-Autopilot/blob/v1.18.0/msg/versioned/VehicleAttitude.msg) and angular rates. Start with the onboard log if those topics are recorded. Inspect timestamps, estimator resets, clipping and vibration. Treat gaps and resets as breaks in the measurement. Avoid absolute heading claims near motor wiring without checking for magnetic disturbance.

An idealized 360° nose-down rotation in 1° increments illustrates the display issue. At both 89° and 91° nose down, the usual Euler pitch reads −89°. Roll and yaw flip by 180°. Summing the signed, successive rotations about that single axis tracked −360° while the final pose returned to its start. For arbitrary 3D motion retain the full orientation and time history. This calculation checks the representation only. Actual sensor behavior needs a disarmed, drive-isolated rotation test against a visible reference.

The local ESP-01 setup requests MAVLink `ATTITUDE` at 30 Hz and `HIGHRES_IMU` at 15 Hz. Its paired observation profile does not carry [ATTITUDE_QUATERNION](https://github.com/PX4/PX4-Autopilot/blob/v1.18.0/src/modules/mavlink/streams/ATTITUDE_QUATERNION.hpp). A live quaternion view would need support in the stream, bridge and receiver. Keep any future control loop local to the Pixracer.

## Optional camera without the ESP-01 header

For video alone, a separately powered XIAO ESP32-S3 Sense can stream over Wi-Fi with **no connection to the Pixracer**. Retain the existing ESP-01 for telemetry. Check that the receiving computer can reach both devices and that video traffic leaves telemetry timely. Robot Studio video integration is unverified.

If the XIAO needs flight-controller data, the original FMUv4 has a separate six-pin JST-GH TELEM2 port. [PX4 v1.18.0](https://github.com/PX4/PX4-Autopilot/blob/v1.18.0/boards/px4/fmu-v4/default.px4board) maps it to `/dev/ttyS2`. The ESP-01 uses `/dev/ttyS0`. Confirm that TELEM2 is free and configure a matching MAVLink stream and baud rate with hardware flow control off before expecting data.

| [Original Pixracer TELEM2](https://ardupilot.org/rover/docs/common-pixracer-overview.html#connector-pin-assignments) | [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) | Use |
|---|---|---|
| 2 TX | D7 RX / GPIO44 | Receive telemetry at 3.3 V logic |
| 6 GND | GND | Shared signal reference |
| 3 RX | D6 TX / GPIO43 | Leave open for receive-only. Add only for a reviewed two-way link after checking UART boot output |
| 1 +5 V, 4 CTS, 5 RTS | No connection | Use separate USB-C power for the camera trial |

Check pin numbers and continuity on the actual cable with power disconnected. Use a preterminated lead if the XIAO already has mating headers. Bare pads need a suitable adapter. Seeed reports about 347 mA peak at 5 V in its webcam example. That is a measurement for one workload. Leave the port supply isolated, avoid driving an unpowered UART and check the regulator under the actual load. Send camera frames over Wi-Fi. Replacing the ESP-01 would also require compatible pairing, bridge firmware and loss-of-link tests.
