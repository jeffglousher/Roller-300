# Roller 300 · Can the controller balance the rear battery?

**Yes, with forward placement and adjustable trim.** Keep the factory charging end clear of the rear tire and body. Try the power assembly alongside the forward controller. Do not add ballast yet. This is a load estimate and a rigid envelope check for the mechanical team. No part is released.

[Interactive balance estimate](balance.html) · [Measured inputs](measurements.json) · [Recheck](check.py) · [Rear interface](../README.md)

## What has to balance

Use the axle at X0 Z123 in the K14 review, with positive X forward. For an [Anker A110B](https://www.anker.com/products/a110b-anker-prime-20k-220w-power-bank) at X−128 to +19, nominal center X−54.5 Z58, the level rear moment is 510 × 54.5 = 27,795 g·mm, or 0.273 N·m. The center of the battery is assumed to be at the case midpoint. If the shell pushes the pack 5 mm farther rearward, the 270 g hub must shift another 9.4 mm forward. A 5 mm internal center-of-mass error has the same effect.

The drive is symmetric to first order. Weight on the axle contributes zero static pitch moment. A centered frame below the axle does help it return to level. Motor reaction, acceleration, tire deflection and dock forces are outside this calculation.

| E04 center, using an assumed 35 g installed | Required R09 mass center ahead of axle | Front thermal lens beyond tires |
| --- | ---: | ---: |
| 63 mm behind, previous position | 111 mm | 34 mm |
| At axle | 103 mm | 26 mm |
| **90 mm forward** | **91 mm** | **14 mm** |

These are three lever arms for sizing. Only the forward one was screened for fit. The formula is (27,795 − E04 mass × E04 X − other signed moments) / hub mass. The thermal lens is about 46 mm forward of the loaded hub center. The 35 g allowance includes about 14 g of substrate for the 86 × 56 × 1.6 mm power PCB. Verify actual board, connectors, fasteners and mounting mass.

## What's in the 270 g estimate

| R09 item | g | Basis |
| --- | ---: | --- |
| Six largest housing parts | 133.5 | Offline X2D main filament. Cover 59.8, sole 26.1, face 14.8, back 19.0 and guides 13.8 combined. |
| Smaller spacers, stops, collars and light guides | 14.3 | Solid-equivalent allowance at 1.28 g/cm³ for 11.15 cm³ of additional geometry. |
| Pi with header and one Pixracer | 22.6 | [Pi](https://www.adafruit.com/piz2w) 10, [header](https://www.adafruit.com/product/2822) 2.1 and [R15 reference](https://docs.mrobotics.io/discontinued/pixracer-r15.html) 10.54. [3DR Pro](https://docs.3dr.com/autopilots/pixracer-pro/) lists 8.92. Both are proxies until the owned boards are weighed. |
| Three optical modules | 35.7 | [TC002C Duo](https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf) 30, [Camera Module 3](https://www.raspberrypi.com/documentation/accessories/camera.html) 4 and [depth PCB](https://www.adafruit.com/product/6574) 1.7. |
| R09 PCB, fitted components | 34.2 | Estimated 22.2 g substrate using 11.98 cm³ and [FR4 at 1.85 g/cm³](https://catalog.wshampshire.com/Asset/Ryertex-Grade-FR4.pdf), plus 12 g allowance for copper, connectors and components. |
| Fasteners, internal leads and miscellaneous hardware | 30 | Allowance. Reconcile once the leads and mount are fitted. |

Each row uses a part centroid or an approximate mounting position. Actual polymer distribution and lead weights are unknown. No credit is taken for a front display, speaker, optional audio, outer body, new battery restraints or bracket weights. At 240–300 g loaded and a fixed 46 mm offset, the lens projection needed with E04 forward varies from 26 to 5 mm. This is sensitivity, not a measured tolerance. Removing the 30 g thermal camera takes weight off the very front and requires rebalancing.

## Placement and limitations

The trial moves R09 forward about 75 mm and down 32.8 mm from the previous datum. The proposed box is X34.8…137.2, Y±47 and Z115…197.2. E04 is rotated onto one side at X47…133, Y59.7…76.3, Z72…128. The power assembly can trade sides if the harness permits. Check lateral balance and wheel access. A front guard must leave both cameras unobstructed.

K14 drive bounding boxes and the individual frame triangle bounds leave at least 11.8 mm to the hub and 6.5 mm to the power envelope. The floor lens is now at X111.8, Y0, Z115. The ideal 66° × 41° field clears the battery, plug reserve, drive, frame and power board. The closest conservative separation is 8.8 mm at the plug reserve. Keeping the floor camera in its existing seat is plausible. This excludes all new brackets, harness bends, light-pipe performance and optical vignetting. The battery still crosses the stock frame. A revised cradle is required. The earlier centered battery study does not verify this arrangement.

Aim for the combined suspended center of mass directly below the axle. As a sensitivity check, the pack, R09 and E04 alone give 25,706 g·mm of net vertical moment below the axle. Adding an illustrative centered frame based on two 125.69 g K14 half slices at solid centroid Z89.15 gives 34,215 g·mm. The final frame will differ. A 10 mm aft placement error of the hub gives nose-up free pitch of about 6.0° or 4.5° in those examples, using atan2(rear moment, downward moment). That lowers the charging center by about 13 or 10 mm. These are two static examples, not predictions of final pitch or a tolerance guarantee.

**Mechanical handoff.** Weigh the complete cassette with cameras and plugs. Find its mass center on a narrow support. Measure the pack's actual balance point and include its carrier separately. Size the bracket from those numbers. Provide fore–aft trim around the measured target, starting with roughly ±10 mm if clearances permit. Check the complete unpowered suspended body at the axle, both wheels free, and recheck the terminal height at rest. The guides and hard stops must absorb docking forces. Do not rely on servo torque to hold the charge position.

## Evidence

[volumes.py](volumes.py) reads the [R09 harness model](../../../hub-r09/harness/Harness.limo) into a private Limo session and integrates signed tetrahedra over exported triangles. [slice_mass.py](slice_mass.py) estimates six part masses by separate local slices using the installed Bambu engine checked against K14, PETG HF, 0.4 mm nozzle, 0.20 mm layers, five walls, 15% sparse infill, no brim or supports. Bambu flagged a cantilever on the cover and one guide. Use these numbers for mass planning only. All temporary slice files were removed. Neither script alters the CAD. No printer commands were sent.

Run `python -B check.py` with NumPy from this directory to validate the recorded values against the [K14 drive](../../../../design/roller-k14/review/views.json) and [frame mesh](../../../../design/roller-k14/mount/frame.stl). The HTML rounds the starting mass to 270 g. The source measurements retain the unrounded calculation.
