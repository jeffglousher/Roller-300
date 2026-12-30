# R07 direct camera dock and M4 wheel feedback

**Selected for development. Hold printing, layout release and motion.** One Pi carrier under the original or Pro controller takes an upward-facing USB-C data receptacle and two printed camera guides. A two-color region in the existing M4 wheel replaces the applied stripe label. Wheel readers remain optional. This is an electronics fit derivative. The mechanical owner's wheel, M4 assembly and shared CAD sessions are untouched.

[Interactive review](review.html) · [Limo module](module/Dock.limo) · [KiCad placement study](Dock.kicad_pcb) · [USB connections](ports.csv) · [Limo wheel](encoder/Track.limo) · [M4 checks](screen.json) · [Parts for two builds](../components.csv)

[Carrier close-up and assembly costs](estimate/review.html) · [Two-hub budget, assumptions and workbook](estimate/README.md)

## Camera interface

The old adapter was the USB connection beneath the camera. [TOPDON's manual, pp. 4 and 9](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo_User_Manual.pdf) shows an integral male plug, an offset lens, direct phone use and a supplied adapter for Windows. The published [71 × 42 × 14 mm](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf) size does not specify the plug datum. The model deliberately allows that full height for the body alone. The lens proxy moves 13 mm toward +Y when the camera is inverted. That offset is illustrative. Rotate the captured image as required.

* **J7 is the camera-facing USB-C receptacle on the carrier.** Electrically the carrier presents a downstream source port to the camera. Use a [GCT USB4145-03-0170-C](https://gct.co/connector/usb4145) vertical USB 2.0 receptacle, 16 contacts, 7.46 mm above the board. Verify the drawing revision, stencil and shell stake length for a 1.6 mm board. A six-pin charging socket cannot carry camera data.
* **One short internal cable remains.** The [Zero 2 W](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html) has a dedicated Micro-USB data port. Its 40-pin header has no USB data pair. A [directional Micro-B OTG lead](https://www.startech.com/en-us/products/uuusbotg8in) links that port, host end at Pi, to [Molex 1051330011](https://www.molex.com/en-us/products/series-chart/105133) at J8. The carrier then carries D+/D− to J7. Keep PWR IN separate. The side notch admits a cable during stacking. The boots and a 4 mm passage are gauges. A full 8-inch bend and routing test remains open.
* **Source behavior matters.** Use a [TPS25810](https://www.ti.com/lit/ds/symlink/tps25810.pdf) for CC attachment, VBUS switching and detach handling. Keep both charge selection pins low. Provision standard USB 2.0 power, up to 500 mA after configuration, within the shared Pi supply budget. The controller's 1.7 A typical limit requires separate branch protection. Qualify a [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) on the incoming USB VBUS branch for minimum and maximum trip, ramp, drops, reverse current and fault handling. Do not parallel J8 VBUS with the GPIO 5 V pins. The camera port is never a charging input for the robot.
* **USB path.** See [pin schedule](ports.csv). Join matching A/B data contacts close to J7 using [TI's USB 2.0 guidance](https://www.ti.com/document-viewer/lit/html/SSZTC87/GUID-E5AE2236-6116-4C43-8618-4F4AF8947651). Keep CC1 and CC2 separate. Use low-capacitance protection, continuous ground and a fabricator-confirmed impedance stack. This adds two sockets, a port controller, protection and passives. It removes the dangling USB-A junction and the elbow under the camera. No hub, additional CPU or USB firmware is needed for port attachment.
* **Test first.** Confirm the owned camera works on the Pi with the supplied lead, then with a standards-compliant direct data connection. Verify whether the supplied adapter provides any necessary function. Check high-speed negotiation, sustained capture, timestamps and power with CSI, lights and Wi-Fi active. Check unplug, short and recovery without actuator power. Linux capture, the physical connector fit and the live operator path are unverified.

## Mechanical interface

Coordinates below are local to the reusable carrier. Use X −33 mm translation on Roller, no rotation. Vehicle axes are +X forward, +Y left, +Z up.

| Item | Local mm | Assembly check |
|---|---|---|
| Cradle | Four Ø2.9 clearance holes at X73 and 87, Y ±14. Two printed rails with Ø5.6 counterbores. | Fit four M2.5 screws and captured nuts before inserting the camera. Verify insulation, screw length, fastener sweep and board deflection. |
| Socket | X81.5 Y0. PCB top Z176.6, socket lip Z184.06, support ledges Z185. | The assumed shoulder gap is 0.94. Measure insertion depth and case offsets. Adjust ledge height and shims to seat fully while carrying weight and side load on the rails. Never preload the connector. |
| Retention | Side and front guides, lid pads and open front aperture. | Remove front and lid first. Support the carrier and withdraw vertically. No housing clip, pad compression or pull-force qualification yet. |
| Enclosure | 102.35 × 94 × 82.2 including tips. The 4 mm local rise ends at X90.5. | Maximum calculated side radius 121.47 mm at the raised roof. 1.53 mm margin to the nominal 123 mm wheel circle excludes tire squash, vibration, cables and print tolerances. Do not treat it as guaranteed guard clearance. |
| Sensor geometry | Floor lens at installed X37, Z147.8. Forward depth at X62.35, Z160.8. Thermal at X62.3, Y13, Z206. | The forward half of the floor view is about 192 × 55 mm. Mask the rear chassis shadows. Verify the actual lens through the face. Keep a direct open path for thermal. |

[Native replay](module/assembly.json) covers 517 features, 96 bodies and nine named views. Views 04–06 show the seated camera, exploded lift and socket. [257 close pairs](module/contacts.json) include two mating cable gauges and four solid nut gauges around their screw stems. There are no other reported overlaps. Clearances apply to modeled shapes only. The [M4 desktop reopen](../../../design/modular-preload/M4/desktop.json) passed after its original assembly helper exited early. The check uses that reopened file's 67 bodies. Individual wheel triangle bounds refine false positives from the integral journals. The service illustration does not verify a swept removal path.

The [KiCad placement study](Dock.kicad_pcb) restores material across the old front opening, adds the four actual holes and a cable notch, and reserves J7, J8 and U7 on the drawing layer. These are mechanical reservations. The inherited [core schematic](../Hub.kicad_sch) passes ERC, board DRC and parity with the revised outline. USB, lighting and wheel circuits remain unimplemented. Keep [Hub.step](Hub.step) bound to this check. Start the electrical update from this outline, then repeat every check. Do not fabricate from either study.

## Printed encoder

Use **one wheel, two contrasting PETG colors** with the same compatible material family and process. The [native wheel](encoder/Track.limo) starts from the selected [M4 wheel-d](../../../design/modular-preload/wheel-d/wheel-d.limo). The native model separates 24 sectors from the dark body and retains them as white volumes. Each is 7.5° wide, 0.70 mm deep on the inboard lip, with the existing outer chamfer. The remaining 24 sectors are dark. No change to the TPU tread, journal, bearing seat, drive interface or intended outer geometry. Check interlayer strength and adhesion.

| Geometry-only files | Purpose |
|---|---|
| [Three-cycle coupon](coupon/M4-track.3mf) · [Native source](coupon/Trial.limo) | 45° at actual radius, 2.5 mm total depth. Test this first with the intended material pair, surface finish and slicer. |
| [Complete wheel](encoder/M4-track.3mf) · [Native source](encoder/Track.limo) | One assembly with two material objects. The outboard face is down. The marked face is 35.3 mm above the bed. |
| [Dark wheel](encoder/body.stl) and [light sectors](encoder/marks.stl) | Matched local-coordinate meshes. If the slicer drops material assignments, import together as parts of one object, preserve relative positions and orient together with Y143.7 on the bed. |

Both 3MF archives carry geometry and material names only. Neither is a slicer project or printer job. Assign the filaments explicitly and check both colors on the final rim layers, seam placement, purge, tool changes, plate clearance and supports. The monocolor M4 slice does not validate this derivative. The [offline test](materials.py) checks closed winding and samples the two surfaces at three radii and five angular positions per sector. All 720 full-wheel and 90 coupon points hit exactly one assigned material. The combined mesh volume differs from the original tessellation by −0.012%.

Aim one fixed [SEN0017](https://wiki.dfrobot.com/sen0017/) per wheel at R119.1 on the inboard lip at |Y|108.4. Starting sensor face |Y|95 gives **13.4 mm** gap. Target X80 and Z211.23. The bracket remains vehicle-specific. Use 3.3 V and validate the inputs before fitting. Visible black and white can look alike to an infrared reader. Test at 10, 13.4 and 17 mm with lateral offset, actual room lighting, both LED banks, dust and representative surface wobble. Reject any missing or double transitions. Check a full turn by hand for 24 rising edges. With Ø246 nominal tread each edge represents about 32.2 mm of wheel travel. One reader gives speed magnitude only. No direction, ground-slip correction or safe-stop inference.

## Evidence and scope

Run `py -B check.py` in this directory. [Wheel](wheel.py), [coupon](coupon.py), [deck](deck.py), [assembly](cradle.py) and [private captures](snap.py) are reproducible in new output paths with the installed tools. Preserve the source wheel and shared sessions. No changes to the mechanical prototype, physical hardware, printing or purchasing. Before release confirm the actual camera geometry, Pi USB load, routing, optical contrast, reader clip, loaded wheel clearance and positive retention.
