> **Historical record through R05.** The recommendations, choices and wiring options below are superseded by the [current baseline](README.md). Preserve the reviewed evidence.

# Roller 300 · Robot Studio and Pixracer

**Start with [R05 · Pi sensor carrier](pi-sensing-r05/README.md)** for the Pi and Pixracer option. The base assembly has one switchable range port, onboard humidity, temperature and range supply monitoring. A second port and local accelerometer are optional groups. Pi GPIO27 and GPIO25 now control the range supplies. Use the R05 map and recovery procedure. Earlier versions below are retained for comparison. Unpowered design only. The S31 fit trials do not establish installation in M2.

[Board](pi-sensing-r05/RollerPi.kicad_pcb) · [Render](pi-sensing-r05/top.png) · [Schematic](pi-sensing-r05/RollerPi.svg) · [Base BOM](pi-sensing-r05/base-bom.csv) · [Adversarial review](pi-sensing-r05/review.md)

**Review 04 · Dedicated Pi sensing.** The [R04 design option](pi-sensing-r04/README.md) puts enclosure temperature and humidity, depth-supply voltage and current, and local acceleration directly on the Pi carrier. Same connector pinout as R03. Fit one version. No additional sensor cables. The control link stays on Pixracer TELEM2. Check the low-profile cable exits and the sensor vent before committing.

[R04 PCB](pi-sensing-r04/RollerPi.kicad_pcb) · [Render](pi-sensing-r04/top.png) · [Schematic](pi-sensing-r04/RollerPi.svg) · [BOM](pi-sensing-r04/bom.csv) · [Checks](pi-sensing-r04/verify.py)

**Review 03 · 27 December 2026 · Unpowered study.** For thermal and depth together, start with the [Pi sensor carrier](pi-carrier/README.md). It plugs onto the owned Zero 2 W. Try one wide 8×8 forward range head and leave the second port available. Keep the four bare heads as spares. The original Pixracer owns custom drive control. Robot Studio still needs a live link. Fit one companion.

[Pi board](pi-carrier/RollerPi.kicad_pcb) · [Top view](pi-carrier/top.png) · [Schematic plot](pi-carrier/RollerPi.svg) · [94 contacts](pi-carrier/pin-map.csv) · [Board BOM](pi-carrier/bom.csv) · [CAD trials](pi-carrier/fit.json)

[Thermal decision and test plan](thermal.md) · [USB bandwidth comparison](thermal-usb.html) · [Pi harness](installation.md)

### Review 02 · Sense carrier option

[Sense design sheet](review.html) · [Sense KiCad project](Roller.kicad_pro) · [Schematic](Roller.kicad_sch) · [Zoomable KiCad plot](Roller.svg) · [106 contacts](carrier-pins.csv) · [Inventory](inventory.csv) · [PCB and power](carrier.md) · [Live control contract](control.md) · [Fit evidence](fit.md)

1. **One removable board for motion and Wi-Fi.** Carrier A can use the four existing Zero 2 W posts on P08 in place of the Pi. Keep the Pixracer alongside it. Two factory servo leads go straight into A. Short jumpers carry the two independent commands from the Pixracer. One protected BEC pair supplies both drives. Leave the battery, cutoff and regulator hardware fixed. The Pi remains intact for an alternative build.
2. **One optional board where the sensors stay.** Fit front board B only when the four existing range heads are identified. B distributes sensor power and selects the I²C channel. Undo one signal plug to remove P08 while all four heads and B stay in place. A side-facing connector cleared the carrier lift by 3 mm in [native trials](carrier-fit.json). An inward plug blocked removal.
3. **Software split.** The existing Windows [Robot Lab Studio](../../robot-lab/README.md) supplies the intended controls. Today it drives a simulation. A live manual input and return-data path in Studio, a Roller host adapter and companion software still need implementation. Keep the simulator, demonstration and replay disconnected from the vehicle. Reuse Rover’s mixer, sensors, arming, logging, command protocol and failsafes. Put any vehicle-specific control law on the Pixracer as described in the [control design](control.md).

### Why keep both boards?

The selected companion is the same [XIAO ESP32-S3 Sense](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) as the CyberBrick and Spider study. Use the 113991115 kit as a reference. The physical unit, available quantity, camera revision and antenna still need inspection. Reserve an existing unit first. The other robots keep their assigned controllers and firmware.

| Configuration | What comes out | Consequence |
|---|---|---|
| **Owned Pixracer + Sense** | Pi, CSI cable, separate Wi-Fi bridge, duplicate IMU/compass and motion MCU | Reuse the expensive board already recorded. One UART and two PWM leads stay. Sense sensor/video work can fail independently of the wheel mixer. |
| Sense only, possible future low-cost vehicle | 1 Pixracer, 1 POWER lead, 1 UART jumper and 2 PWM jumpers | D0/D1 could supply [two PWM channels](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/peripherals/ledc.html) after timer and camera checks. Would need new mixer, output conditioning, startup inhibition, independent timeout, monitoring and logging. Would lose inertial sensing unless added back. Same BEC and physical cutoff. No second set of drive traces fitted. |
| Pixracer with an existing ESP-01, if present | Sense carrier electronics for a radio-only trial | Gives up the proposed camera, range polling and onboard link supervision. Alternative service path only. |

