# Roller 300 · R06 sensor and compute assembly

> Archived geometry. [R07](../hub-r07/README.md) supersedes the tray, mounting datums, LED allocation and plug clearances below.

**[Review the current package and both installations](package/README.md) first.** This page records the optical design and original P08 fixture. Use the [new tray](package/tray/Package.limo) and [controller-specific hardware](package/controllers.md) for the current mechanical study. The P08 tray, towers, marker locations and old lift results below are historical.

**28 December 2026 · [Current electronics index](../README.md) · Hold fabrication.** Lift out the Pi, selected Pixracer, cameras and one forward depth head as one unit. Use one custom PCB. A printed support carries the Pixracer independently so its mounting and vibration isolation can be adjusted without changing copper.

[KiCad project](Hub.kicad_pro) · [Core schematic](Hub.kicad_sch) · [PCB](Hub.kicad_pcb) · [Core BOM](core-base-bom.csv) · [Core pin map](core-pin-map.csv) · [Connections](interfaces.csv)

[Interactive CAD review](review.html) · [R06 on M2](R06-in-Roller.limo) · [Hub only](R06.limo) · [KiCad render](top.png) · [Study STEP](Hub.step)

## What the assembly contains

| Shared assembly | Roller-specific installation |
|---|---|
| Pi Zero 2 W with 40-pin header, HDC2080, INA219, one switched range port and one planned lighting circuit | Original Pixracer on independent supports with its arrow toward +X. Keep it level, isolated from bracket stress and accessible for programming. |
| Clip-on thermal cradle, replaceable ToF bracket and a rigid underside camera bridge | Reuse P08 mounting coordinates. The proposed forward supports land on the M2 spine. Rear tray attachment and positive retention remain open. |
| Four proposed front mounting axes on a 30 × 58 mm pattern. | The dock and fastener lengths depend on the vehicle. Protect sensor alignment from shock. The optics should load the printed forks and supports, never the Pi header or USB connector. |
| One internal TELEM2 lead, one SH4 for range A, one thermal USB chain and one CSI ribbon. The floor lights need no harness. | External Pi PWR IN, Pixracer POWER, actuator signal/returns and any safety leads still disconnect. Leave high-current power, protection and drive cutoff on the vehicle. |

Use a short straight GH6 lead between J4 and TELEM2. A custom Pixracer board would still need this connection. Keep J3, U2, R2, C3, C4, U6, C8 and C9 unpopulated. Leave channel B disabled. GPIO25 stays on the inherited enable net. Keep GPIO13 unused.

The selected **87 mm deep × 98 mm wide** L-shaped PCB includes the Pixracer recess and rounded thermal pass-through. Confirm milling, clearance and assembly costs before a batch. Earlier boards are archived. Retained for comparison.

**Core electrical check.** [KiCad verification](check_core.py) checks schematic rules, board rules, parity and the netlist against 137 contacts, 18 fitted components and eight unpopulated parts. The mechanical drawing reserves space for lights. GPIO18 is still marked NC in the schematic. Add the light circuit, update the pin map and BOM and rerun checks before release. The core BOM excludes the lighting parts, external modules, cables, brackets and hardware.

## What faces where

Coordinates in mm. +X forward, +Y toward the left wheel, +Z up. M2's wheel axis is X0, Z123. The study retains the original P08 Pi and controller datums in an independent assembly. Use M3 for fit checks. Preserve the source chassis datums.

