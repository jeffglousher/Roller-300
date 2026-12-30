# TPS2549RTER

[TPS2549 pp 5–6,18,23–24,31](https://www.ti.com/lit/ds/symlink/tps2549.pdf). Targeted evidence only. Check package drawing and application limits before release.

DCP 001. EP17 ground. Pin 4 CS, 1.30 kΩ and C50 across R26. 33 nF nominal versus 21.15 nF starting value with 94 µF locally, downstream capacitance unknown. Pin 13 low at 1 mA. Scope load release and short recovery.

Design pin labels for comparison, using U6.

| Pin | Function | Design connection |
|---|---|---|
| 1 | IN | PI_RAW |
| 10 | DPIN | NC |
| 11 | DMIN | NC |
| 12 | OUT | PI_OUT |
| 13 | FAULT | FAULT_N |
| 14 | GND | GND |
| 15 | ILIM_LO | NC |
| 16 | ILIM_HI | ILIM |
| 17 | EP | GND |
| 2 | DMOUT | NC |
| 3 | DPOUT | NC |
| 4 | CS | COMP |
| 5 | EN | PI_RAW |
| 6 | CTL1 | GND |
| 7 | CTL2 | GND |
| 8 | CTL3 | PI_RAW |
| 9 | STATUS | NC |
