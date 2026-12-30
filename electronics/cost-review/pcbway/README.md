# PCBWay purchasing plan for three robots

**December 30, 2026 · Four separate turnkey jobs · Planning only**

Start with CyberBrick. Use its itemized cost and the availability of factory-sourced parts to refine Spider before committing to the two Roller orders. Assume two assembled boards per design, eight total. Confirm the desired small-controller quantities before release. All electronics remain on hold. Nothing was sent, booked or bought.

[Interactive worksheet](plan.html) · [Batch counts](jobs.csv) · [Job costs](costs.csv) · [Roller scenarios](roller.csv) · [Shared components](shared.csv) · [Unsent quote checklist](quote.md)

## Order windows and physical limits

| 2027 | Design × 2 | Nominal mm · four layers | Top + bottom each | MPNs | Fitted per job | Through joints per job | Max units by counts | Planning USD |
|---|---|---|---:|---:|---:|---:|---:|---:|
| Jan | CyberBrick | 30 × 54.125 × 0.8 | 39 + 71 | 44 | 220 | 8 | 5 | 243.06 |
| Mid-Feb | Spider | 68.275 × 25.4 × 1.0 | 54 + 52 | 44 | 212 | 68 | 2 | 228.17 |
| Mar A | Roller R09 carrier | 86 × 95 × 1.6 | 52 + 0 | 25 | 104 | 94 | 2 | 149.85 |
| Mar B | Roller E04 Rev G power | 86 × 56 × 1.6 | 136 + 0 | 60 | 272 | 54 | 3 | 282.23 |

