# Roller 300 · USB-C power from the Anker dock

29 December 2026 · Feasibility review for the [contact study](README.md). Test the Anker pair first if minimizing custom charging hardware is the priority. No pack selection, change to Rev C or approval for powered use.

## One power lead on the vehicle

Keep the [A1903 base](https://www.anker.com/products/a1903-anker-prime-150w-charging-base) intact in the station. The [A110B power bank](https://www.anker.com/products/a110b-anker-prime-20k-220w-power-bank) rides in Roller and accepts up to 100 W at its bottom contacts. Anker handles that interface and cell charging. The 150 W base rating and 220 W bank rating do not describe the power available to Roller.

Use one USB-C output on the bank, a short [electronically marked 5 A cable](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf#page=37) and an autonomous USB Power Delivery sink. A trigger negotiates the source voltage. It does no DC conversion. Keep the other ports free. The R09 camera USB-C port supplies a peripheral and cannot receive this power.

- For a fixture, take the protected DC output through a supplier-terminated fused and switched XT30 female lead to [E04 J2](../power/board/connectors.csv). Pin 2 is positive PACK_IN and pin 1 is ground. Verify polarity, source protection and the complete voltage envelope before connecting any load. Keep J4 open for electronics-only evaluation.
- For production, put the USB-C input, sink, controlled input switch and protection on the vehicle power PCB in place of the battery input for this build. Keep sensing upstream of both regulator branches. Retain J1 for Pixracer, J3 for the Pi and the J4 physical drive disconnect feeding U4 and both servos. Preserve the physical master disconnect and coordinated protection. Avoid two connected sources.
- This could eliminate the proposed custom charging contacts, charger, battery temperature harness and dock power selector. It leaves alignment, pack retention, dock detection and controlled departure to solve. This is a commercial power bank option with no verified LiFePO₄ chemistry.

## What the USB port can deliver

| Request | Nominal source ceiling | Use |
|---|---:|---|
| Fixed 12 V × 3 A | 36 W | Electronics-only test within the previously studied input range. |
| Fixed 15 V × 3 A | 45 W | Only 3.88 W above the modeled drive case. Insufficient for the provisional jam case. |
| Programmable 12 V × 5 A | 60 W | Just 0.66 W above the jam calculation before wiring loss. |
| **Programmable 14 V × 5 A** | **70 W** | First target to test on a load fixture. About 10.66 W gross margin if negotiated and maintained. |
| Fixed 20 V × 5 A | 100 W | **Never connect to Rev C.** Would need a separate qualified step-down stage or redesigned regulators. |

Anker lists the fixed outputs. [Smartzone measured](https://www.smartzone.de/anker-prime-220w-mit-20-100mah-powerbank-im-test/) a USB PD Programmable Power Supply (PPS) range covering 14 V at 5 A on both USB-C ports. Verify the exact unit, cable, firmware and docked behavior. Neither sustained 70 W nor seamless handover at this setting has been established.

The [load scenarios](../power/board/loads.csv) divide 15.60, 34.95 and 50.44 W by an assumed 85% efficiency. That gives 18.35 W for electronics, 41.12 W with both wheels at 1.8 A each and 59.34 W at an assumed 3 A per wheel just before a paired stop. These are estimates, excluding upstream losses. The [rated-load review](../power/board/ratings.md) identifies unverified servo current, U4's shared 6 A limit and the need for a paired stop. A larger source does not increase those limits.

## Boards worth using

| Hardware | Single-unit list price, USD | Role and limitation |
|---|---:|---|
| [Adafruit 5991](https://www.adafruit.com/product/5991) | $9.95 | No soldering, switches and fitted terminal block. Fixed 12 V for logic tests. Its 5 A capability does not upgrade Anker's fixed 3 A profiles. |
| [CentyLab PPSTrigger V2.2](https://lectronz.com/products/611) | $11.50 | Low-cost PPS test with a dummy load and PD analyzer. Constant-voltage mode can fall back to fixed power. The current-limit jumpers top out at 4 A. Confirm the included terminal is factory installed. No drive authorization from this module alone. |
| [ST EVAL-SCS006V1](https://www.st.com/resource/en/data_brief/eval-scs006v1.pdf) | [$19.65](https://www.digikey.com/en/products/detail/stmicroelectronics/EVAL-SCS006V1/28244511) | Compact reference circuit for the intended controller. Requires configuration and fixture connections. [ST's GUI](https://www.st.com/resource/en/data_brief/stsw-stusb020.pdf) uses a NUCLEO-C071RB or NUCLEO-F072RB for setup. |
| [STUSB4531QTR](https://www.st.com/resource/en/datasheet/stusb4531.pdf) | [$2.74](https://www.digikey.com/en/products/detail/stmicroelectronics/STUSB4531QTR/28009818) | IC only. Factory fit and program it on the power board if the test succeeds. Connector, switch, protection, passives, assembly, configuration and test cost extra. |

The [ST datasheet](https://www.st.com/resource/en/datasheet/stusb4531.pdf#page=13) describes automatic initial negotiation and PPS refresh without a running host. The default profile needs changing. Evaluate PPS first, 14 V target, 5 A, no variable profile, 5 V path blocked and sufficient-current policy. Read back the configuration and verify the actual request and acceptance. With GPIO configuration 3, POWER_OK4 identifies a variable or PPS contract. It cannot by itself certify 5 A. Require positive confirmation of sufficient negotiated current and a valid voltage window before drive. Prove rejection of a 3 A cable and lower-current PPS source. Otherwise inhibit motion.

## Conditions for using it in Roller

1. Test the bank and trigger into an instrumented load first. Record negotiated power, startup, cold and warm operation, low battery, timeout, default 5 V, disconnect, reset and fallback. The [Anker FAQ](https://service.anker.com/uk/article-description/Anker-Prime-Power-Bank-20K-220W-FAQ) describes simultaneous output around 70–80% of input and charging cycling near full. Test both edges of that cycle.
2. Qualify the input separately. Rev C calculations cover 9–12.6 V. Both [U3](https://www.ti.com/product/TPS54394) and [U4](https://www.ti.com/product/TPS56628) have 18 V upper operating limits. Recheck voltage protection, switch stress, inrush, actual capacitance, current ripple, thermal limits, cable drop and braking transients at the new voltage. Prevent backfeed. Assume no ability to absorb returned motor energy.
3. Verify the Pi and Pixracer rails through seating, contact bounce, full-charge cycling and lift-off. Require zero resets and no unintended wheel motion. Inhibit drive while parked. Permit an intentional departure only with a fresh command, verified power and a qualified transition. On a fault stop both wheels and require deliberate recovery. Rev C lacks paired shutdown. A pass-through claim alone cannot qualify autonomous operation.
4. Resolve automatic return and mechanical fit. Pixracer sees regulated bus voltage and current only. Provide a validated remaining-energy estimate or conservative return policy plus independent docking confirmation. The [fit study](fit.json) screened the 147 × 50 × 44 mm bank body across Y, leaving the contacts facing sideways. The aft and inset cases clear the open K10 frame by 10.0 and 2.0 mm respectively after the study allowance. Both intersect the retained S31 shell. A forward approach still needs an actual seating and release check with the base, cable bend, 510 g mass and enclosure included.

Next decision comes from an A110B and A1903 load and handover test. Keep the existing mechanical and electrical baselines unchanged until that evidence exists.
