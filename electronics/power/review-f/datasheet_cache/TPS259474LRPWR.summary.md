# TPS259474LRPWR

[TPS25947 pp 5–11,30–34,40–41,73](https://www.ti.com/lit/ds/symlink/tps25947.pdf). Targeted evidence only. Check package drawing and application limits before release.

Pin 5 input and 6 output. Latch-off variant only. 1.65 kΩ to pin 9 and 100 nF to pin 10. PG on 3. Test actual trip current, reversal, startup limiting and reverse blocking. Pin 7 open, pin 8 ground. Positive surge protection unresolved.

Design pin labels for comparison, using U11.

| Pin | Function | Design connection |
|---|---|---|
| 1 | EN | EF_EN |
| 10 | ITIMER | L_TMR |
| 2 | OVLO | EF_OV |
| 3 | PG | L_PG |
| 4 | PGTH | EF_EN |
| 5 | IN | DRIVE |
| 6 | OUT | L_PWR |
| 7 | DVDT | NC |
| 8 | GND | GND |
| 9 | ILM | L_ILM |