| Equipment | Modeled location | Interface and limits |
|---|---|---|
| Pi and R06 | Pi at X−7…23, Y−57…8, Z158.5. Board lower face Z171.25. | Pi GPIO socket underneath. Four Pi stack axes at X−3.5/19.5 and Y−53.5/4.5. Leave an antenna keepout after identifying the real board. No blanket copper fill on the extension. |
| Original Pixracer | X−14…22, Y19…55, Z158. | Separate 36 mm outline. The dark stack represents a height allowance. Measure actual 30/30.5 mm pattern, grommets, arrow, ports, cable bends and card access. |
| TOPDON TC002C Duo | 71 × 42 × 14 case proxy, X55…69, Y±35.5, Z174…216. Forward lens proxy at (72,0,195). | Turn the clamped camera until the USB-C plug points down. Rotate the image in software if necessary. A replaceable retainer must accommodate the real lens location, integrated plug, pad thickness and extraction. Keep the thermal path open. |
| Front depth | Forward at (82.5,0,150.795), below thermal. | [Adafruit 6574](https://www.adafruit.com/product/6574) VL53L7CX on a vertical bracket, horizontal SH4 exit. One head on J2. The [60° square view](https://www.st.com/en/imaging-and-photonics-solutions/vl53l7cx.html) spans 296.6 mm at about 257 mm from the lens, roughly 216 mm past the front of a level wheel. Near corners remain blind. |
| Floor image | Down at (66,0,118), wide dimension across the wheels. | [Camera Module 3 Standard](https://www.raspberrypi.com/documentation/accessories/camera.html). A 66° × 41° view covers about 153 × 88 mm on a flat floor. A 102° × 67° wide version has possible spine and wheel obstructions at this position. |
| Four mounting axes | X43/73 crossed with Y−29/+29. | 3 mm round trial holes for M2.5 clearance. Check head diameter, washers, inserts, spacing, cable access, print orientation and strength. These are proposal dimensions. |

[Installed view](roller.png) · [Open chassis](chassis.png) · [Assembly](hub.png) · [Underside](underside.png) · [Side](profile.png)

## Do we need a USB socket?

Use the [Pi's OTG data port](https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/) and a flexible adapter. The 40-pin header has no USB data pair. An extra carrier socket still needs a USB connection to the Pi. Avoid a stiff adapter stack supporting the camera.

1. Inspect the owned TOPDON kit. If it includes the PC adapter from [manual §3.2](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo_User_Manual.pdf#page=9), test **Pi data Micro-B → [OTG host lead with USB-A socket](https://www.raspberrypi.com/products/micro-usb-male-to-usb-a-female-cable/) → TOPDON PC adapter → camera USB-C plug**. The [sell sheet](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf) lists a different cable set. Check the actual ends. The Pi power socket stays dedicated to power.
2. The 20 × 22 mm opening admits the trial 14 × 15 mm boot with 3 mm minimum port clearance. The trial boot extends 36 mm below the camera with only **3.5 mm left to the bridge**. Prefer a short right-angle flexible exit directed sideways within that space. Do not bend a straight cable into the remaining gap. Confirm the plug axis, boot length, cable minimum bend radius, retention and available withdrawal room before selecting a lead. Move the cradle or enlarge the route if needed.
3. Confirm high-speed enumeration, modes, supply, frame age and reconnect behavior on the owned unit before relying on it. Linux evidence remains preliminary. See the [thermal study](../thermal.md). Reconcile the actual field of view and calibrate orientation. Ordinary glass can [reflect long-wave IR](https://www.flir.com/discover/home-outdoor/can-thermal-imaging-see-through-walls/).
4. The floor camera uses the Pi's separate CSI port and a [22-pin mini to 15-pin standard ribbon](https://www.raspberrypi.com/products/camera-cable/). Try the 200 mm length only after tracing the routing. Fit and latch before stacking. Protect it from contact with cables, power converters and the moving wheels.

## Lighting and tracking

**Use four white floor emitters on one switch.** Wheels block direct side beams. Omit side markers and near-IR. The [thermal camera works in darkness](https://www.flir.com/discover/rd-science/can-thermal-imaging-see-through-fog-and-rain). Avoid adding another source near the [940 nm range emitter](https://www.st.com/resource/en/datasheet/vl53l7cx.pdf).

The native model shows two outer floor locations (67, ±36) and two unused front marker positions. The subsequent [shadow study](shadows.json) adds two **proposed** fill locations (55,19) and (55,−47) on the underside. Coordinates are X,Y at Z169.25. Those two fill sites are analytical targets, absent from the CAD snapshot. The asymmetric sites keep two paths to the floor centre despite the USB and bracket shadows. Retest with actual optics, harness and moving chassis.

| Level floor, 187 test points | Blocked from all emitters | Paths to centre |
|---|---:|---:|
| Two outer emitters | 45 | 0 |
| Outer plus symmetric fill | 3 | 1 |
| Outer plus offset fill | **1** | **2** |

The offset set leaves 1–8 blocked points at the five sampled pitches from −15° to +15°. These are geometric ray tests against component boxes, excluding board volume above the emitters. Printed fork rails are tested separately. No brightness, scattering, thermal or glare prediction. Include matte baffles and keep the HDC2080 vent free.

* **Circuit proposal.** Reserve GPIO18 / physical 12 for one 3.3 V logic-compatible low-side switch. Bias it off during boot. Give each LED a resistor from regulated 5 V. With a provisional 3 V LED drop and 220 Ω per branch, four LEDs draw about 36 mA total and take 0.18 W from 5 V, ignoring switch losses. Check worst-case current, header and supply margin, heat and actual exposure. Use steady light during capture. Keep LED current off GPIO.
* **Tracking proposal.** Use fixed focus and calibrated lens distortion. Correlate image and Pixracer attitude timestamps, remove angular motion, compensate the 66 mm forward offset and estimate translation only on a well-observed floor plane. Scale with calibrated height and pose. Reject translation estimates when height or floor geometry is uncertain. At 10° nose down the view centre moves from 66.0 to 45.3 mm ahead of the axle even at rest. Verify pitch-only tests before treating flow as vehicle travel.
* **Performance target.** At 640 pixels across the full view the nominal sampling is 0.24 mm per pixel. At a theoretical 0.786 m/s with a 246 mm wheel and 61 rpm, motion alone spans one pixel in about 305 µs. Check exposure, texture, rolling-shutter distortion, latency, dropped frames and thermal throttling with USB and Wi-Fi active. This is sampling, not accuracy. Test carpet, tile, dark and glossy floors, slopes and wheel slip. Reject stale, blurred and low-confidence motion. Compare against measured travel. No precision or simultaneous frame rate is established.
* **Control.** Keep custom drive, arming, neutral, expiry and independent stopping on Pixracer. Use its motion sensing first. Validate any time/pose difference from the camera mount. Camera and thermal workloads must not delay safety traffic. [Robot Studio](../control.md) still needs its live link. The interactive file is a design review only.

## Fit results and remaining decisions

The [native pairs](pairs.json) contain 41 comparisons. Two solid plug boxes include their own mated sockets. Three real design conflicts involve the old S31 hood, which overlaps the TOPDON, the larger board and the depth board. **Use an open evaluation fixture, then design a new cover** with an unobstructed thermal aperture, separate depth opening and downward aperture. The 8 mm-wide Pi power plug gauge leaves only 0.10 mm at P08. Check strain relief and widen the printed relief if necessary.

**M3 fit reference.** The [bounds check](check_m3.py) applies all five M3 substitutions to the 77 installed body IDs and screens them against 37 R06 bodies. It found the same contact and lift candidates and the same four-emitter shadow results as M2. The open thermal, depth and Standard camera sightlines clear the nominal boxes. The cover, cables and actual lens positions remain unverified. Repeat exact contact and removal checks with the finished supports and installed plugs.

**Prior M2 evidence.** The [geometry screen](geometry.json) uses 37 hub bodies and all 77 M2 installed bounds. Ideal sightlines are clear with no cover, both thermal angle cases, centred proxy lenses, standard floor camera and no cables. The [R06 installed native document](R06-in-Roller.limo) uses selected source-matched M2 solids for readability. It omits fasteners, battery, bundle and guards. The [travel check](travel.json) samples the six possible P08 conflicts with actual M2 solids. For each rise interval, the smaller endpoint clearance minus half the interval gives a lower bound because distance changes by no more than travel. The six pairs retain at least 2.55 mm over a 44 mm vertical lift. Fork seats are contact surfaces and clear upward. This does not certify a complete removal path.

**Next design gate.** Prove the real thermal lead and lens datums, CSI path, Pi power plug, Pixracer grommets and access. Check axle balance and gravity return with the 3S pack, board, tall camera and nose hardware installed. Complete the bracket joints, camera holes, positive dock and rear restraint before printing. Validate LED placement and Pi capture load before freezing copper or populating a batch. Existing power, motion and service gates remain in [installation](../installation.md). No purchases, physical tests, deployment, fixture changes or release are included.

## Evidence and continuity

Run from the checkout root with KiCad 10 installed.

```powershell
py -B electronics/hub-r06/check_core.py
py -B electronics/hub-r06/check_m3.py
py -B electronics/hub-r06/lighting.py
```

The M3 check also validates the retained M2 evidence. [Layout](layout.json), [installation](installed.json) and [captures](captures.json) bind the original CAD inputs. The mechanical references are [M3](../../design/modular-fit/README.md) at 4079596 and [M2](../../design/modular-drive/README.md) at 9fbb3fe. The electrical origin is R05 at d35989b. [Initial outline import](floorplan.py) requires a new scratch PCB path. Do not regenerate the active project from it. Keep new evidence in an isolated directory. The [assembly](assembly_study.py), [installation](integrate.py), [capture](capture.py), [contacts](fit_check.py) and [travel](travel.py) scripts describe the recorded native Limo CAD study.
