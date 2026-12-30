# STUSB4531QTR

[STUSB4531 DS15023 pp 6–8,27,34–36](https://www.st.com/resource/en/datasheet/stusb4531.pdf). Targeted evidence only. Check package drawing and application limits before release.

CC1/2 include 330 pF. Pin 4 programmable GPOD requires NVM configuration and independent host contract qualification. Verify readback via J9, cold attach, detach and reverse cable. Default programming disallowed.

Design pin labels for comparison, using U5.

| Pin | Function | Design connection |
|---|---|---|
| 1 | VDD | VBUS_F |
| 10 | VBUS_EN | SINK_N |
| 11 | DISCH | DISCH |
| 12 | GND | GND |
| 13 | VBUS_VS | VSENSE |
| 14 | HVO1 | NC |
| 15 | VREG12 | V1V2 |
| 16 | VREG27 | V2V7 |
| 2 | CC1 | CC1 |
| 3 | CC2 | CC2 |
| 4 | GPOD | PPS_N |
| 5 | HVO2 | NC |
| 6 | SCL | PD_SCL |
| 7 | SDA | PD_SDA |
| 8 | ALERT | ALERT_N |
| 9 | ADD0 | GND |
