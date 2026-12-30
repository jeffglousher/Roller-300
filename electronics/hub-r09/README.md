# Roller 300 · R09 carrier and printed housing

**Two fully soldered carriers. Home-printed housing and mounts.** The supplier populates each board completely to the fitted BOM, including the Pi socket and USB anchors. You install the boards, cameras, sensors and preterminated leads at home. No soldering or crimping is required. The Pi and Pixracer remain removable. **Hold fabrication.** The mechanical model covers fit and installation order. Printable parts still need detailed retention and clearance checks.

[Home assembly](assembly.md) · [PCB assembly](factory.md) · [Design review](review.html) · [PCB](Hub.kicad_pcb) · [Schematic](Hub.kicad_sch) · [PDF](Hub.pdf) · [Native fit study](installed/Dock.limo) · [Inventory for two](components.csv) · [Connections](interfaces.csv) · [Pins](pins.csv)

## What powers the brain

Plug **PI PWR** into the Pi and **FC POWER** into the controller. Both are required for normal operation. The Pi supplies the carrier over J1 and sends USB host power through J8 to the switched J7 thermal dock. J4 transfers data with the controller and has no power connection. The two wheel feeds stay on the vehicle. Qualify full continuous drive loads while checking both brain inputs.

[Input and load review](power.html) · [Power architecture](power.md) · [Calculated budget](power-budget.json) · [Acceptance by build](power-tests.csv) · [Battery context](power-trace.html) · [Battery monitor schematic](../power/Monitor.pdf)

## What the carrier connects

