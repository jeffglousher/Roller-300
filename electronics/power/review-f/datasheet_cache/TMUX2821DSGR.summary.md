# TMUX2821DSGR

[TMUX2821 pp 3,19,31–32](https://www.ti.com/lit/ds/symlink/tmux2821.pdf). Targeted evidence only. Check package drawing and application limits before release.

Active high PG gates both channels, pin 9 grounded. Verify off-rail leakage and sample settling. Generic package leads are longer than TI example.

Design pin labels for comparison, using U2.

| Pin | Function | Design connection |
|---|---|---|
| 1 | S1 | I_DIV |
| 2 | D1 | Net-(U2-D1) |
| 3 | SEL2 | FC_PG |
| 4 | GND | GND |
| 5 | S2 | V_DIV |
| 6 | D2 | Net-(U2-D2) |
| 7 | SEL1 | FC_PG |
| 8 | VDD | FC_5V3 |
| 9 | EP | GND |
