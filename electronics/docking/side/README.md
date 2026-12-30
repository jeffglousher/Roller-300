# Roller 300 · Rear wall dock with a low, horizontal pack

**Current handoff to mechanical design** · [Rear charging face and wall interface](rear-interface.html). Roller reverses against a shallow wall-mounted A1903. The A110B stays horizontal and low. Its factory charging end must project beyond the rear envelope of the tires and body so the dock can reach it without entering the chassis. Keep the case supported and ventilated. The mechanical team owns final position, balance, stops, retention and clearance through the docking motion.

For a level K13 example, both treads end at X−123. Assuming the shell stays inside that plane, a provisional 5 mm projection puts the contact face at X−128 and the USB end at X+19. A 23 mm base with no additional bracket depth leaves 28 mm from wall to tire. Add actual mounting or cable clearance to that distance. If the shell extends farther back, use its rear face as the datum. Target only enough extra projection for reliable contact over the measured pitch and tolerance range. Allow the full base to seat before the stops take the load, with pin compression limited by the chassis. Keep the pack out of the impact load path.

This moves the 510 g pack midpoint 54.5 mm aft, giving an estimated rearward pitch moment of 0.273 N·m at level. Check the complete suspended mass and parked trim. The USB-C plug now exits near the axle. Retain the stock 5 A e-marked lead from A110B C1 to [E04 J2](../../power/usb-pd/README.md). Recheck cable bend, strain relief, the floor camera and lights before relocating any optics. No PCB change requested. Vertical use of the base, alignment, retention through a reset and drive-away release remain unqualified.

**Forward balance study** · [K14 clearances and mass estimate](balance/README.md) · [Interactive calculator](balance/balance.html). With the 510 g pack at X−54.5, try the loaded R09 hub center near X+91 and the E04 assembly near X+90. That puts the front camera about 14 mm past the tires and may preserve the existing floor camera seat. Actual masses, fore–aft trim and the new frame remain open.

## Archived centered-pack study

The following K13 evidence describes the earlier recessed arrangement only. Its dock reach, balance, clearances and optical conclusions do not apply to the new handoff. The 3 mm projection in this study was measured from the sled and left the face 49.5 mm inside the tire envelope.

[Previous side and plan views](review.html) · [Independent native Limo study](LowRear.limo) · [Results](study.json) · [Approach](approach.png) · [Side](side.png) · [Core](core.png) · [Sled](sled.png)

## Package

