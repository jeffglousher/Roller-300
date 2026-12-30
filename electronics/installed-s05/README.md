# Roller 300 · Installed S05 and R10 electronics draft

[Interactive assembly](review.html) · [Limo presentation](Installed.limo) · [Native rear](rear.png) · [Front](front.png) · [Controller](open.png) · [Power](power.png) · [Overhead](top.png) · [R10 in KiCad](hub-r10/Hub.kicad_pro)

## Installed assembly

Select **Rear** to see the two complete wheels, battery between them and controller above the opposite side. Drag to rotate. **Front** shows the thermal camera. **Cutaway** hides wheels and panels. **Controller** and **Power PCB** isolate the module from opposite sides. **Overhead** hides the shell only. **CAD view** switches to native screenshots.

The first six views show the S05 geometry with the R09 carrier, Pi Zero 2 W, mRo Pixracer Pro and Rev G supply. The original controller alternative, service gauges and wall base are excluded. The battery is an A110B size envelope. Flexible leads, strap closures, servo wiring, sensor optics and contact details require real hardware. These are CAD views, not evidence of a completed build. No mechanical geometry was changed. The [original study](../stack-05/README.md) retains its checks and limitations.

[Presentation record](presentation.json) and [reopen evidence](captures.json) cover 1,568 native features, 22 views including the original 11, nine private native captures and 316 visible bodies in both complete views. The display copy only changes visibility and adds views. The viewer uses 282,756 triangles from the same native construction, coordinates rounded to 0.01 mm and distinct colors for the boards. Use the Limo document for dimensions. The full vehicle has the old R09 internal clearance blocks for optional inputs. The R10 concept is shown separately.

## R10 wheel feedback

[Board](hub-r10/Hub.kicad_pcb) · [Schematic](hub-r10/Hub.kicad_sch) · [KiCad top](hub-r10/top.png) · [Part list](hub-r10/review-bom.csv) · [Placements](hub-r10/review-cpl.csv) · [Pin map](hub-r10/pins.csv) · [Checks](hub-r10/comparison.json)

The R09 build excludes both tachometer inputs even though the offline Rev G guard relies on wheel pulses. R09 also placed the left input on the right of the installed robot. R10 keeps the copper and moves the designators and signal names to match physical sides. No live software was updated. Use this mapping only with the R10 candidate.

| Robot side | Hub connector | Series part | Pi header | Pi BCM | Separate Rev G servo output |
|---|---|---|---|---|---|
| Left, +Y | J5 | R18 | 18 | 24 | J5 |
| Right, −Y | J6 | R19 | 16 | 23 | J6 |

Each hub input is a BM03B-SRSS-TB vertical JST SH connector. Pin 1 is ground, pin 2 is PI_3V3 and pin 3 is a conditioned 3.3 V pulse through a 1 kΩ RC0603FR-071KL. The hub and power board each have their own reference numbers. Never connect a powered servo lead to the tachometer input. The robot side is defined looking forward. On the KiCad render the vehicle front is down, so the left wheel connector is on the viewer's right. J8 remains installed in the design. The installed KiCad library lacks its specified Molex 105133-0001 STEP, leaving pads visible there in the render.

**Factory draft only.** Fit the two sockets and two resistors in the existing top-side process. This yields 55 surface parts and the factory-soldered J1 socket, 56 placements per board. The review table carries forward the J1 body center instead of its raw pin-1 origin. Do not reuse the R09 stencil or placement files. R10 requires a new controlled paste check, footprint orientation check and assembly approval before release. The remaining unpopulated parts are J3, U2, R2, C3, C4, U6, C8 and C9.

## Evidence and next decision

- **High confidence in file consistency.** KiCad [ERC](hub-r10/erc.rpt) and [DRC](hub-r10/drc.rpt) returned zero reported violations using the project settings, including schematic parity and zone refill. The reports list ignored checks. The four copper Gerber comparisons matched after omitting net attributes and timestamps. Only Pi physical pins 16 and 18 changed net assignment when comparing the two schematic netlists by reference and pin.
- **Fit screen only.** The [port study](port-fit.json) retains the original R09 physical site names. R10 J5/R18 occupy the R09 J6/R19 sites and vice versa. At both locations, the KiCad library bodies and nominal 8 × 4 × 11 mm plug envelopes plus a further 19 mm of vertical travel had no detected overlap with nearby modeled hardware. The smallest lateral plug margin to a resistor was 0.6 mm. The left plug has 1.8 mm to the telemetry harness gauge. Wire bend, opening access and actual mating force are untested. The 0.09 mm separation at the board in the fit record reflects the component seating datum.
- **Simulated behavior only.** Replayed the [Rev G guard](../power/rev-g/guard.py) against the R10 netlist in a temporary folder, changing only the two asserted header-pin numbers. All prior outcomes matched. With a 15 rpm command and no qualifying pulses, the example removed RUN after 500 ms. This neither measures physical stopping time nor resolves the current rejection of commands below 15 rpm.
- **Next electronics task.** Select and qualify the two optical pickup heads and leads, including bias, conditioning and transient protection. Check independent left-only and right-only pulses, stale reports and loss of either sensor. Resolve crawl speed behavior before movement. The pulse count and timing targets are provisional. The Pi must relay fresh per-wheel results to the Pixracer. No controller integration or physical test has occurred.

This is a focused change check. Datasheet-level verification, EMC, SPICE, factory release, powered testing and production files are outside this pass. Run `python -B validate.py` for source checks with the project Python. The build scripts target this study directory only. Preserve this revision and use a fresh sibling for regeneration. Electronics owns the local review under 24 MiB until superseded and unreferenced. No changes were made to the S05 source, original carrier, Rev G, printer or running hardware.

