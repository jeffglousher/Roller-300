# Thermal imaging and custom control · Roller 300

**R07 uses the owned TOPDON on the [J7 camera dock](hub-r07/dock/README.md) via the Pi USB host, the floor camera on CSI and one forward depth head on J2.** Use the [R07 connection list](hub-r07/interfaces.csv). The notes below preserve the hardware research and test plan. Previous companion comparisons are historical.

| Goal | Companion beside Pixracer | What this costs |
|---|---|---|
| Use the existing TC002C Duo for live thermal imagery | **Pi Zero 2 W** with its built-in Wi-Fi and USB host | Check the OTG lead, 5 V supply, Linux capture and mated clearances. No Sense required for this configuration. |
| Visible camera, range heads and Wi-Fi | **XIAO ESP32-S3 Sense** on [carrier A](carrier.md) | Keep the existing schematic. No thermal channel from the built-in visible camera. |
| Coarse heat map on the Sense | Add a [Melexis MLX90640](https://www.melexis.com/en/product/MLX90640/Far-Infrared-Thermal-Sensor-Array) or equivalent | A new 32 × 24 I²C sensor has 768 pixels versus the TOPDON’s 49,152. Check refresh, bus occupancy and pull-ups. All four B branches are assigned. Allow a separate upstream connection or trade one head. No new sensor selected. |

## Why the Pi is the first TOPDON candidate

[TOPDON](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf) lists 256 × 192 infrared pixels and a 25 Hz refresh rate. Its listed platforms are iOS, Android and Windows. A [community Linux implementation](https://github.com/leswright1977/PyThermalCamera/pull/29) reports tests on this exact model. It was an open contribution when checked. Its [format notes](https://github.com/AronNovak/PyThermalCamera/blob/tc002c-duo-radiometric/docs/TC002C-DUO.md) describe UVC video and a packed mode carrying a separate temperature grid. This is stronger evidence than a TC001 demonstration. The actual Roller unit, Pi performance and absolute temperature accuracy remain unverified.

[USB budget](thermal-usb.html) uses two bytes per pixel of [YUYV](https://docs.kernel.org/4.18/media/uapi/v4l/pixfmt-yuyv.html) across the full transmitted frame. The 25 fps column is a sizing case using the advertised refresh. Actual USB intervals must be read from the camera.

| Reported mode | Bytes/frame | Payload at 25 fps | Interpretation |
|---|---:|---:|---|
| 256 × 192 | 98,304 | 19.66 Mbit/s | Contrast preview only. No per-pixel temperature labels. |
| 512 × 484 | 495,616 | 99.12 Mbit/s | Packed image, metadata and 256 × 192 temperature grid. The transport size does not increase native sensor detail. |

The [ESP32-S3 host](https://docs.espressif.com/projects/esp-iot-solution/en/latest/usb/usb_overview/usb_otg.html) has a 12 Mbit/s line rate before overhead. Even the smallest of these example streams exceeds it at 25 fps. A lower-rate or compressed mode would require verified full-speed enumeration, usable descriptors, appropriate host power and an actual stream. Dropping frames **after** USB capture cannot lower camera-to-host traffic. The [Zero 2 W](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) offers an OTG port and [high-speed USB](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html). Check the negotiated speed on the real chain. Neither nominal USB speed nor the label on a USB-C plug proves reliable acquisition.

## Minimal wiring and responsibilities

* **Drive.** Robot Studio provides fresh forward and turn intent. The companion transports it via TELEM2. The Pixracer owns the custom drive response, mixing, limits, neutral, loss of command and both servo outputs. See [control and fault review](control.md). Keep the independent physical cutoff. No video frames on MAVLink.
* **Pi.** Retain [L02, L04 and L06](wiring.csv). Regulated power enters PWR IN. The only USB data port goes to the camera via the appropriate OTG host lead and matching extension. Use the removable GPIO plug for 3.3 V UART. Physical pin 8 TX → TELEM2.3 RX, pin 10 RX ← TELEM2.2 TX and pin 6 → TELEM2.6 ground. Leave 1/4/5 of TELEM2 open. Keep the console off this UART. No USB hub or second Wi-Fi controller in this path.
* **Integration PCB.** With the Pi installed, the existing Sense board A cannot also fit its posts. Preserve the servo distribution idea for a separate small passive board or the fixed power section once actual currents and clearance are known. A keyed GPIO adapter can replace the hand-built UART and I²C split. Avoid stacking a full board above the Pi until the hood and cable exits are checked. B would need its reset line and pull-ups reviewed for the Pi. The original Pi harness and the powered B head outlets have different supply wiring.
* **Return data.** The Pi sends a bounded, timestamped preview to the existing Studio integration over Wi-Fi. Keep thermal processing separate from the command path. Drop stale frames, expose frame age, and never use a video callback to refresh a drive command. Studio still needs the physical connection and preview support. If thermal is the only operator view, loss of fresh imagery must inhibit motion and require deliberate recovery.

## Next evidence before committing to either carrier

1. Under separate hardware authorization, evaluate the **Pi and TOPDON alone**, off the vehicle with no actuator power. Record model, USB IDs, speed, listed formats and intervals. Test only reported modes. First prove preview. Then check for the packed temperature grid if actual temperatures are wanted. The Linux report warns of stale or misaligned frames and absolute offsets of several degrees. Compare with a known reference before reporting temperature.
2. Measure startup and sustained USB current, supply voltage at the Pi, throttling, CPU use, frame drops, latency and recovery across reconnects. Test Wi-Fi preview under simultaneous simulated command traffic and induced camera stalls. Reject stale commands and uncontrolled restart. The [5 V, 2.5 A provision](installation.md) is a shared planning budget for Pi and attached loads. Verify it under load.
3. Recheck [P08 clearance](fit.md) with both plugs, strain relief, extension and the camera in its actual pose. The original Pi power shell reserve had just 0.10 mm gap. Check the [camera aperture and field of view](../knowledge/components/s02-thermal-camera.md) and verify the intended window passes the thermal band. Keep the hood removable.
4. If those tests pass, prefer Pixracer + Pi for the thermal configuration. If capture fails, retain Pixracer + Sense for the visible build and leave thermal optional. No hardware test, order or layout release has occurred.