The [SimpleBot notes](../../simplebot/docs/hardware.md) and [Spider hardware review](../../qd020-spiderbot/HARDWARE.md) informed the comparison. A Gold board, an ESP-01 and a bare S3 have different mechanical or electrical requirements. No cross-project battery, parts approval or enclosure geometry transfers.

### Sensor priorities

| Priority | Existing capability or idea | Owner and decision |
|---|---|---|
| Drive | Attitude, tilt, shocks, pressure, compass | The [original Pixracer reference](https://ardupilot.org/rover/docs/common-pixracer-overview.html) has MPU9250 and ICM-20608 inertial sensing, MS5611 and HMC5983. Identify the actual population, orientation and vibration. Log pitch during starts and stops. Check magnetic interference under motor load. Skip another IMU, barometer and compass. |
| Drive | Pack voltage, current, sag and brownout | Use POWER sensing if an existing calibrated analog monitor matches. It is the most useful power accessory. No raw 3S input to a controller. Measure at the servo plugs as well. |
| Earlier Sense expansion | Four owned bare ACEIRMC TOF400C modules | Keep as spares for the Pi build. Revisit this four-channel Sense option only if individually aimed beams justify the wiring. |
| Next measurement | Two wheel readers | Optional signed A/B encoders for drift, creep and speed under load. First check spare FC GPIO. ESP two single-channel counters can detect movement, without direction. No encoder feedback from the selected servo. |
| Optional on Sense | Camera, local SD, microphone | Try one low-rate forward view before a separate CSI camera. Camera ribbon, field of view and RF budget govern. Prefer FC logs. Keep audio and SD idle unless needed. |
| Only if tests justify them | Bumper, temperature, lighting | A contact strip could report contact on D0. A board thermistor on D1 could trend regulator heat if calibrated at the heat source. These compete with pulse inputs. A switched lamp needs a driver and optical isolation from ToF. None substitutes for a drive disconnect. |
| Thermal option | Owned TC002C Duo | Qualify the Pi as USB host before replacing it. Community Linux capture evidence exists. The owned pairing, camera load and connector fit remain open. Defer a separate visible CSI camera. |

### Inventory and decisions before layout

**One documented drive item short** — a second matching INJORA INJS035-360. Recount first. One original Pixracer, one Zero 2 W with header, four range heads and one thermal unit are recorded. The 3S entry lacks an exact pack. E04 regulators, matched power module, protection, safety device, cables and a free Sense are inventory checks. A second camera and two wheel readers are unowned options. [Stock and receiving checks](inventory.csv) and the [candidate component schedule](carrier.md) are separate. No shopping list is authorized.

Confirm the Sense lot and whether a live camera is needed, exact E04 labels, cutoff and monitor, both servo labels and peak currents, four sensor backs and pad order. Confirm that swapping the Pi for A is acceptable before changing the assembly. Verify pitch stability, drive topology and acceptable stop distance before enabling motion. The actual first article remains a roof-open single-drive unpowered fit trial.

## Evidence and continuation

* **Mechanical authority** is the live [S31 README](../README.md), [plan](../PLAN.md), [parameters](../parameters.json) and [native validation](../design/interior-refit-2026-10-10/validation-summary.json). The committed 4eac747 README is S21. S31 keeps the 24/48 belt, metal horn and uncut shafts. [DS10](../DS10-FIT-TRIAL.md) is a separate belt trial. [DS12](../work/DS12-6007-inline-2026-12-05/REPORT.md) uses the same servo with a 1∶1 printed peg adapter, center screw and 6007 bearings, without belt or horn. Its barrel and relocated servo conflict with the earlier frame. No DS12 route, mounting pose or clearance transfers to S31.
* **Electrical authority** stays with the [component selection milestone](../design/component-selection-milestone.json), [installation proposal](../design/interior-refit-2026-10-10/electronics-installation-proposal.json), [branch register](../design/interior-refit-2026-10-10/harness-register.json), [research](../design/interior-refit-2026-10-10/equipment-interface-research.json) and [assembly register](../design/interior-refit-2026-10-10/assembly-register.json). This child proposal leaves all selection and fit flags open.
* **Check** with `py -B electronics/check.py`, `py -B electronics/check.py --kicad` and the existing `py -B tools/check_ci.py`. [Fit replay](fit.md) uses isolated helpers. [Earlier circuit schedule](wiring.csv) preserves the Pi harness comparison. Revision 02 replaces its companion and range routing only within this study.
* **Next decision** depends on [Pi and TOPDON capture evidence](thermal.md). Keep the [Sense pin map](carrier-pins.csv) as the visible alternative. Model actual connectors before layout. If the sensors differ, leave B unpopulated and qualify the control path independently. This review owns only the local electronics files. No firmware deployment, altered assembly, active helper, fabrication, external submission or powered release.
