# LM339BIPWR

[LM339B pp 4–8](https://www.ti.com/lit/ds/symlink/lm339.pdf). Targeted evidence only. Check package drawing and application limits before release.

Pins 1/2/13/14 wired low on fault. Pin 3 supply, 12 return. Both wheel inputs use bias plus PG tap. Check common mode, offset and PG disturbances during reverse blocking. 

Design pin labels for comparison, using U8.

| Pin | Function | Design connection |
|---|---|---|
| 1 | OUT1 | FAULT_N |
| 10 | IN4- | REF40 |
| 11 | IN4+ | PI_MON |
| 12 | GND | GND |
| 13 | OUT4 | FAULT_N |
| 14 | OUT3 | FAULT_N |
| 2 | OUT2 | FAULT_N |
| 3 | VCC | FC_5V3 |
| 4 | IN2- | RAMP |
| 5 | IN2+ | L_MON |
| 6 | IN1- | RAMP |
| 7 | IN1+ | R_MON |
| 8 | IN3- | REF40 |
| 9 | IN3+ | CUT_MON |
