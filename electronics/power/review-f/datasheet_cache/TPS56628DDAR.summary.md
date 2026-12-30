# TPS56628DDAR

[TPS56628 pp 2–4,25–26](https://www.ti.com/lit/ds/symlink/tps56628.pdf). Targeted evidence only. Check package drawing and application limits before release.

3.3 µH, 44 µF, C15 bootstrap, C16 internal rail. Pin 8 supply must stay below 18 V operating, 20 V absolute. EP9 ground. No current reserve at dual 3 A jams.

Design pin labels for comparison, using U4.

| Pin | Function | Design connection |
|---|---|---|
| 1 | EN | DRV_ENABLE |
| 2 | FB | FB3 |
| 3 | REG5 | VREG4 |
| 4 | PG | NC |
| 5 | GND | GND |
| 6 | SW | SW3 |
| 7 | BST | BT3 |
| 8 | VIN | DR_IN |
| 9 | EP | GND |
