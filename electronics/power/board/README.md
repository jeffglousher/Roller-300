# Roller 300 · E04 power board · Rev C

**Routed for review, fabrication on hold.** One factory-assembled board per vehicle. Keep the Pi, Pixracer and sensors in the removable [R09 brain](../../hub-r09/README.md). All wheel power stays on the vehicle side. The two controller variants use the same board and the same plug assignments.

[KiCad project](Power.kicad_pro) · [Board](Power.kicad_pcb) · [Schematic](Power.pdf) · [STEP assembly](Power.step) · [Top view](top.png) · [BOM with prices](bom.csv) · [Placement](placement.csv) · [Pin map](connectors.csv) · [Cost model](cost.csv)

![KiCad render of E04 Rev C](assembly.png)

## Connector access and protection

[Rear mounting and protection plan](installation.md) · [KiCad top](top.png) · [Limo assembly](mount/Rear.limo) · [Bracket STEP](mount/Bracket.step) · [Fit check](mount/fit.json) · [Protection table](fuses.csv) · [Cable list](harness.csv)

**Left edge** groups pack and cutoff. **Top** groups the four R09 connections. **Bottom** groups the two servo outputs. J3 faces out through the top edge. The seven other connectors accept plugs from the component side. In the proposed vehicle position that side faces rearward.

F1–F4 are factory-fitted, one-shot Littelfuse 467 chip fuses. There are no electronic fuses or reset buttons. A single wheel fuse opening can leave the opposite side powered. Treat the separate drive isolation and return to service as critical. For a blown chip fuse, isolate the fault and replace or professionally service the board. Keep the pack fuse accessible.

**Next revision** · The [rated-load and reset review](ratings.md) recommends a circuit breaker on each wheel output, shared shutdown and one deliberate reset. Keep F0 accessible at the battery. [Calculated limits](ratings.json) distinguish component ratings from missing servo and controller currents. No change to Rev C copper or pricing.

## What the factory supplies

One 86 × 56 × 1.6 mm four-layer PCB with 60 parts from 26 orderable part numbers. Populate the front only. Reflow 53 surface-mount parts, including J1 and both hold-downs. The factory also installs seven through-hole connectors and solders all 22 contacts and shell tabs. Allow selective or manual work at the factory. Require a fully populated delivery with no home soldering or crimping.

| USD, one order | Two assembled | Five assembled |
|---|---:|---:|
| Five bare boards | 20.00 | 20.00 |
| Components including modeled minimums | 61.09 | 146.45 |
| Procurement and attrition allowance | 12.22 | 29.29 |
| Setup, stencil, feeders and fixtures | 89.97 | 89.97 |
| Placement, through-hole work, inspection, packing and review | 16.06 | 21.04 |
| Before freight | 199.34 | 306.75 |
| Estimated freight | 25.00 | 25.00 |
| **Order** | **224.34** | **331.75** |
| **Per assembled board** | **112.17** | **66.35** |
| Favorable to stressed order | 187–297 | 286–468 |

Start with two populated boards for qualification. Five saves about $46 per assembled unit and adds $107.41 to the order. Changes after testing may make three spares unusable. The extra soldering for all seven through-hole connectors adds only $4.30 for two in this model.

These are planning estimates in USD, dated 2026-12-29. No files submitted, live quotes, reservations or orders. Excludes sales tax, duty, powered tests, rework, any extraordinary parts minimums, external safety hardware, leads, housings, R09 and the rest of the vehicle. Five bare boards are a cost assumption. Confirm that the supplier permits a two-board assembly subset. Do not count on receiving any spare bare boards.

