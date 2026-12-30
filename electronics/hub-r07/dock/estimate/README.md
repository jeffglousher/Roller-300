# Roller 300 · R07 carrier and two-hub budget

[Component map and assembly views](review.html) · [Editable cost model](outputs/8ac33338-65a0-462d-bb86-56ef41302bc9/Roller-300-cost.xlsx) · [Parts and prices](parts.csv) · [Purchases for two](module.csv)

**28 December 2026 · USD planning estimate.** The intended single design costs about **$225 for two assembled carriers**, including $25 in PCB freight. The estimated spread is $193–304. Reuse the existing thermal camera during qualification. Two locally assembled hubs then need about **$445** in new material and factory costs, before tax. No order, vendor submission or quote. This is a design study. Hold fabrication.

## Which parts are on the board?

[KiCad](../Dock.kicad_pcb) has two copper layers, nominal 86 × 95 × 1.6 mm, 236 track segments and 46 vias. The edge bounding box includes 0.05 mm of plot line. The 18 fitted positions in the [base BOM](../../core-base-bom.csv) account for 17 top SMT parts and one underside 40-pin socket. Eight unpopulated positions cover a second range channel and an additional accelerometer. The [KiCad images](top.png) omit those component bodies but retain their pads. H1 and H2 are mechanical. There are no fabricated units asserted here.

| Population per carrier | Pieces | SMT joints | Hand joints | Distinct SMT loads | Price at 2–5 |
|---|---:|---:|---:|---:|---:|
| Core, in the layout | 18 | 70 | 40 | 11 | $11.63 |
| Camera dock and protection, planned | 16 | 75 | 6 | 10 | $7.79 |
| White lighting and switches, planned | 18 | 38 | 0 | 5 | $2.80 |
| **Target** | **52** | **183** | **46** | **26** | **$22.22** |

The header joins the Pi underneath. The four-pin SH cable runs to the forward VL53L7CX. U1 switches the 3.3 V branch, U3 selects the I²C path and U5 measures **only that branch**. U4 measures local temperature and humidity. A GH6 lead carries TX, RX and common ground to Pixracer TELEM2. Power, CTS and RTS are open at J4. The Pi supplies Wi-Fi. The Pixracer owns motion and retains independent power. The floor camera uses a mini-to-standard CSI ribbon to the Pi. See [pin map](../../core-pin-map.csv), [cable schedule](../../interfaces.csv) and [USB schedule](../ports.csv).

The planned dock uses one directional Micro-B data jumper from the Pi's OTG port to J8. J7 is an upright USB-C host receptacle for the TOPDON. U7, branch limiting and protection are included as allowances. Keep the Pi power input separate. The lights are two independently switched banks on the lower face. The wheel inputs and optional optical readers are excluded. J5–J8, U7 and the lights still require electrical implementation. The CAD captures show envelopes and mounting positions, not production footprints. The board supports neither USB data nor controlled lighting as currently routed.

## Manufacturing arithmetic

| Assembled | Bare boards budgeted | Factory total | With PCB freight | Per assembled board | Low–high batch incl. freight |
|---:|---:|---:|---:|---:|---:|
| 2 | 5 | $200.36 | $225.36 | $112.68 | $193–304 |
| 5 | 5 | $286.66 | $311.66 | $62.33 | $266–407 |
| 10 | 10 | $396.02 | $421.02 | $42.10 | $353–549 |

The first two boards use $15 for five blanks, $83.96 for setup, stencils and two fixtures, $39.78 for feeders, $48.88 in parts with 10% extra, $3.58 of hand-solder setup, $0.59 SMT, $1.51 hand soldering, $6.56 for four hidden-pad inspections and $0.50 packing. Confirm order minima, panelization, fixtures, shell process, X-ray grouping and whether spare blanks ship. Going from two to five in the **same** order adds $86.30, or $28.77 per spare. A separate reorder repeats setup.

The factory model uses [JLCPCB Standard double-sided assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), the [published fees](https://jlcpcb.com/help/article/pcb-assembly-price) and one [feeder charge](https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype) per distinct SMT part. Nominal area is 81.7 cm². Budget the exposed pads of U4 and U7 at the total component tier and count six USB shell joints as hand solder. Apply small-run rates and a single packing charge. No storage, coupons, bulk surcharge or optional paid placement review. Distributor benchmarks in [parts.csv](parts.csv) are proxies for factory pricing. Recheck stock, minimums, loss quantities and assembler catalog matches. Stock status can change. The connector and protection substitutions remain subject to engineering review.

[Assumptions](fees.json) vary blank cost for five ($5 / $15 / $35) or ten ($12 / $28 / $60), component multiplier (0.90 / 1.10 / 1.35), feeder count (24 / 26 / 31), extra processing ($0 / $0 / $20) and PCB shipping ($15 / $25 / $45). The range tests assumptions, not statistical confidence. Final USB impedance or finish requirements may change the stack and price. A single SMT face would reduce published Standard setup and stencil by $33.77 per run before other changes. Only pursue this if light guides or reverse-mount emitters preserve the openings, light distribution and straightforward installation. Current costs retain the two-sided plan.

## Cost to equip the two hubs

Reuse one original Pixracer, one M10064C Pro, one header-equipped Pi Zero 2 W and one TOPDON. Budget one further [Pi](https://www.adafruit.com/product/6008) at $19.80, two [floor cameras](https://www.adafruit.com/product/5657) at $58.50 combined, two [depth modules](https://www.adafruit.com/product/6574) at $39.90 combined, eight internal leads at $27.18, four memory cards at $40, home-printed parts at $10 and hardware, isolation and light guides at $24. These total $219.38. Unconfirmed items are treated as purchases. Some reference listings including the Pi and depth board showed no stock when checked. Refresh before ordering.

| Hardware beyond the shipped PCB pair | Purchases | Total new spend |
|---|---:|---:|
| One thermal unit moved between hubs | $219.38 | **$444.74** |
| Both with thermal at the [TOPDON US](https://www.topdon.us/products/tc002c-duo) $229 sale price | $448.38 | **$673.74** |
| Both at the $299 regular price for the additional camera | $518.38 | **$743.74** |

These figures count parts for the removable hubs and factory assembly of their carriers. The owner prints, mounts and tests the modules. Exclusions include taxes, import duties, separate module shipping, engineering, rework, final assembly labor, software, vehicle mounts and wiring, power regulators, protection, controller accessories, battery, motors, drive cutout and wheel sensing. No claim of a complete working vehicle.

## Release and reproducibility

Before ordering, confirm [Linux capture](../../../thermal.md) and USB load on the owned camera, verify the plug shoulder and supported seating, cable bend, both controller mounts, light paths and the nominal 1.53 mm wheel margin under load. Complete USB, the lights and the decision on wheel inputs. Redo schematic checks, routing checks, assembly fit, optical tests and sourcing. Export manufacturing files only after those gates.

The estimate owns under 2 MiB of R07 review material until superseded. It leaves the mechanical prototype and native board intact. [Geometry](geometry.json) binds the KiCad board, BOM and both renders by hash. Run `python cost.py` here to check them and recalculate [batch details](totals.json) with cent rounding. Recreate the images only with KiCad 10 Python and configured 3D library paths via `render.py`. Run `budget.mjs` with the bundled artifact-tool environment from this folder to regenerate the editable base calculation. Edit the blue prices and inventory quantities for a supplier check. Price ranges and the HTML are dated snapshots. Recheck them after any change.