The [PCBWay offer](https://www.pcbway.com/blog/PCB_Design_Layout/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html) requires rigid boards with all components sourced by PCBWay. Check each job against 20 assemblies, 200 components per board, 100 component types and 100 through-hole joints per batch. The model uses fewer than 600 fitted parts per batch, following the stricter wording. Numeric fit alone cannot secure a price. **$116** covers four eligible assembly fees. PCB fabrication, parts, freight and any separate services still enter the invoice.

- New customers can use the offer once a month. Returning customers can use it up to twice a month. Only one order submitted simultaneously can receive the discount. Confirm the first price and process each separately, checking the next use is available. No assumed automatic account upgrade.
- Keep March A and B in sequence. If a second February use is confirmed and R09 is released, the carrier can move to late February, leaving G in March. If limited to one each month, move G to April. Two months requires two confirmed uses each month. Avoid relying on February 4–7 for assembly or February 1–12 for advanced PCB fabrication per the [tentative 2027 holiday notice](https://www.pcbway.com/blog/News/Holiday_Schedule_of_Chinese_New_Year_2027_4665fdf4.html). Allow for sourcing, engineering review, production and transit after submission.
- XA004 and XA005 use the same CyberBrick PCB. R09 serves both Pixracer variants in the current plan. Count only these four populated designs. Recheck optional modules and final revisions before ordering.
- Count all soldered shell anchors. Three Spiders would have 102 through joints. Three carriers would have 141. A single combined Roller batch would have 148. Keep existing headers, USB retention, four layers and servo protection. Request the minimum economical bare lot separately from the **two to populate**. Do not pay for unneeded assemblies.

## Where to take cost out

1. **Preserve the four promotional fees.** Get both faces of the small boards, thin-panel support, connectors, any selective solder and setup included in writing. Ask whether standard inspection and stencils are already included. If a fee is bundled, zero the duplicate in the worksheet. Confirm extra inspection wherever required. PCBWay describes [assembly services](https://www.pcbway.com/assembly-capabilities.html) and [time-dependent test costs](https://www.pcbway.com/blog/PCB_Basic_Information/PCBWay_Q_A_004___Common_Questions_for_PCB_Assembly_Service_on_PCBWay_02.html).
2. **Use CyberBrick as the price check.** The two small boards share 39 of 44 exact part numbers. Their STM32, inertial sensor, magnetometer and ESP module alone total $51.39 per pair in the reference basket. Check those four rates and excess quantity charges first. Four total MCUs still fall in [ST's 1–9 tier](https://estore.st.com/en/stm32u3c5ciu6q-cpn.html). Buying ten at $7.02 would cost $70.20 against $36.24 for four at $9.06. Use these as benchmarks for PCBWay sourcing.
3. **Credit real surplus only.** The [assembly FAQ](https://m.pcbway.com/assembly-faq.html) allows retaining unused turnkey parts. Get usable quantities, storage terms and confirmation that reuse preserves eligibility. The [lot calculation](lot-credit.csv) suggests only $7.04 potential on the first two jobs using assumed multiples and zero attrition. Five exact MPNs overlap between the two Roller boards. No surplus credit is budgeted. Keep manufacturer and suffix controls.
4. **Request actual bare prices.** The $48 per design comes from a [generic 100 × 100 mm four-layer listing](https://www.pcbway.com/pcb_prototype/4_Layer_pcb/100x100mm.html). Actual stack, copper, finish, thickness, rails, quantity and inspection change the bill. A $10 reduction per lot would remove $40 across all jobs.
5. **Share freight where eligible.** [PCBWay's shipping workflow](https://www.pcbway.com/helpcenter/shoppingcart/How_to_combine_shipping_with_many_orders_.html) supports combining a new order awaiting payment with one still in production. Confirm both promotions survive and compare actual combined cost. Avoid delaying the first robot to chase small freight savings.
6. **Package power programming and tests once.** Supply one frozen image and one short, repeatable acceptance procedure for both units. Retain factory write, readback and functional checks. The $24 sensitivity is a negotiating goal from the [previous model](../README.md), with no PCBWay commitment. Keep $70 until scope and any fixture are priced.

## Budget in USD

| Assumption | Two complete Roller board sets | Per Roller | All eight boards |
|---|---:|---:|---:|
| Separate freight and planning reserves | 432.08 | 216.04 | 903.31 |
| One $25 Roller shipment | 407.08 | 203.54 | 878.31 |
| Also 10% Roller parts reserve and $24 setup/test | 352.85 | 176.43 | 824.08 |
| Also $43.15 for both Roller bare lots combined | 300.00 | 150.00 | 771.23 |

The first two jobs stay at $471.23 across these scenarios. The original $587.09 Roller estimate falls by $25.19 from part repricing and $129.82 from replacing the former fabrication and assembly charges. Savings versus that model total $155.01 before any shipping or programming concessions. The former $300.85 goal assumed a free assembly job elsewhere. The same assumptions with both $29 charges would cost $329.85.

**Useful quote test.** With $119.83 of Roller parts, $11.98 reserve, $58 assembly, $25 freight and $24 programming, $61.19 remains out of $300 for fabrication, inspection and any other fees. If inspection costs $18.04, both bare lots together must fit $43.15. If all required inspection is included, the full $61.19 can go to fabrication. A per-job split is illustrative. Let the less expensive job offset the other. If checkout stays at $70, shared freight with the original reserves still leaves $11.08 over the goal even with free blanks. Do not delete safety or acceptance steps to achieve a paper saving.

The [small-controller rates](controller-rates.csv) include 24 lines with vendor references and 25 minor estimates. [Pair baskets](controller-pricing.csv) include $98.30 CyberBrick and $85.80 Spider of reference-priced parts, plus allowances. Each small job adds a 15% parts reserve, $48 fabrication, $29 assembly, $15 inspection and $25 freight. The [Roller basket](../buy-list.csv) uses existing line prices and assumes 10% carrier and 20% power reserves in the planning case. Reserves are contingency, never a confirmed surcharge.

Excluded costs include any extra two-sided or panel charges, special tests, small-controller programming, qualification, custom fixtures, tax and duty, non-PCBA modules, antennas, cameras, Pi and Pixracers, cables, servos, battery and dock, housing and engineering. Zero for an unpriced extra is a placeholder. Enter actual batch charges before relying on totals. The worksheet keeps edits only while open.

## Evidence and next action

[Controller snapshot](controller-check.json) uses R9-P3 as the cost baseline and R9-P4 for comparison. Both revisions matched their respective verification hashes on the final check and had identical purchasing counts and assembly BOM hashes. Do not release from a comparison snapshot. [Roller readback](../native.json) records the exact G and R09 source digests. See [R09 checks](../../hub-r09/factory.md), [power release conditions](../../power/review-f/README.md#release-conditions) and [parts under review](../options.csv). Recheck the 22 µF part, USB-C protection and negotiation, Pi voltage, stall, braking and thermal behavior. The optional wheel inputs remain excluded.

To refresh locally, run [readback.py](readback.py) with KiCad 10 Python and the controllers' prototype directory as the sole argument. Run [native.py](../native.py) for Roller with KiCad Python and [cost.py](../cost.py) with Python 3 if the underlying batch inputs change. Run [plan.py](plan.py) then [page.py](page.py) with Python 3 to regenerate the tables and worksheet. Review any failed assertion against the released design before changing the expected counts.

Next action after design release and purchasing authorization is a CyberBrick itemized quote using the checklist. Carry its actual fees into the worksheet and refresh the Spider parts and eligibility check. No supplier account, other project or running CAD session was changed.