[Explore the five fitted ports in KiCad and Limo CAD](views/index.html) · [Controller and cable views 18–21](views/ports/Ports.limo) · [Six-pin lead reach check](cables.md#six-pin-lead-reach)

The port review uses the [current harness model](harness/Harness.limo) and a copy with four extra named views. Both retain the same 868 modelling features. See the [open front](views/open.png) and [bridge over both Pi plugs](views/wiring.png) for the original view selections. Run `py -B views/check_ports.py` from this directory to check the source files, images and six-pin reach estimates. Keep the review with R09 until the next verified port layout replaces it.

The [design methodology](../design-methodology.md) uses Pixhawk DS-009 on controller interfaces and 3.3 V Qwiic for local I²C modules. The five fitted connectors already match. The carrier has no servo power rail.

| On the assembled PCB | Routed connection | What you plug in |
|---|---|---|
| J1 · 40-pin socket | 5 V and 3.3 V from Pi to carrier, ground, I²C, UART, control GPIO and both light PWM outputs. Only the assigned pins are used. | Header-equipped Pi directly into J1 |
| J4 · Pixhawk telemetry | Controller TX to Pi RX through R6, Pi TX to controller RX through R5, shared ground. Pins 1, 4 and 5 stay open. | Straight GH6 to TELEM2 or Pro U3/T2 |
| J2 · Qwiic | U1 switches 3.3 V. U3 selects the depth bus and allows reset. R4 and U5 measure the branch upstream of U1. | SH4 to the forward depth board |
| U4 and U5 | Enclosure temperature and humidity, plus depth-branch current and bus voltage, on the Pi I²C bus | None |
| J8 to J7 · thermal dock | USB data pair, ESD protection, U8 current limiting and latch-off, U7 Type-C attachment and switched power. Pi enable and fault lines. | Pi USB data to J8 via OTG. TOPDON directly into J7 |
| Q1/Q2 and D1–D6 | Two independent dimming channels, default-off bias and individual LED resistors | None |

Four internal cables remain. Three meet the carrier at J4, J2 and J8. The fourth connects the downward camera directly to Pi CSI. J3 and the optional wheel inputs J5/J6 are empty footprints. The [vehicle power board](power.md#vehicle-power-board) supplies FC POWER, PI PWR and both servo plugs. The shared drive cutoff and any CAN device stay off the carrier.

## Cable selection

Follow the [wiring guide](cables.md). Keep the four internal leads with the removable hub. Use the [updated native harness study](harness/Harness.limo) for the rear cap, lid, depth head, right rail and front opening. The earlier [seated model](installed/Dock.limo) remains the datum for the unchanged parts. Check plug reach, cable travel, current limits and both controller layouts before release.

The [pair budget](pair.csv) allows $6.50 for each [MRC0206](https://store.3dr.com/mrc0206-6-pin-jst-gh-to-6-pin-jst-gh/) using the upper end of the listed range, plus $2.51 for each [Qwiic-compatible 5524](https://www.pololu.com/product/5524). Check kit lengths and continuity before sourcing. Allow for lacing within the hardware allowance. Power and drive harnesses remain vehicle items.

## What changed

* The 86 × 95 × 1.6 mm PCB uses one upper placement side, 51 SMT parts, one top-inserted 40-contact socket, 180 surface joints, 47 plated joints and one stencil. The back is free of components. Both USB shells still have mechanical anchors. One automated SMT pass plus factory secondary soldering is sufficient in principle. Do not assume robotic insertion or automated whole-module assembly.
* The Pi rolls 180° around the forward axis, placing the existing male header into a standard [Harwin M20-7832046](https://www.harwin.com/products/M20-7832046) above the PCB. All 40 hole coordinates have been checked against the reflected R08 footprint with matching nets. A [Samtec HLE bottom-entry](https://suddendocs.samtec.com/catalog_english/hle.pdf) approach would require at least 2.59 mm beyond 1.6 mm of carrier. With an assumed 8.5 mm tip height the resulting Pi-to-carrier clearance would be at most 4.31 mm. The 3.6 mm package gauge would have only 0.71 mm left before tolerances. The selected standard top socket gives a nominal 11 mm standoff. No special Pi header, extender or GPIO cable.
* J2 depth and J4 telemetry move outside the Pi outline. J8 moves 3.1 mm toward the side and 3.6 mm aft. The first flipped trial put the Pi power plug 1.5 mm inside the J8 plug envelope. With the new location they have 1.6 mm lateral separation. The rear bridge carries one offset support around the plug bodies. The controller deck rises 14.5 mm. The servo opening follows it. The outer envelope, camera, guides, vehicle mounting holes and M5 placement are unchanged. The PCB's rear controller fastener at local (34.75, −15.25) moves to (34.75, 1) under the beam. The controller's own trial square stays at 30.5 mm.
* [Assembly checks](fit.json) use a 30 mm straight approach with the cover off. The bridge blocks both Pi plugs if installed first. The Pi and its plugs clear in the opposite sequence, followed by the upright leads, rear bridge, isolators and either controller. Minima include 1.0 mm under the beam and 1.4 mm from the Pi edge to J8's boot. The nominal wheel silhouette margin is 1.53 mm. All four downward optical columns are clear. This is a rigid envelope and mounting-land check. It does not validate screw tools, print stiffness, cable flex, the SD slot, retention hardware or loaded movement. Confirm the real 6 mm clear mounting lands assumed around the front Pi holes. A solid rectangular package proxy initially occupied them.

## Why retain four copper layers

Top placement controls assembly cost. Copper layers determine routing and return paths. The [drill and plane audit](dfm.json) measured 103 standard 0.30 mm through vias including 45 ground returns, down from 121 on the first top-placement trial and 105 on R08. The exported drills have 154 hits including component holes and slots. Even allocating 18 more hits for routed features and deducting 5% from the blank area gives about 22,161/m². [JLCPCB's surcharge rules](https://jlcpcb.com/help/article/in-what-cases-will-there-be-charged-extra) set the drilling threshold above 150,000/m² and treat 0.30 mm as a standard diameter. There is no modeled saving for deleting a few ordinary vias.

R09 has 1,334 mm of top and 625 mm of bottom traces. L2 provides ground and L3 distributes 5 V. In a disposable two-layer copy retaining the outer routing and refilling the zones, 29 ground and 8 supply connections opened. The USB trunk had ground directly under all 2,069 sampled centerline points on L2, versus zero over the existing back ground pour after removing the planes. This tests a layer deletion only. A two-layer redesign would need fresh routing, reference copper and impedance work. Even a hypothetical free blank order saves just the $20 blank allowance for this pair. One-sided traces would also need a different crossover for the reversible USB connector.

**USB hold.** The [KiCad job](HOLD/Hub-job.gbrjob) contains a generic 0.48 mm dielectric between copper layers. It is not a production stack specification. Select an actual supported [fabricator stack](https://cart.jlcpcb.com/client/template/placeOrder/impedance.html) and solve the 0.20 mm traces and spacing for [90 Ω differential](https://www.ti.com/lit/an/swca124/swca124.pdf) before release. The sampled trunk excludes the launches and crossover. DP and DM have 60.519 and 61.070 mm of planar copper, with two additional transitions on DM only. Verify actual electrical skew, stubs, nearby return vias and high-speed camera operation in both orientations. A different stack may affect Economic eligibility and cost.

## Cost and sourcing

[Batch model](costs.csv) · [Pair budget](pair.csv) · [Component allowances](pricing.csv) · [Sourcing and alternate checks](sourcing.csv)

| All soldering included | Two | Five | Ten |
|---|---:|---:|---:|
| Economic with five qualified alternate types | $175.70 | $268.24 | $418.09 |
| Economic with current parts | $191.05 | $283.59 | $433.44 |
| Standard with current parts | $199.67 | $292.22 | $442.08 |

Planning USD for the PCBAs. The [capability table](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) allows one-sided SMT and through-hole placement in Economic, subject to build options and the actual parts list. The [fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price) drives the model. It includes $24.10 per board of component allowances plus 10%, secondary soldering, two hidden devices per PCB for inspection, placement review and $25 freight per batch. Allow $20 for five blanks even when assembling two, or $32 for ten. Conservatively count a load even for J1. Standard uses two fixtures. Options, actual inspection count, added handling, supplier minimums, duties and taxes may change the totals. These are estimates, not quotes.

At two units the model saves $15.35 per order if the four alternative resistor types and one bypass capacitor qualify as Basic. Check bias, tolerance, derating and size before substitution. The $4.34 socket remains in every estimate. A [cataloged 8.5 mm wave-solder socket](https://jlcpcb.com/partdetail/5720686-2_54_220P/C5124634) is a possible purchasing improvement after validation. No savings are credited for it. The [sourcing register](sourcing.csv) separates supported catalog entries from distribution leads and alternates. In particular confirm both Kingbright emitters, the 100 mΩ shunt and bulk polymer capacitor. Use factory sourcing for missing stock. Assess any [global procurement charges](https://jlcpcb.com/features/global-sourcing-parts) before accepting the lower price. Do not order a partial kit to hit a price.

The [home build budget](pair.csv) updates the [earlier allowances](../hub-r07/dock/estimate/module.csv) for the two cable lengths and credits the two controllers, one header-equipped Pi and one TOPDON already recorded. Allow $223.60 for other parts including the second Pi, plus $10 for filament for both units. With current PCB parts, that brings the pair to $424.65–433.27 with one thermal camera available. For simultaneous thermal use, a second TOPDON adds an estimated $229, bringing the pair to $653.65–662.27. Check actual inventory and prices before ordering. No paid printing or final assembly is assumed. Extra bridge hardware, testing, additional freight, taxes, vehicle supplies, drive and cutoff are outside the estimate.

## Lighting

D1 and D2 face forward through the diffusers under the thermal camera. D3–D6 illuminate the floor via four reverse-mounted lenses and light pipes. The Pi controls two independent white banks on physical pins 32 and 33, GPIO12 and GPIO13. The driver stages use pull-downs, 220 Ω individual ballast and an [offline dimming policy](lighting.py). Test flicker, thermal load, default off and stale commands before enabling real control.

## Thermal power

The [TPS2553DBVR-1](https://www.ti.com/lit/ds/symlink/tps2553.pdf) limits the camera branch. R20 at 43.2 kΩ sets a nominal 605 mA protection threshold. Keep the configured USB 2.0 load within 500 mA. The [TPS25810](https://www.ti.com/lit/ds/symlink/tps25810.pdf) handles USB-C attachment. J1 and J8 VBUS are separate on the board. Both loads ultimately count toward the Pi supply. Test inrush, both cable orientations and unpowered leakage. BCM16 enables the branch. The common active-low fault on BCM26 must inhibit the output and require deliberate recovery. Do not continuously retry.

## Verification and continuation

[ERC](erc.rpt) · [DRC and parity](drc.rpt) · [Manufacturing checks](checks.json) · [Native contacts](installed/contacts.json) · [Replay](installed/assembly.json) · [Capture record](installed/captures.json)

KiCad 10.0.9 reports zero electrical errors, warnings, unconnected pins or footprint issues under the project rules. The verification compares all 259 pin entries with the exported schematic, fitted references with both sides, and the 51 SMT paste references with the stencil. Native Limo replay has 765 features and 144 bodies. Among 354 close pairs the only overlaps are four screw stems passing through deliberately solid nut gauges. The controller alternatives are mutually exclusive. The models use component envelopes, including a J8 proxy where the KiCad render shows pads. The [cable routing revision](cables.md#cable-routing-in-the-printed-housing) builds on this seated model. Run retention.py with a new directory name for an isolated replay. The checked harness directory contains the accepted design study. Keep fabrication and printing on hold until the physical checks pass.

Preserve R08 and the active M5 work. For rechecks use KiCad Python with the installed footprint library configured for verify.py and dfm.py. Use Python with -B for budget.py, fit.py and lighting.py. Plot and render into a derivative if preserving evidence. The Rust paths.rs helper builds with rustc --edition=2021 -O into the temporary directory named in layout.py. The layout generator reads R08 and replaces the derivative when invoked with --route. Use only a new private output name for assembly.py build, check and capture. Match the PCB-only STEP user origin of 100 × 70 mm. Next resolve USB stack and the [factory gates](factory.md), then qualify one example of each controller in the actual mechanical stack. No external submission, hardware operation or order. R09 owns this small review set until replaced.
