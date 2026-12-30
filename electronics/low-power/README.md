# Roller 300 · low-power indoor configuration

**Decision study · 29 December 2026 · no purchase or fabrication release.** Keep the Pi Zero 2 W, Robot Studio, Pixracer and the two existing board roles. Prefer one monochrome status display, one removable factory pack and external charging. For the initial low-power configuration leave the audio hub and always-listening array out. Preserve the option to restore voice. No board, firmware, harness, printed part or manufacturer selection has been changed.

## Status and speech

Use [Waveshare 18321](https://www.waveshare.com/product/displays/e-paper/2.66inch-e-paper-module.htm), the 2.66-inch black/white **module**. The $13.99 listing includes the driver and a PH2.0 20 cm 8-pin lead. Its 296 × 152 image is 60.09 × 30.70 mm. Ambient light is required. No touch, animation or backlight. The proposed upward side shelf in [I2](../interaction-02/README.md) has a nominal 21.4 mm gap to the inner wheel plane with the 37 mm depth. Check the longer 83.5 mm dimension, cable exit, window, mounting pads and hood motion before laying out the mount. A transverse gap alone cannot establish fit.

Show name, last update time, battery estimate and fault history. Use the [Pi SPI library and sleep sequence](https://www.waveshare.com/wiki/2.66inch_e-Paper_Module_Manual). Full refresh takes about 6 s, partial about 0.3 s. Coalesce changes, periodically do a full refresh to clear ghosting, and follow the vendor's refresh and storage guidance. Sleep after BUSY finishes. At one full update every 180 s, 42.4 mW typical during refresh contributes about **1.41 mW on average**. That calculation excludes regulator, initialization, idle electronics and Pi consumption. Qualify partial updates after sleep before enabling them. Never present a retained image as proof of live link, armed state, microphone privacy or safe stop. Keep immediate indications on live channels.

**Proposed electrical change to I2.** Substitute one keyed preterminated display harness for the touch flex. Leave the Pi header mated to R09. Retain the proposed U9 buffer for isolation, fit R09 option U2 and its support parts for switched 3.3 V and keep J3 on the hub empty. Remove the panel backlight circuit, touch connections and touch-only pulls. Tie unused buffer inputs to defined levels. The cable is a display-specific lead, separate from Pixhawk vehicle wiring. Confirm the carrier-end plug, contact order and continuity before assigning the footprint. The supplied cable may need replacement by a factory-terminated matching lead.

| [Module H2](https://files.waveshare.com/upload/6/67/2.66inch_e-Paper_Schematic.pdf) | Signal | Pi physical pin | BCM / function |
|---|---|---|---|
| 1, 2 | VCC_IN, GND | Power via U2 | EN_B on 22 / GPIO25 |
| 3, 4 | DIN, CLK | 19, 23 | 10, 11 SPI0 |
| 5, 6 | CS, DC | 24, 26 | 8, 7 |
| 7 | RST | 7 | 4 |
| 8 | BUSY to Pi | 31 | 6 via U9 pin 15 to pin 5 |

Only CE0 should be active. Keep 1-Wire off GPIO4. Remap the vendor example's GPIO assignments, including any auxiliary power control. Use the board's EN_B separately. Verify startup, reset timing, BUSY polarity and timeout, I/O power-off behavior and SPI integrity on the chosen cable. No dedicated display MCU. The display cannot be plugged directly into the present R09. A factory-built carrier revision is required.

Omitting the [I2](../interaction-02/README.md) USB array and powered hub keeps the Pi data port for thermal imaging and avoids another protected 5 V branch. This defers speech, echo processing and 360° bearing. Reserve GPIO18–21, 5 and 22 for a possible later Pi audio path. Deleting the backlight frees GPIO22. A two-mic version could give left/right cues but has front/back ambiguity. No assumption of tested full duplex or beamforming. Keep the existing four-mic work intact.

## Spend the power budget on motion

- **Parked and online.** Physically isolate drive when safe, retain the Pixracer and Pi link, stop unused capture and leave both light zones off. Quiesce the sensor interfaces before disabling depth (BCM27) or thermal USB (BCM16). Preserve any view needed for safety. With the [R09 estimates](../hub-r09/power-budget.json) this takes 200 + 500 + 150 = 850 mA of optional allocations out of the active case. Actual savings require measurement. The 2.1 A original scenario already equals the F2 70 °C example. Include the new display when checking the branch.
- **Moving.** Require working telemetry and any mandatory views before enabling motion. Pi sets display content and forwards telemetry. Pixracer owns actuator commands, stop and link-loss behavior. Drive power stays separate. End motion on loss of a required view or a jam. Check voltage sag and logic resets under abrupt load. Small speed commands do not bound torque or current.
- **Stored.** Disarm, isolate drive, shut down the Pi cleanly, then use the external master disconnect. The Pi has no remote wake path in this state. A persistent display can still show a dated last reading.

One removable pack → close positive fuse and master isolation → E04 J2 (XT30UPB-M, pin 1 ground, pin 2 positive) → total current/voltage monitor → separate FC, Pi and drive paths. E04 J1 carries FC power and analog I/V. J3 powers the Pi. J4 is the separate drive disconnect loop, J5/J6 carry servo power and commands. Hub J4 is data and ground to Pixracer TELEM2. Keep the physical drive cutoff. [Rev C](../power/board/ratings.md) still uses one-shot fuses. The shared manual reset trip is a proposal.

| Existing [E04 illustrative cases](../power/board/loads.csv) | Output | Pack at assumed 85% | Current at example 9 V |
|---|---:|---:|---:|
| Electronics allocation, wheels off | 15.60 W | 18.35 W | 2.04 A |
| 1.8 A per wheel, loaded example | 34.95 W | 41.12 W | 4.57 A |
| Both wheels at assumed 3 A, higher logic allowances | 50.44 W | 59.34 W | 6.59 A |

These are hypothetical screening cases. None is measured idle, a guaranteed requirement or a fuse setting. The 3 A assumption consumes the full shared 6 A converter rating. Stop both wheels on a jam. A pack cutoff can also kill logic. Verify actual sustained and transient current, startup, reversal, braking, lead losses, temperature, protection coordination and orderly stop reserve before choosing pack ratings. An 8.415 Wh nameplate would ideally give 50.5 min at 10 W average **at the pack** or 25.2 min at 20 W. Use measured usable Wh to the controlled shutdown threshold divided by measured average pack watts for a runtime claim.

## Pack selection

Prefer **factory-built, protected 3S LiFePO₄** with matching external charger. LFP is lithium-ion. [NREL](https://www.nrel.gov/docs/fy19osti/73238.pdf#page=25) describes its lower thermal runaway risk relative to NMC and its space tradeoff. Treat chemistry and [finished pack safety qualification](https://www.ul.com/insights/lithium-ion-battery-safety-concerns-and-precautions-brands) as separate checks. Require documented cell over/undervoltage, current, short and temperature protection, a balancing provision, verified pack-level safety certification and a factory connector matching J2 with protected contacts. No loose cells, owner terminations or added onboard charging circuit. Charge out of the robot under supervision, on a hard noncombustible surface away from combustibles with the pack manufacturer's specified charger. Follow [USFA charging guidance](https://www.usfa.fema.gov/downloads/pdf/publications/lithium-ion-battery-safety-handout.pdf).

3S LFP has lower voltage than the initial 11.1 V nominal LiPo. Check the exact pack voltage range, loaded sag and early warning margin. E04's 9.0, 11.1 and 12.6 V study points do not establish a low cutoff. Recalibrate Pixracer voltage and total current, use integrated discharge with a known initial charge and a tested loaded-voltage backup. [LFP's flat voltage curve](https://www.ti.com/lit/wp/stda020a/stda020a.pdf#page=8) makes voltage alone a poor fuel gauge. Keep enough reserve to stop and shut down before pack protection opens.

| Reviewed product | Dimensions in mm, long side first in installed plane | Decision |
|---|---|---|
| [Swaytronic 7640182625788](https://www.swaytronic.ch/en/SWAYTRONIC-LiFePO4-3S-9.9V-850mAh-20C-40C-MPX) | 58 × 30 × 25 | Geometry reference only. 9.9 V, 850 mAh, 8.415 Wh, 75 g soft case. MPX main, XH balance. No verified onboard protection. LiFe table and generic LiPo text need reconciliation. |
| [BatterySpace CU-JAS587](https://www.batteryspace.com/lifepo4-18650-battery-9-6v-1100-mah-10-56wh-10a-rate-3s-s-lfp-18650-1100-for-mizuho-osi.aspx) | 70 × 59 × 25 | 9.6 V, 10.56 Wh with protection. Too wide, open leads, prototype-only listing, maximum discharge 7.5 A despite 10 A PCB. |
| [Anker Nano A1653](https://www.anker.com/products/a1653-usb-c-portable-charger-5000mah) | 77 × 36.8 × 25 | Outside current cradle. 15 W at 5 V, about 20 W at 9 V, 22.5 W maximum. Falls short of loaded examples. Needs output negotiation and could hide cell state behind regulated voltage. No passive USB-to-pack lead. |
| [BatterySpace 8 × AAA NiMH](https://www.batteryspace.com/custom-nimh-battery-pack-9-6v-800mah-7-68wh-aaa-2x4-with-customer-provide-connector.aspx) | 47 × 41 × 20 | Non-lithium option to investigate only if required. Too wide for the current cradle. No verified wheel surge capability. Requires a matching charger and fresh voltage qualification. |

No pack here meets all gates. Keep the pack removable. Select an actual protected product with its charge method and lead before freezing the holder. A larger protected pack may justify resizing the enclosure.

## Service and evidence

All gauges sit at X −44, Y 0, bottom Z 102 mm. The existing allocation is 65 × 32 × 25 mm. The 58 × 30 × 25 reference leaves just 1 mm each side and **zero extra height within that allocation**. The tray starts at Z 130. The 62 × 34 × 27 trial adds 2 mm on each horizontal side and 2 mm above as a sensitivity test only.

- [Native review](fit.json) in the isolated E04 rear assembly includes the K9 frame, actual tray and board STEP, connector gauges, R09 envelope and a separate bounding check of the K9 drive parts. Original placeholder pack and solid cradle proxy are excluded. Seated 58 × 30 × 25 clears the tray by 3 mm. The 62 × 34 × 27 and 81 × 38 × 27 boxes leave 1 mm. At 81 × 42 × 27 the K9 frame touches. No assumed clearance for plugs or grip.
- Straight upward withdrawal by 140 mm intersects the tray and board even with a 58 × 30 × 25 pack. J3 and the R09 envelope also intrude. A 100 mm rearward pull clears those electronics for the three smaller gauges. [Native S31 shell review](shell.json) finds that **the fixed outer shell blocks every one of those rear pulls**. No new opening is assumed. Keep the single hood. First test releasing the obstructing electronics together, with accessible disconnects, before lifting the pack. Reject that arrangement if routine charging requires stripping down the robot. The combined service path remains open.
- The complete S31 model exceeded the installed helper's request size. [fit.py](fit.py) reuses the unchanged, SHA-matched S31 [current cradle](../../design/battery-corridor-review.json) and [replacement clearance](../../design/positioning-allowance-review.json) sweep evidence by containment. [shell.py](shell.py) checks the retained body 32 STEP directly. K9 and S31 checks remain separate. No full assembly replay, new cut, harness clearance, load test, inline drive trial or safety approval is implied.
- [study.py](study.py) reads the KiCad boards and planning files and checks pin availability, source hashes, fit findings and calculations. [Results](study.json) are local estimates. Recheck using Python with the KiCad 10 pcbnew module. Run fit.py and shell.py in that order for an isolated native replay with the installed Limo helper, then study.py. With no arguments each compares existing evidence. Only --write regenerates its own report.
