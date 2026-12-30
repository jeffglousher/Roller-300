# PCBWay quote checklist · internal draft

Use one released revision per request. Keep later orders separate and confirm eligibility each time. This checklist carries no authority to submit.

## Request for each job

Please price **two fully assembled and soldered units** of this design on standard lead time, with all components sourced by PCBWay. Quote your minimum economical bare lot and identify any unused boards. Keep the released stack, thickness, copper, surface finish and mechanical interfaces. List separately any changes you propose for approval before production.

- Confirm the $29 offer on this order and any exclusions. Include all populated faces, tooling, stencil, rails, depaneling, soldered headers, sockets and USB anchors. Identify any secondary solder or setup charge. No loose components for customer soldering.
- Provide a per-MPN breakdown showing manufacturer, exact suffix, fitted count, purchased count, unit cost, attrition, minimum buys, stock and lead time. Preserve do-not-populate positions. Hold substitutions for approval.
- State which inspection, electrical checks, photos, packing and test records are included. Break out any extra X-ray, programming, fixture and functional test charges. Include all required quality checks in the final total.
- Identify any unused supplier-sourced parts that can be retained for later jobs, applicable fees and whether this preserves the promotion. Verify usable stock before buying duplicate parts.
- Show shipping, applicable taxes and import terms, quotation validity and expected dispatch. Price combined shipping only where both separate assembly discounts remain valid.

## Select the relevant job only

| Order | Inputs to reconfirm against the final manufacturing package |
|---|---|
| CyberBrick | 0.8 mm, both faces, 220 fitted across two, 8 through joints. Confirm support during both passes, USB shell solder, header geometry, camera latch and microphone port cleanliness. Check STM32U3C5CIU6Q, LSM6DSK320XTR, LIS2MDLTR and ESP32-S3-WROOM-1U-N16R8 pricing first. |
| Spider | 1.0 mm, both faces, 212 fitted, 68 through joints. Confirm the two long 15-pin headers per board, orientation, coplanarity and USB anchors. Reconcile the actual usable balance from CyberBrick against [shared MPNs](shared.csv). |
| Roller carrier R09 | 1.6 mm, top placement, 104 fitted, 94 through joints. Include 40-pin socket and all seven USB anchors per board. Keep J5, J6, R18 and R19 unpopulated in base price. Optional factory-installed wheel inputs require a separate price and mechanical approval. |
| Roller power E04 G | 1.6 mm, top placement, 272 fitted, 54 through joints. Verify the approved 22 µF part before quoting. Include one-time programming setup and both units' STUSB4531 NVM write/readback, cold attach in both orientations, approved source and unsupported-source behavior, rail measurements, drive disable and recovery per released limits. Confirm fixture cost and per-unit result records. |

Before accepting a price, compare it with [the worksheet](plan.html). Enter combined freight once. Confirm factory-sourced parts and distinguish optional inspection or fixture charges from services already included. Recheck quantities and product revisions against [job counts](jobs.csv). Release requires the relevant project owner's final package, acceptance criteria and order approval.
