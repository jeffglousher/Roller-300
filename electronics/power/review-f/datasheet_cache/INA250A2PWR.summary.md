# INA250A2PWR

[INA250 pp 3–6](https://www.ti.com/lit/ds/symlink/ina250.pdf). Targeted evidence only. Check package drawing and application limits before release.

A2 shunt linked at pins 4–5 and 12–13. Pin 9 at 500 mV/A, R1/R2 halve it. 2 mΩ shunt dissipates 50 mW at 5 A. Calibrate offset and return voltage separately on each controller.

Design pin labels for comparison, using U1.

| Pin | Function | Design connection |
|---|---|---|
| 1 | IN- | BUS_ALL |
| 10 | VS | FC_5V3 |
| 11 | GND | GND |
| 12 | VIN+ | Net-(U1-SH+) |
| 13 | SH+ | Net-(U1-SH+) |
| 14 | IN+ | PACK_SAFE |
| 15 | IN+ | PACK_SAFE |
| 16 | IN+ | PACK_SAFE |
| 2 | IN- | BUS_ALL |
| 3 | IN- | BUS_ALL |
| 4 | SH- | Net-(U1-SH-) |
| 5 | VIN- | Net-(U1-SH-) |
| 6 | GND | GND |
| 7 | REF | GND |
| 8 | GND | GND |
| 9 | OUT | I_RAW |
