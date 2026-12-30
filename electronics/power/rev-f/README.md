# Roller 300 · E04 Rev F power board

**Unpowered design draft.** Keep the existing power source target and wiring. Plan for about **16 W average**, **21 W with margin** and **36 W during a demanding pull with margin**. A two-wheel jam is a separate **59 W stress case**. Either wheel can shut down the drive. The Pi and flight controller stay on their own supplies unless the common input sags or disconnects.

[KiCad view and power chart](review.html) · [Project](Power.kicad_pro) · [Schematic](Power.pdf) · [Editable schematic](Power.kicad_sch) · [Board](Power.kicad_pcb) · [BOM](bom.csv) · [Placement](placement.csv) · [Pins](pins.csv) · [Audit](audit.json)

## Consumption assumptions

The [load worksheet](loads.csv) lists each budget in mA. The [source worksheet](scenarios.csv) separates regular operation, design allowance and faults. Use the regular mix for energy estimates, the hard pull for thermal design and the jam cases for protection and sag. Long climbs need the hard-pull line for the entire climb.

| Assumed use | Time | Pi, cameras, Wi-Fi, depth and lights | Pro plus monitor | Per wheel | USB-C estimate | With margin |
|---|---:|---:|---:|---:|---:|---:|
| Stationary, thermal camera and lights off | 20% | 344 mA | 245 mA | 0.10 A | 5.0 W | 6.5 W |
| Rolling | 55% | 756 mA | 320 mA | 0.70 A | 15.2 W | 19.7 W |
| Hard pull | 25% | 1,288 mA | 420 mA | 1.40 A | 27.5 W | 35.7 W |
| Weighted average | 100% | | | 0.755 A | 16.2 W | 21.0 W |

These are adjustable engineering estimates. Apply **1.25×** to each current and 0.30 W of input-side auxiliaries. Assume 88% combined conversion efficiency normally and 85% for design. Calculate Pi demand at the compensated converter output and drive demand before the eFuses to include downstream losses once. No energy credit for idle intervals during a fault. The mix gives 0.87 A RMS per wheel, 1.09 A with margin, before motor ripple. With an original Pixracer the corresponding averages are 15.8 and 20.5 W, with a 35.1 W factored hard pull. These are USB input watts. Runtime also depends on usable pack energy and its internal converter.

The Pro hard-pull design point is 1.61 A Pi, 0.525 A FC and 1.75 A per wheel. Keep the [R09 allocation](../../hub-r09/power-budget.json) of 2.1 A plus 0.4 A reserve and the 0.75 A FC branch ceiling for electrical checks. The monitor allowance includes the board interlock. The thermal camera allowance is for the existing sensor, with the 500 mA USB allocation preserved. Lights are dimmed in normal use. Optional audio, display and future actuators need a separate allocation if fitted. No change to either brain assembly.

## Fault envelope

[INJORA INJS035-360](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) lists 4.8–6.0 V, speed and torque. **2.5–3 A stalled per servo is a planning assumption.** Actual current can be lower, intermittent or higher. Keep the two controller branches fully allocated for all three fault screens.

| During the fault | Drive demand | USB-C at 14 V | Power |
|---|---:|---:|---:|
| One at 3 A, other pulling at 1.75 A | 4.75 A | 3.65 A | 51.1 W |
| Two at 2.5 A | 5 A | 3.76 A | 52.6 W |
| Two at 3 A | 6 A | 4.21 A | 59.0 W |

