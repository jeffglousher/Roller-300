# Roller 300 · Pi sensor carrier R05

**Archived electrical reference for [R06](../README.md) · 27 December 2026 · Unpowered design.** Use the original Pixracer for custom motion control and the Zero 2 W for Robot Studio transport, thermal USB and perception. Fit one forward depth head. The Pi board measures enclosure humidity, temperature and the depth supply directly. Start with Pixracer motion data. The board retains pads for a second head and a local accelerometer.

[KiCad 10 project](RollerPi.kicad_pro) · [PCB](RollerPi.kicad_pcb) · [Schematic](RollerPi.kicad_sch) · [Plot](RollerPi.svg) · [STEP](RollerPi.step) · [137 contacts](pin-map.csv) · [Review and cost](review.md)

![KiCad top render with one fitted range connector and unpopulated optional footprints](top.png)

## Assembly choice

Use the [base BOM](base-bom.csv) and [top placement list](placement.csv) together. The [full BOM](bom.csv) lists optional groups. DNP means leave unpopulated. The exported placement file uses KiCad coordinates in mm, Y positive upwards and the board's upper left at (100, −70). Check rotations and origin with the assembler. Fit J1 underneath after reflow. H1 and H2 are holes.

| Build | Fitted parts | Effect |
|---|---:|---|
| Base | 18 | 17 top SMT parts plus J1. One SH4 range lead and one GH6 telemetry lead. No flying wires for onboard sensors. |
| Base + depth B | 23 | Fit J3, U2, R2, C3 and C4 together. Add the independent second lead and optical head only if coverage requires them. |
| Base + vibration | 21 | Fit U6, C8 and C9 together when cassette motion relative to the Pixracer matters. |
| Both options | 26 | All functions. Three more placements than [R04](../pi-sensing-r04/README.md). |

Only the base is exported. For an option change both schematic and board DNP flags together, regenerate placement, stencil and STEP, and repeat checks for that population. A variant needs its own acceptance evidence. Confirm 0.15 mm local clearance at U5 and optional U6, solder mask webs, paste exclusion on unused sites, floating U4 exposed pad, humidity vent cleanliness, J1 post engagement and mounting hardware. Check humidity bias with the Pi warm. Keep the heater disabled.

## Connections and ownership

| Endpoints | Connection |
|---|---|
| Pi PWR IN → Pi → J1 underside | Protected 5 V supply. J1.2 and .4 draw from the Pi. J1.17 supplies 3.3 V logic. Return on .6, .9, .14, .20, .25, .30, .34, .39. Leave the older external sensor feed out. |
| J1 → U3, U4, U5 and optional U6 | Physical 3/5 are SDA/SCL. GPIO17 on 11 drives RESET low or releases it. U3 at 0x70 separates the matching 0x29 heads. HDC2080 at 0x40, INA219 at 0x41 and optional LIS2DW12 at 0x19 remain upstream. |
| J1 → U1 and optional U2 | **New** physical 13 / GPIO27 enables A, 22 / GPIO25 enables B. Active high with 10 kΩ pull-downs on fitted ports. Reserve these GPIOs. Without the new Pi sequence a head can remain off. |
| J2 → A, J3 → B | Straight SH4 to a compatible [Adafruit 6574](https://www.adafruit.com/product/6574) QT socket. 1 ground, 2 local 3.3 V, 3 SDA, 4 SCL. One cable per head. No bridging or hot plugging. |
| [Pixracer TELEM2](https://ardupilot.org/rover/docs/common-pixracer-overview.html) ↔ J4 | Straight GH6. FC TX 2 → R6 → Pi RX J1.10. Pi TX J1.8 → R5 → FC RX 3. Ground 6. Contacts 1, 4, 5 end at isolated pads. **Pin 1 may be live.** Check polarity, levels, pin order and boot console. Label both ends away from POWER and GPS. |
| Pi OTG → TOPDON | Keep the [USB qualification plan](../thermal.md). Use Pi Wi-Fi for timestamped imagery and sensing. No ESP or second radio needed in this build. |
| Pixracer POWER and outputs | Retain independent regulated power and the [drive cutoff and protected feeds](../installation.md). No pack or actuator current on this PCB. Verify servo revision, both signal returns, neutral and simultaneous peak loads before motion. |

The [control contract](../control.md) remains a proposal. Robot Studio currently simulates. A future live path would carry fresh operator intent through Pi Wi-Fi and MAVLink 2 over TELEM2. The Pixracer owns arming, custom control, mixing, expiry and stop. No sensor or video callback renews motion. Require stop and intentional rearm after loss of control or a required view. No firmware, image, interface or hardware has been deployed here.

## Recovery contract for the Pi

1. Start disarmed. Use a single bus owner. Assert U3 RESET low independently of I²C, then set both enables low. Verify rails discharge on the actual breakout before fixing any timeouts. A pull-down biases an undriven pin. Check cold start, warm reboot, service crash and brownout separately.
2. Raise only a fitted enable. Wait for a valid rail, release RESET, check upstream devices, then select A with 0x01 or B with 0x02. Deselect with 0x00. Never select both or address a disabled or absent head. Poll the switch and treat unexpected state as a fault. Keep each upload and transaction on its own port.
3. On timeout mark the reading invalid immediately. Assert hard RESET to isolate both bus paths even if SDA is held low. Drop the faulty enable only. Keep a healthy head powered. Confirm discharge, restart the failed supply and reload its ranging firmware once. After another failure reset, disable that port and restore service only on verified healthy paths. Record sample ages and gaps.
4. If the upstream bus stays stuck, invalidate all affected data. Keep transport deadlines independent. Range is advisory until stopping and coverage are qualified. Never convert missing data to clear space. Use independent drive isolation for service. Disconnect J4 and drive energy for USB recovery or programming.

## Reproduce and continue

Run from the project root with KiCad 10 installed.

```powershell
py -B electronics/pi-sensing-r05/verify.py --kicad
py -B electronics/pi-sensing-r05/test_review.py -v
```

[ERC](erc.rpt) · [DRC](drc.rpt) · [Verifier](verify.py) · [Fault tests](test_review.py) · [Native fit routine](fit.py) · [Retained results](fit.json)

The verifier checks the stored S31 references and PCB/STEP hashes. A fresh trial uses the installed isolated Limo CAD helper with `py -B electronics/pi-sensing-r05/fit.py electronics/pi-sensing-r05/RollerPi.step`. Use KiCad's `--no-dnp --user-origin 100x70mm` on export. No desktop attachment or chassis edit is needed.

**Next decision before fabrication.** Confirm S31 versus the separate M2 mechanical study, get real stack and mated cable measurements and prove a forward optical opening. Then qualify power, startup, fault recovery, USB capture and the live control path under separate authorization. The electronics work owns only this design and evidence. No running job, purchase, hardware change or release to manufacture accompanies it.
