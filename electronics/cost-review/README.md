# Roller 300 · Cost review for two builds

**Current purchasing plan · December 30, 2026** — [Four staged PCBWay jobs](pcbway/README.md) and [editable estimate](pcbway/plan.html). Budget $432.08 for the Roller pair until quoted. The $300.85 comparison below used another supplier's assembly waiver. Both PCBWay jobs carry a $29 allowance in the current plan. The earlier supplier comparison is retained for reference.

## Previous supplier comparison

**Price the two board designs as separate small turnkey jobs.** Start with a combined quote target near $300. The more conservative estimate is $403–432 if the assembly offers apply. This covers two E04 G power boards and two R09 Pi carriers with factory soldering, inspection, freight and an allowance for power configuration and basic tests. No hand soldering. No requests, orders or uploads were made. Both boards remain on hold.

[Interactive cost comparison](compare.html) · [85-line price comparison](buy-list.csv) · [Small-quantity reference prices](prices.csv) · [Batch totals](totals.csv) · [Detailed inputs](batch.csv) · [Optional parts and holds](options.csv)

## Where the money goes

The [prior estimate](../power/review-f/sets.csv) was a model for two JLCPCB Standard builds. Only **$141.71 of $587.09** was components including minimum buys. The balance was $23.52 in sourcing reserves, $40 for blanks, $100.38 in setup, fixtures and stencils, $130.05 for feeder loading, $31.43 for factory work, inspection and packing, $50 for two shipments and $70 for commissioning. The setup and feeder subtotal alone exceeded all the parts. [JLCPCB pricing rules](https://jlcpcb.com/help/article/pcb-assembly-price) explain the difference between Standard feeder charges and Economic extended-part charges. This is a reconstruction of the old model, with no cart or quote behind it.

| Two units of each design · USD | Power pair | Carrier pair | All four | Savings |
|---|---:|---:|---:|---:|
| Previous budget | 387.42 | 199.67 | 587.09 | — |
| Exact part price changes only | 373.96 | 187.94 | 561.90 | 25.19 |
| PCBWay, two separate eligible jobs | 282.23 | 149.85 | 432.08 | 155.01 |
| PCBasic power, PCBWay carriers, both incentives | 253.23 | 149.85 | 403.08 | 184.01 |
| Same split, if checkout costs $24 | 207.23 | 149.85 | 357.08 | 230.01 |
| Negotiation goal only | 161.00 | 139.85 | 300.85 | 286.24 |

These are conditional scenarios. Neither end of the range is a guaranteed price. The target row uses actual counts and proposed supplier fee limits. **$150 for both robots would leave $30.17 after estimated parts** for all fabrication, assembly, inspection, freight and setup. $150 per robot is a useful negotiating target. No one has agreed to it.

### What to request after engineering release

1. Ask [PCBasic](https://www.pcbasic.com/pcba-x/prototype_pcb_assembly.html) to itemize its initial prototype assembly waiver on the more complex power board. Confirm applicability to two mixed-technology assemblies, all connectors, tooling, stencil, inspection, programming and test. Treat any exclusions as costs. Keep the [PCBWay promotion](https://www.pcbway.com/blog/PCB_Design_Layout/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html) for the carrier pair. Both factories would supply the parts. Catalog prices are negotiating references, not consignments.
2. If using PCBWay for both, the two orders must each be eligible at separate times. Its published limit is one eligible order per month for new customers and up to two for returning customers. Only one simultaneous order gets the price. Do not assume two discounts on one submission or combine different circuits into a single claimed design. Match the [assembly requirements](https://www.pcbway.com/assembly-capabilities.html) and check any added engineering, rails, panel, sourcing, test, freight or inspection fees.
3. The conservative cases retain **two $25 shipping allowances, $18.04 inspection, $70 commissioning and previous 20% power / 10% carrier sourcing reserves**. They use [PCBWay's $48 100 × 100 mm four-layer reference](https://www.pcbway.com/pcb_prototype/4_Layer_pcb/100x100mm.html) for each bare board batch, including a placeholder for PCBasic. Actual dimensions, finish, service rails and quantities can change this cost. The fee waiver on power and $29 on the carrier must cover setup and secondary solder in the split case. Include inspection only once if already bundled.
4. To approach $300, seek **$20 for the power blanks, $48 for carrier blanks, $15 freight per job, 10% sourcing reserve for both and $24 for configuration and checkout**. The $24 is a sensitivity based on [JLCPCB's programming example](https://jlcpcb.com/help/article/pcba-programming-service) of about $8 engineering plus two assumed $8 operator hours. Neither alternate assembler has priced this. [Functional testing](https://jlcpcb.com/help/article/functional-test-service) can be charged separately. If the fixture, test scope or programming time cannot fit, restore the larger allowance. Never rely on a default PD profile.
5. Provide a frozen STUSB4531 image and acceptance procedure when ready. [STSW-STUSB021](https://www.st.com/resource/en/data_brief/stsw-stusb021.pdf) supports I²C write/readback using a supported Nucleo. [J9](../power/rev-g/pins.csv) is a service connector. Validate fixture pull-ups, power sequencing, both plug orientations, correct contract, rejection of unsupported supplies, rails, drive-disable and recovery. This workflow should keep programming with the assembler. No qualified image or fixture exists yet.

## Native count check

[Readback](native.json) uses unmodified KiCad files and checks the BOM, schematic and PCB hashes against the project manifests. Both designs are 1.6 mm rigid four-layer, top components only. Through-hole joints include plated shields and mounts that need solder. The [quantity table](volume.csv) checks the published numeric limits including 200 placements per board, fewer than 600 per order, 100 part types, 20 boards and 100 through joints. Final factory classification is open.

| Batch | Nominal size | Types | Placements per board | Total placements | Through joints |
|---|---|---:|---:|---:|---:|
| 2 × E04 G | 86 × 56 mm | 60 | 136 | 272 | 54 |
| 2 × R09 | 86 × 95 mm | 25 | 52 | 104 | 94 |

Only two carriers fit the through-hole cap. Three power boards would fit numerically. Five assembled units of either design fail. Two of each as one combined panel order would have 148 through joints. Buy surplus bare copies only where required. Replacing the Pi socket or dropping the USB shell anchors is unnecessary for these two-board batches. Retain ground planes, controller isolation and all protective functions.

## Parts decisions

The [revised basket](buy-list.csv) uses 20 lower references with quantities rounded to the listed purchasing multiples. Power parts total $82.29, carrier parts $37.54. Earlier rates and minimum assumptions remain where no improvement was substantiated. The catalog sample mixes dated distributor snapshots, factory estimates and TI reference tiers. It is neither a live inventory nor a full set of orderable quotes. Supplier sourcing may differ, and buying from multiple distributors separately would add charges. Requests should specify the full MPN including suffix.

- Examples include [TPS56628DDAR](https://www.lcsc.com/product-image/C485522.html?whichImg=0) at $1.1115, [TPS54394PWPR](https://www.lcsc.com/product-detail/C477920.html?is_substitute=1&original_product_code=C68046&original_unit_price=3.7261) at $2.2944 and [TPS259474LRPWR](https://www.ti.com/product/TPS25947/part-details/TPS259474LRPWR) at a $1.546 TI reference. Four wheel eFuses cost about **$6.18 combined**. Retain them. The $7.18 [Harwin connector pair](https://www.newark.com/harwin/m20-7832046/socket-pcb-0-1-20-20way/dp/38K5913) preserves the verified header geometry.
- **Resolve before purchase.** Six 22 µF capacitors per power board use GRM32ER71C226KE18L. [LCSC](https://www.lcsc.com/product-image/C711059.html?whichImg=0) showed zero and [Mouser](https://www.mouser.com/en/ProductDetail/Murata-Electronics/GRM32ER71C226KE18L?qs=yhNii7q8l7m8klGufnVjUQ%3D%3D) lists a discontinuation notice. The unchanged basket keeps the $2.10 placeholder. [Samsung CL32B226KOJNNNE](https://www.lcsc.com/product-image/C55530.html?whichImg=pcb) is a [22 µF, 16 V, ±10%, X7R, 1210 candidate](https://www.digikey.com/en/products/detail/samsung-electro-mechanics/CL32B226KOJNNNE/3887513). At $0.1195 × 15 the lot is $1.79. Verify effective capacitance at bias and temperature, ripple, ESR, mechanical height and loop response for all three converters. No substitutions applied.
- **Keep the magnetics for now.** Comparing [Coilcraft](https://www.coilcraft.com/getmedia/0d05a05e-d55d-4a0c-911d-46bd73686633/xal7030.pdf) with [CODACA](https://www.codaca.com/Private/pdf/CSAB0730.pdf), the [4.7 µH option](https://www.digikey.com/en/products/detail/codaca/CSAB0730-4R7M/21190757) saves $8 for four, but maximum DCR rises from 30 to 40 mΩ. The [3.3 µH option](https://www.digikey.com/en/products/detail/codaca/CSAB0730-3R3M/16731641) saves $4 for two at a reduction in typical 30% saturation current from 12.3 to 9.5 A. CODACA's recommended lands differ from the measured Coilcraft pads. Neither is a drop-in. An [alternate socket](https://www.lcsc.com/product-image/C5124634.html?whichImg=0) saves another $5.52 only after checking fit, mating depth, current, finish and retention. Saving $17.52 is insufficient reason to accept all three risks.
- **Ask for a separate factory line for the wheel inputs.** [R09](../hub-r09/pins.csv) leaves J5/J6 and R18/R19 empty. Four [BM03B-SRSS-TB](https://www.digikey.com/en/products/detail/jst-sales-america-inc/BM03B-SRSS-TB/926695) and four existing 1 kΩ resistors cost about $1.92 in parts across both builds. That adds no through joints, one MPN, four placements per carrier and requires plug clearance checks. Pickups, cables and controller code remain separate. This option alone does not detect a stalled wheel.

## Boundaries and reproduction

The comparison excludes additional engineering and custom fixtures, qualification, duty, taxes, controllers, cameras, harnesses, printed parts, packs, chargers and mechanics. It does not override [Rev G safety holds](../power/review-f/README.md#release-conditions) or [R09 assembly checks](../hub-r09/factory.md). In particular, protect the converters against USB-C faults, qualify the Pi voltage window, and test stall, braking and thermal behavior before release. The two sets of production records are unchanged. Prices were reviewed on December 29, 2026.

Run [native.py](native.py) with KiCad 10 Python, then [cost.py](cost.py) and [chart.py](chart.py) with Python 3. The scripts read locally, do not contact suppliers, and write only in this directory. Revisit dates, quantities, offers and availability before ordering. Enter quoted batch amounts in the calculator, counting bundled services once. The next engineering step is to qualify the capacitor replacement and resolve the existing power-entry issues before requesting any external quote.