At the 14 V, 5 A PPS target the last case leaves about 11 W **at the source**. Each [61300311121 contact](https://www.we-online.com/components/products/datasheet/61300311121.pdf) reaches 3 A and the [TPS56628](https://www.ti.com/lit/ds/symlink/tps56628.pdf) reaches 6 A. There is no remaining allowance for bias currents, additional actuators, derating or overshoot on that drive path. Output voltage is modeled at 5.373 V nominal. The converter may limit before a breaker completes its timer. The test must prove shutdown in that condition. Do not treat 6 A as a sustained operating target or size the protection around simultaneous peak use all day.

**Wire drop matters.** Extending the U4 feedback test limits to this divider gives a 5.263–5.484 V sensitivity check. Assuming 15 mΩ of common loop resistance at 6 A and 45 mΩ per breaker at 3 A leaves **79 mΩ per wheel** for its remaining copper, contacts, servo lead and return to reach 4.8 V. A 70 mΩ branch predicts 4.83 V with only 28 mV for more drop. The eFuse alone could drop 135 mV and dissipate 0.405 W at 3 A. These estimates exclude ripple, dynamic droop and plug heating. U8 senses board-side voltage and cannot certify voltage at the servo.

## What changed

All 49 connector assignments and positions, the four mounting holes, 86 × 56 mm outline and four copper layers match [Rev E](../rev-e/README.md). Top-side population grows from 117 to 133 factory placements. Replacing two 3 A disposable wheel fuses adds two breakers, two diodes, six capacitors and eight resistors, for a net 16 placements and three more unique BOM rows. F1 and F5 remain. Retain factory assembly of through-hole connectors. No added control cable, reset button, breaker MCU or user soldering.

| Interface | Route |
|---|---|
| Battery and monitor | A110B C1 → 5 A e-marked lead → J2 USB-C → F5 and Q1 under U5 → U1 bus measurement → BUS_ALL. Verify the proposed 14 V, 5 A contract. PPS_N alone only identifies a profile family. |
| Controller | U3 channel 1 → F1 → J1 POWER GH6 on original Pixracer or M10064C. Pins 1/2 supply, 3 current, 4 voltage, 5/6 ground. Measures total downstream bus demand. No per-wheel current readout or cell state of charge. |
| Compute | U3 channel 2 → U6 → J3 USB-A → qualified short lead to Pi Zero 2 W PWR IN. Keep [lead resistance checks](pi-window.csv) and [controller interface details](../usb-pd/controller-interfaces.md). Pi powers the carrier and its OTG thermal path. J9 is the U5 I²C service link. |
| Drive | BUS_ALL → J4 external latching cutoff → DR_IN → U4/L3 → U11 left or U12 right → J5/J6 pin 2. J4 has **two positive contacts**. J5/J6 pin 1 is PWM from J7/J8, pin 3 is return. J7/J8 and J10 omit center feed. |
| Reset | Dedicated Pixracer GPIO → J10 pin 1 RUN, pin 3 ground. Boot low. Pin function must be verified on each controller. Never use servo PWM for RUN. |

### Breaker and restart sequence

- [TI TPS25947, SLVSFC9C](https://www.ti.com/lit/ds/symlink/tps25947.pdf), pp. 5–11, 30–34, 39–41 and 73. Use **TPS259474LRPWR** on each branch. R46/R47 are 1.65 kΩ, nominal 2.028 A. The table and 0.1% resistor sensitivity give about 1.80–2.20 A. The low corner is only 48 mA above the factored hard pull. Validate the threshold at 5.37 V and with the actual motors before freezing it.
- With 100 nF at C44/C45 the estimated overload delay is 100 nF × 1.51 V / 1.8 µA = **84 ms**. The 41–174 ms sensitivity range uses the data sheet current and voltage endpoints with an assumed 80–120 nF effective capacitor. This is a post-startup timer for uninterrupted overcurrent below fast trip. It passes a modeled 30 ms, 3 A surge from a charged timer. A 3 A load could receive about 2.8 J during the slow timer alone. None of these numbers bounds fault energy or stopping time. Startup limits immediately and a hard short can cause internal fast trip and re-engagement before latch-off.
- R50/R51 divide PERMIT into the two EN and PGTH pins. PGTH qualifies the enabled state. R52/R53 set common input OVLO near 5.80 V. D4/D5 [PMEG3030CERX](https://www.nexperia.com/product/PMEG3030CER) provide a local path for negative excursions. They do not absorb positive regenerative energy. Reverse blocking can also pull PG low during braking.
- R48/R49 pull PG up through 5.1 kΩ from the corresponding protected output. Each 10 kΩ / 9.1 kΩ / 47 kΩ monitor uses this tap, so a latched PG low can report failure even when the output is held up. With PG released, the settled U8 rail threshold is about 4.60 V. The wider [sensitivity study](screen.json) shows why this is a collapse detector. R38/R39/C40 provide a 28.2 ms time constant, with only about 7.4 ms before a grounded PG can trip. Startup blanking can briefly energize the good side. Use neutral PWM on both channels.
- U8 pulls FAULT_N low and clears U7. U10 removes PERMIT, disabling U4 and pulling both breaker enables below shutdown to clear the electronic latches. U7 blocks a maintained RUN high. Require **RUN low for at least 200 ms by controller policy**, clear the obstruction, confirm supply and neutral, then require a new deliberate arm. The board enforces a fresh edge after latch clear, not a specific hold time or human intent. No retry loop. Keep J4 reachable. RUN held high without a detected fault has no hardware watchdog.

### Stalls that current alone misses

A repeating 3 A for 9 ms then 0 A for 1 ms has 2.70 A mean and 2.85 A RMS. A nominal 15 kΩ timer recharge path gives a steady-cycle peak timer drop of only 0.33 V against 1.51 V. This modeled jam **can persist**. An internally limited motor can also stall below threshold. The old voltage check and shared bus telemetry cannot distinguish these from driving.

Use the printed wheel marks for independent motion evidence. R09 J5/J6 are **empty sensor footprints**, separate from the E04 servo plugs. R09 pins 1/2/3 are GND, Pi 3V3, TACH. R18/R19 lead to BCM23/24. A future factory-populated pair and two optical pickups need optical and clearance validation. Pi reports fresh qualified edges over the existing telemetry path. Pixracer owns RUN and the timeout.

[Offline reference](guard.py) · [Results](guard.json). A proposed 24 pulses/rev and 15 rpm minimum give three missing periods in 500 ms. Each commanded wheel must show motion. A stationary side is legal during a pivot. Data age of 150 ms inhibits motion. The example conservatively rejects slower nonzero commands pending a calibrated crawl policy. Assumes clean edges, a running controller task and a separate healthy-state input. There is no dedicated breaker fault wire to the controller. Neither sensors nor software are deployed. Test false edges, rocking, intermittent commands, low speed, link loss and task failure before relying on feedback.

## Reproduce and qualify

From this directory use KiCad 10's Python. `python -B build.py verify` checks the saved design and exports the schematic. `python -B build.py render` regenerates the native project from source and refreshes the top image. Preserve manual edits first. [ERC](erc.rpt) · [DRC and parity](drc.rpt) · [Logic cases](fault-sequences.csv) · [Numerical results](budget.json). These are CAD and analytical checks using imposed waveforms. They do not simulate the complete converter, motor, startup or temperature.

**Next validation when authorized.** First use protected dummy loads and the existing [Rev E bring-up gates](../rev-e/README.md). Record the PD contract, input sag, both controller rails, both servo voltages, PG, PERMIT and current versus time. Exercise each side alone, both together, short and periodic pulses, startup into a load, braking, disconnection and held RUN through recovery. Confirm the electronics remain available and both wheels lose drive. The slow-start case with half effective C40 and 5 ms PG delay trips in the model. Measure that margin before changing C40. Then characterize loaded running, starts and a controlled jam with the actual actuator and wiring. Confirm temperature and safe interruption before repeated testing.

**Release remains on hold.** Review RPW0010A paste and solder mask at the four paired L-shaped corner lands, the 0.28 mm power necks, plated copper, grounding, switching noise on EDGE, connector fit and mixed assembly. The breaker 3D bodies and J3 are package proxies. No physical tests, supplier submissions, firmware changes or mechanical changes were made. This directory is the isolated Rev F continuation. Rev E and the K15 chassis remain intact.