- The [BOM](bom.csv) totals $29.29 in fitted parts per board before lot minimums. Prices mix public low-volume breaks and explicit allowances. A distributor listing does not confirm stock in the assembly line. Lock the exact manufacturers, packaging and rotation before release. The 3.5 A fuse price is a family proxy.
- The [calculation](price.py) uses [JLCPCB Standard single-side charges](https://jlcpcb.com/help/article/pcb-assembly-price). It budgets $25.56 setup, $8.21 stencil, 26 feeders at $1.53, two $8.21 fixtures, $0.48 SMT per board, $3.58 plus $0.0164 per through-hole joint, X-ray allowance for U2–U4 at the aggregate quantity break, packing and placement review. Both fixtures and inspection are provisional. Allow 20% extra on parts.
- The low case uses 10% extra, no fixture, $12 fabrication and $18 freight. The stress case uses 25% extra, $35 fabrication and $40 freight. It also prices L1/L2 at [$3.80 each](https://www.lcsc.com/product-detail/C19191671.html), L3 at [$9.23](https://www.lcsc.com/product-detail/C5448588.html) and six output capacitors at [$1.49 each](https://www.newark.com/murata/grm32er71c226ke18l/cap-22-f-16v-10-x7r-1210/dp/84Y8928). These are sourcing scenarios, not bounds on a quote. Coil sourcing deserves attention first. [L1/L2](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7030/xal7030-472/) and [L3](https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal/xal7030/xal7030-332/) account for $8.97 of the base fitted cost. The 4.7 µH listing showed no stock at one distributor. Qualify saturation current, heat, DCR, pads and height before any substitution.

## Wiring one vehicle

Use one protected 3S source. The pack fuse, disconnect, high and low voltage limits and independent fail-off interlock are **external**. J2 → Q1 reverse-polarity stage → U1 high-side shunt → BUS_ALL. This plane feeds the two logic converters inside U3 and the send side of J4. The switched return powers U4 alone. All grounds are common. Use dedicated load returns and check ground shift. No additional processor, sensing board, telemetry lead or R09 copper change.

| E04 connector | Mate and pin order |
|---|---|
| J2 · XT30UPB-M | From the fused, protected pack via the master. 1 negative, 2 positive. No direct raw pack connection. |
| J1 · vertical JST GH6 | Straight six-wire lead to Pixracer POWER. 1 and 2 supply, 3 scaled total discharge current, 4 scaled bus voltage, 5 and 6 return. Physically separate from TELEM2. |
| J3 · USB-A | Short, low-resistance A to Micro-B lead to Pi **PWR IN**. 1 supply, 2 and 3 open, 4 return, shield grounded. Dedicated power only. The Pi data port still serves the carrier. |
| J4 · 2-circuit Mini-Fit Jr | 1 monitored battery positive out, 2 switched positive back to the drive regulator. **Both pins are positive.** Never ground either or bypass the interlock. With no loop, U4 lacks its supply. This is a power path, not a logic input. |
| J7 IN1 and J8 IN2 | Preterminated signal and ground pairs from Pixracer OUT1 and OUT2. 1 PWM, 2 vacant in the cable and electrically open on E04, 3 ground. |
| J5 LEFT and J6 RIGHT | Stock JR servo plugs. 1 PWM, 2 individually fused drive, 3 ground. IN1 routes to LEFT, IN2 to RIGHT. Unkeyed headers need positive retention and visible orientation. |

J4 on **R09** is telemetry. Always identify connectors by board and label. The user fits printed parts and plugs in purchased leads. Require an appropriately rated preassembled cutoff harness. The board has no cutoff relay, drive-enable firmware, latch, reset circuit or cutoff feedback input. The external system must open on loss of control and verify deliberate rearm. A fuse opening on one wheel can leave the other energized. Neither a CPU reset nor regulator auto-retry is a safe stop.

## Electrical margin and release gates

| Before output fuse | Nominal | Calculated screen | Constraint |
|---|---:|---:|---|
| FC_RAW, U3 ch 1 | 5.281 V | 5.216–5.354 V | F1 1.5 A nominal. The 70 °C example screens at 0.9 A. |
| PI_RAW, U3 ch 2 | 5.166 V | 5.102–5.237 V | F2 3.5 A nominal. Check 2.10 A allocation and 2.5 A supply target at the Pi. |
| DRIVE, U4 | 5.373 V | 5.305–5.442 V | [Provisional stall](ratings.md#wheel-stall-planning) 3 A per wheel, 6 A together. Zero margin against U4. Continuous capability unknown. |

The [audit](audit.py) evaluates 0.765 V × (1 + Rtop / Rbottom), independent 0.1% resistor corners, reference limits and feedback bias from [TPS54394](https://www.ti.com/lit/ds/symlink/tps54394.pdf) and [TPS56628](https://www.ti.com/lit/ds/symlink/tps56628.pdf). These are component screens at the specified electrical test conditions. They omit temperature drift, ripple, loop response, load steps, PCB resistance and cable loss. The 68 pF feedforward capacitors account for the lower-value feedback dividers. Verify stability and effective biased capacitance. The drive setting leaves room below U4's 5.5 V ceiling.

1. **Pi voltage remains open.** At 2.10 A the nominal path has 31.5 mΩ total to deliver 5.10 V. F2 alone is about [13.9 mΩ cold](https://www.digikey.com/en/products/detail/littelfuse-inc/046703-5NR/552306) for the same series and current, leaving about 17.6 mΩ for copper, sockets, contacts, cable and return. At 2.5 A the low corner allows only 41 mΩ total to the 5.00 V floor. At light load the high corner can exceed the 5.20 V project limit by 37 mV. Measure the actual harness, trim R12 if justified and reject any build missing P04 or downstream P06. A fixed setpoint alone cannot cure excessive harness loss.
2. **Controller limit.** The 3 A converter rating applies upstream. [JST GH](https://www.jst-mfg.com/product/index.php?lang=2&series=105) specifies 1 A per contact with 26 AWG. F1 and the populated cable do not support claiming 2.5 A at POWER. Verify actual peripheral load, contact sharing and heating on both controllers. The Pixhawk analog pinout is retained. Full source compliance remains open.
3. **Drive limit.** [INJS035-360](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) lacks published continuous and stall current. Check both loaded wheels, starts, a one-wheel fault, braking energy and heat in the closed installation. A [3 A header](https://www.digikey.com/en/products/detail/wurth-electronics-inc/61300311121/732-5316-ND/4846825) and a [3 A fuse](https://www.littelfuse.com/products/fuses-overcurrent-protection/fuses/surface-mount-fuses/thin-film-chip-fuses/467) cannot establish a 3 A continuous branch rating. Verify fuse curves and interrupt capacity against each lead and regulator current limiting. A converter can enter hiccup before a fuse opens.
4. **Protection and monitoring.** Size the pack fuse and cutoff for actual pack fault current, wire and DC interruption. Check inrush, input spikes, Q1 heating, current sensor heating, converter sequencing, PWM backfeed, fuse-open behavior and return faults. U3 PG1 gates both analog channels. Perform the [gain and isolation checks](../README.md) with the actual POWER lead and controller. Keep every [vehicle acceptance test](../../hub-r09/power-tests.csv) pending until measured.

## Layout evidence

The 2 mm corner clips surround four 3.2 mm unplated holes on a 78 × 48 mm rectangle. Hole centers are 4 mm from adjoining edges. Top power and control routing, In1 ground, In2 monitored battery, bottom switched drive input and signal routing, with ground pours on both faces. Specify the final copper and via plating with the assembler. J1, J2, J4 and wheel headers mate from above. J3 exits the upper long edge. Reserve room for plugs, fasteners, insulation, bend radius and service access before printing a mount.

- KiCad 10.0.9 [ERC](erc.rpt) and [refilled DRC with schematic parity](drc.rpt) passed. [Review record](review.json) covers the connector nets, fuse paths, monitor supply, assembly counts, corners and via bores. [CAM check](cam.json) verifies ten generated layers and compares all 109 plated and four unplated drill locations and diameters. Manufacturing outputs stay under local work/CAM-HOLD. No production package was submitted.
- [Limo import](mechanical.json) of the KiCad STEP completed in a private session. Modeled limits relative to the lower-left board datum are X 0–86, Y 0–56 and Z −2.20 to +14.40 mm. J2/J4 are simplified native Limo envelopes. J3 and U2 use similar KiCad library bodies. J3 drilling follows the [GCT print](https://gct.co/files/drawings/usb1130.pdf). The separate [mounting study](installation.md) checks simplified plug volumes and module placement. Physical acceptance is open.
- [Placement CSV](placement.csv) gives centers and KiCad anchors in mm from the lower left with Y up. Confirm machine rotations and pickup centers against supplier drawings. The board and [schematic](Power.kicad_sch) are editable. Run [review.py](review.py) with KiCad Python to check the saved files and regenerate exports, then [mechanical.py](mechanical.py) with the project's native helper environment to refresh the STEP receipt. To regenerate edited generator sources, run [circuit.py](circuit.py), export the KiCad XML netlist to work/n.xml, then run [layout.py](layout.py) with [copper.py](copper.py). Regeneration replaces native design files. Preserve any manual edits first.
- Run [mount.py](mount.py) with a new folder name to build a private Limo study. [capture.py](capture.py) uses the existing private-session capture harness on the reviewed mount folder. Refresh those links after any board regeneration. Run [planning.py](planning.py) with KiCad Python to check the associated source hashes, routing allowances and fuse screens. Physical test results belong in the [vehicle register](../../hub-r09/power-tests.csv).