X points forward, Y toward the left wheel and Z up from a flat floor. All distances are in mm. The axle is at X0, Z123. The [A110B](https://www.anker.com/products/a110b-anker-prime-20k-220w-power-bank) is a 510 g, 147 × 50 × 44 envelope here. The [A1903](https://www.anker.com/products/a1903-anker-prime-150w-charging-base) is a 103 square by 23 deep envelope. Confirm the actual port and contact offsets, pack rotation and footprint before designing locating surfaces.

| Item | Nominal result at level rest |
| --- | --- |
| Pack | X ±73.5, Y ±25, Z36–80. Geometric center at Z58, 65 below the axle. |
| Sled and lower cross tie | Sled starts at Z34. Tie underside at Z30 gives 30 static ground clearance. The current K13 frame alone starts at Z54. |
| Charging end | At X−73.5, 3 beyond the local sled, recessed 49.5 from the rear wheel tangent. The bumper tips extend another 5 beyond the pack. |
| Dock | 40 bracket plus 23 base reaches 63 from the outermost wall or skirting plane at X−136.5. Tires stay 13.5 from that plane. The fixed base has just 6.5 beneath it. |
| Cable | C1 points forward into a 36 long plug reservation. Take the 5 A e-marked cable up to E04 J2. Actual bend, strain relief, routing and unplug access remain open. |

Placing the long dimension fore–aft puts the midpoint directly under the axle. For uniform mass the pack alone then has zero static pitch moment at level. Its restoring moment coefficient is about 0.325 N·m times the sine of the pitch angle. The previous upright study put the same midpoint 105 forward and 48.5 higher, producing 0.525 N·m nose-down at level. The complete suspended body should have its measured center of mass below the axle with the desired trim angle. Weigh the fitted pack, wiring, servos and upper stack and confirm free pitch with drive disabled. Wheel mass centered on the axis adds no restoring moment.

## What the model establishes

[study.py](study.py) replays the [K13 source](../../../design/roller-k13/review/views.json) in an isolated Limo process. The stock frame and nominal pack intersect by 46,900 mm³. The derivative replaces the central obstruction with a 54 wide by 48 high passage, two return webs and a 4 thick lower tie. The frame mesh has one connected component and no open or nonmanifold edges. This does not establish frame stiffness or printability.

The pack has 2 to the modified frame before inserting the liner, and 7.97 to each exact servo solid. Conservative servo bounding boxes give 5.25. The two servo/frame interfaces retain contact without overlap. The nominal base seats against the pack at the same travel as the two side stops. Base-to-sled gap is 3. Base-to-bumper side gap is just 2. Selected solid pairs use native interference checks. Straight approach checks against installed drive and R09 component bounds are conservative. The R09 and E04 blocks in the CAD are location references. The bumper arms, sled, plug and station blocks are space reservations. Final retainers, load paths into the frame, cable guides, float travel, shell and assembly tolerances are absent.

## Floor tracking

The existing lens at X37 Y0 and all four downward LED axes intersect the centered pack. Reversing the approach does not cure this. Keep the front thermal and depth views. Try the existing [Pi Camera Module 3 Standard](https://www.raspberrypi.com/documentation/accessories/camera.html) on a separate printed seat connected by CSI flex. Use a lens center of X88 Y61 Z115 and the 66° dimension along X. The nominal 41° crosswise field then sees about 149 × 86 of floor. The nominal near focus is about 100. Verify focus through pitch travel, parallax, calibration, cable support and actual texture at speed.

[check.py](check.py) compares this sight volume against component bounding boxes, with each field expanded to its widest section at each obstacle's lowest height. The smallest separating interval is 4.22 at the sled and 2.44 at the wheel with each half angle increased by one degree. This is a geometric screen. In the plan view the proposed lens and floor footprint are overlays, separate from the native model.

Try guide exits at X46 and 56, Y±38, Z125. Ideal central rays to X88 Y±61 on the same side clear the bounds. The +Y pair serves the camera patch, the opposite pair supplies general ground light. Test guide bend losses, light spread, glare, shadows and exposure before choosing the routing. No PCB change is assumed.

## How to dock

1. Use a rear-facing alignment cue and slow final approach. Front-facing sensors cannot confirm a clear reverse path. Add tapered guides on the fixture that engage the chassis before any pin reaches the pack. Guide yaw and pitch, then approach square to the contact plane. Keep the complete base intact, supported and ventilated with protected mains cable clearance. Allow for floor dirt, trim, plug exit and cleaning.
2. Let two adjustable stops take the load through reinforced frame mounts. Center the base on a compliant support with limited travel. At ±3° pitch the rear center moves up to 3.94 vertically and 3.50 longitudinally plus the face tilt. A rigid arrangement has little tolerance. Measure the actual contact compression, pin travel, magnet force and breakaway load. Set final stops from measurements. The nominal flush faces in CAD allow no prescribed preload.
3. [Anker's guide](https://support.anker.com/s/articlemanual?pn=A1903) specifies placing the pack upright. [ChargerLAB](https://www.chargerlab.com/teardown-of-anker-prime-150w-charging-station-a1903/) identifies a centered magnetic pin array. Its centering action could help. Holding and separating forces in this orientation are unverified. Get manufacturer guidance on wall use before relying on it for unattended charging.
4. First check a nonpowered fixture and dummy load, including reverse entry, pitch error, mechanical capture without motor torque, and low-force departure. Prove that parked restraint survives a power interruption and can release. For later supervised electrical qualification, verify actual charge input, thermal behavior, pass-through and restart. USB output alone does not confirm charging. Require drive inhibition through reboot and a fresh arm command. Do not modify mains or pack internals.

## Evidence and scope

Recheck the stored results with `python -B check.py` from this folder. [capture.py](capture.py) reopened the derivative on a private desktop. [Capture hashes](captures.json) bind the four images to the saved model. The study and capture scripts expect fresh destinations and refuse to overwrite the saved model or images. Native views 30–34 show approach, side, charging end, underside and seated geometry. Views inherited from K13 refer to the modified geometry in this copy.

The local study belongs to Roller electronics. Keep it within 8 MiB while this decision is open. Retire only after a verified replacement and review of active dependencies. The next physical decisions are measured contact travel, mechanical retention, connector orientation and loaded body balance. This study authorizes no machining, printing, powered tests or purchases.
