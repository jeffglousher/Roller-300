# Roller 300 · Stereo hearing, speech and e-paper

**Archived comparison.** [I2](../interaction-02/README.md) supersedes this proposal for planning. Do not combine the I1 pin assignments or BOM with I2.

**I1 engineering draft · 29 December 2026 · fabrication on hold.** Use two top-port digital microphones, a mono class-D amplifier, one microphone-enable LED and a 1.89-inch monochrome e-paper window. The Pi Zero 2 W plugs straight into the existing 40-pin socket. The microphones and amplifier are factory fitted. Home assembly adds a prewired speaker and one cable to the lid display. Keep the two custom PCBs. There is one purchased display adapter behind the glass.

[KiCad schematic](Interaction.kicad_sch) · [Schematic PDF](Interaction.pdf) · [GPIO assignments](gpio.csv) · [New parts and pin nets](additions.csv) · [Reproducible checks](checks.json)

The schematic incorporates the live [R09](../hub-r09/README.md) circuitry. See section 01 for J1 and sections 14–16 along the bottom for the additions. **Only the 12 former no-connects on J1 change in the original circuit.** All other 247 pin assignments are preserved. The draft adds 23 top-side placements, bringing the proposed fitted count from 52 to 75. The R09 board and [E04 Rev C](../power/board/README.md) remain unchanged. There is no I1 routing, production BOM or print release.

## What the robot can do

- **Hear and respond.** Two synchronized channels allow recording from both sides and experimenting with left/right sound direction. Use one mono speaker for prompts, voice and sound effects. Start with push-to-talk and turn-taking. Simultaneous transport works in principle. Echo rejection, wheel-noise suppression and reliable direction finding need testing on the assembled robot.
- **React immediately.** Retain the independent front and floor lighting zones on GPIO12 and GPIO13. The separate red D11 shows when both microphones are electrically enabled. It shares MIC_EN and needs no software refresh. It indicates enable state only. It cannot prove recording, transmission or hardware privacy.
- **Show persistent information.** Use the lid window for identity, last-known battery with timestamp, an expression or a service code. Refresh on selected state changes. E-paper can retain obsolete information indefinitely after a crash or power loss. Never use it as proof of live link, listening, arm or stop state. Keep timely alarms on live channels and preserve the Pixracer's independent safety functions.

The Pi owns Wi-Fi and audio. Robot Studio remains the operator interface. The TOPDON retains the Pi USB data port, the floor camera retains CSI, depth retains J2, and J4 retains telemetry to either Pixracer. Both RPM signals and camera power remain intact. No ESP, USB audio adapter, second audio card or USB hub required. Robot Studio's physical link remains separate work.

## The screen and its cost

Use the [Good Display GDEM0189T61](https://www.good-display.com/product/1240.html), [introduced 16 September 2026](https://www.good-display.com/news/223.html). Its SSD1681 supports 200 × 152 pixels over four-wire SPI. The 44.83 × 38.80 × 1 mm outline leaves a 38.20 × 29.03 mm active window. The manufacturer lists 0–50 °C operation, 4.5 mW typical panel power, **0.3 s partial** and **2 s full** updates. No touch or backlight. Keep the indicator visible in darkness.

| One display assembly | Listed USD | Scope |
|---|---:|---|
| [GDEM0189T61](https://buy-lcd.com/products/gdem0189t61) | 5.79 | Panel only, sale price. The shop also lists a bundled option. |
| [DESPI-C02](https://www.buy-lcd.com/products/development-kit-connection-adapter-board-for-eaper-display-demo-kit) | 8.40 | Separate sale price for the manufacturer's matched adapter. Includes the flex socket and external boost parts. |
| [Modtronix CAB-8F-8F-20CM](https://modtronix.com/product/cab-8f-8f-20cm/) | 2.20 | Candidate preterminated 1×8 to 1×8 female cable. Confirm pitch, row, keying and pin order at both ends. |
| **Display subtotal** | **16.39** | **$32.78 for two** at these unit prices. Excludes taxes, shipping, the carrier parts and PCBA. No purchases. |

These are separate list items checked on 29 December 2026, not a bundle quote. The two sale prices were shown against $6.89 and $9.99, or $19.08 per display with the cable at those comparison prices. The [older 2.13-inch panel](https://buy-lcd.com/products/213-inch-250x122-raspberry-pi-epd-electronic-epaper-price-tag) saved $0.90 at sale prices. It offers the [same 0.3 s partial time, 1.5 s fast and 3 s full](https://www.good-display.com/product/391.html). The new screen's squarer window, smaller longest dimension and shorter clearing refresh suit this housing. The $4.89 and 1.5 s figures apply only to that rejected panel.

**Refresh time is the time to change pixels.** It does not establish continuous frame rate. [Good Display's usage guidance](https://www.good-display.com/news/80.html) calls for a full clearing pass after five partials and 180 s rest after an update set. Its [general FAQ](https://www.good-display.com/news/238.html) also advises extended intervals, especially in the cold. Coalesce events, sleep after each set and default to at least 180 s between scheduled updates pending guidance for this exact panel. Use D11 and the speaker for immediate feedback. Avoid animation loops or a live battery meter on the glass.

## Pi connection

The [Pi I²S pin table](https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-009699-WP-1-Using%20the%20I2S%20peripherals%20on%20Raspberry%20Pi%20SBCs.pdf#page=7) and [R09 pin register](../hub-r09/pins.csv) agree. The checked assignments below use BCM numbers. Physical pins refer to J1, including on the inverted Pi.

| Function | J1 pins | BCM GPIO | Direction at Pi |
|---|---|---|---|
| I²S bit and word clocks | 12, 35 | 18, 19 | Out to both mics and amplifier via R29/R30 |
| Both microphone slots | 38 | 20 | Shared input |
| Mono speaker data | 40 | 21 | Out |
| Microphones plus D11, amp enable | 29, 15 | 5, 22 | Out, both held low at boot |
| SPI0 transmit, clock, CE0 | 19, 23, 24 | 10, 11, 8 | Out, chip select pulled high |
| Display reset, data/command | 7, 26 | 4, 7 | Out, disable CE1 |
| Display BUSY | 31 | 6 | In through R34 |
| Spare SPI0 MISO | 21 | 9 | Leave unused. Reserve pins 27/28 for ID. |

Keep GPIO16 on J1.36 for USB_EN. Do not enable a conflicting 1-Wire overlay on GPIO4. GPIO9 is the one remaining general signal pad on J1 without a circuit assignment. GPIO25 remains routed to the unpopulated optical B branch. Leave U2, C3, C4, R2 and J3 unpopulated. Moving J3 and combining display and depth current sensing are unnecessary. U5 continues to measure the depth branch alone.

### Two microphones, one audio device

Use two [MEMSensing MSM261S4030H0R, rev 1.7, pp. 3, 7, 10](https://dfimg.dfrobot.com/wiki/19409/SEN0526_i2s-mems-microphone_datasheet_v1.0.pdf). Pins 1 ground, 2 open, 3 WS, 4 shared MIC_EN, 6 BCLK, 7 shared MIC_SD, 8 PI_3V3 with one 100 nF each. **Pin 5 low on U9 and high on U10** selects complementary slots. Each mic releases SD after its last bit, allowing the other microphone to drive the same input. One shared 100 kΩ pull-down. A third mic needs a different transport. Keep debris, adhesive and wash out of both ports. The datasheet permits 3.3 V. Verify reel revision and logic levels because the [assembly catalogue](https://jlcpcb.com/partdetail/3020642-MSM261S4030H0/C2840615) lists the 1.8 V test supply.

GPIO5 drives both CHIPEN inputs, R24 (1 kΩ to ground) and the [D11 LED](https://www.digikey.com/en/products/detail/kingbright/APT1608SURCK/1747522) via R26 (1 kΩ). Check boot defaults, input thresholds, indicator visibility and the loaded GPIO high voltage. Verify no unintended capture at reboot. MIC_EN defaults low, with no recording, retention or transmission without an explicit listening request.

- **Output** · [MAX98357AETE+T, TQFN-16, pp. 5, 15, 28, 33](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf). Use the A suffix for I²S. Pins 7 and 8 to SYS_5V from J1.2/4 with local 100 nF and 10 µF. Ground 3, 11, 15 and exposed pad. Leave 5, 6, 12 and 13 open. Pin 2 to VDD through 100 kΩ sets +3 dB. Pins 9 OUTP and 10 OUTN to [B2B-PH-SM4-TB](https://www.digikey.com/en/products/detail/jst-sales-america-inc/B2B-PH-SM4-TB/926641) pins 1 and 2. **Neither speaker contact goes to ground.** The stock 42 cm lead exceeds the amplifier's 30.5 cm emissions example. Route both wires together in printed clips away from antennas, USB and the microphone. Leave the plug intact. Verify speaker inductance above 10 µH for filterless operation, emissions with the actual lead and any output filter need.

Use the [Pi Voice HAT codec driver](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/sound/soc/bcm/googlevoicehat-codec.c) as the starting point. One full-duplex ALSA device, 48 kHz, two 32-bit slots, S32_LE, 3.072 MHz BCLK, 24 valid input bits per channel. Retain both slots and duplicate mono playback. In a board-specific copy of the [Pi overlay](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/arch/arm/boot/dts/overlays/googlevoicehat-soundcard-overlay.dts) remap **both** `brcm,pins` and `sdmode-gpios` from 16 to 22. The unmodified overlay can toggle camera power. Start clocks before playback, fade to silence and disable the amp before stopping clocks. Hold mute during camera power changes. Verify on the installed kernel and retain an overlay-free boot path.

### Display and speaker harnesses

Use the [single-CS SPI0 overlay](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/arch/arm/boot/dts/overlays/spi0-1cs-overlay.dts) with `no_miso` and CE0 on GPIO8. CE1 must remain disabled for GPIO7 to serve as D/C. Keep chip select high while idle and during reset. Use a single bus owner, conservative initial SPI clock and bounded BUSY timeouts. The [SSD1681 BUSY output](https://files.seeedstudio.com/wiki/Other_Display/154-epaper/IC%20Driver%20SSD1681.pdf#page=8) is active high. Missing or stuck display should suspend refreshes without delaying telemetry or drive.

| Harness | Mating assignment |
|---|---|
| J9 → [DFRobot FIT0502](https://www.dfrobot.com/product-1506.html) | Stock two-contact PH2.0 pair for one 8 Ω driver. Confirm the specific unit sold as “stereo” exposes that isolated pair. Mark **SPK ±** and keep inaccessible to battery leads. |
| J10 → [DESPI-C02](https://www.good-display.com/blank7.html?productId=516) | Proposed straight P2 pins 1–8 are PI_3V3, GND, SDI, SCK, CS_N, D/C, RES_N and BUSY. The [reference drawing](https://www.laskakit.cz/user/related_files/despi-c02_sch_v1-0.pdf) numbers these from 3.3 V. The vendor's function list starts at BUSY. Confirm pin 1 against the actual board and continuity before connecting. |
| DESPI-C02 → panel | Seat its integral 24-contact 0.5 mm flex in the adapter latch. Match the SSD1681 RESE setting to the actual revision. Do not assume earlier switches or cables are identical. |

Use one short factory-terminated cable assembly with printed polarization blocks and strain relief, as the proposed [J10 header](https://www.digikey.com/en/products/detail/shenzhen-shouhan-technology-co-ltd/2-54-8PLT/29776418) and stock sockets are unkeyed. A reversed cable would cross power and logic. **Hold** until keying physically prevents reverse insertion and offset, and the actual adapter has the proper preinstalled mating header. No loose individual jumpers, hand crimping or user soldering. Maintain [Pixhawk vehicle interfaces](../design-methodology.md) and the one depth Qwiic lead. Speaker and screen connections are internal equipment leads only.

## Packaging study

The [assembly export](../hub-r09/installed/assembly.json) and live PCB were checked together. Coordinates in mm are relative to the installed dock. X increases toward the thermal camera. The board surface is Z 176.6. These are **reserved volumes**. The physical I1 parts and print features are still to be modelled.

| Item | Centre X, Y | Trial envelope or constraint |
|---|---|---|
| Microphones | 60, ±34 | 7 × 6 × 4 each. Separate matched 13 mm side ducts with 3 × 3 mm clearance, sealed at each top port. A 5 mm wide direct vertical sleeve would meet Serial 2 or the servo leads. Verify wheel noise, wind, channel polarity and matched delay. |
| Amplifier and speaker plug | 50, −8 and 60, 6 | 13 × 10 × 4 and 9 × 9 × 16. Check data-boot clearance, thermal pad and speaker wiring beneath the controller. |
| Display plug | 48, 10 | 9 × 24 × 17. Plan a supported lateral cable exit. Check plug body, bend, reach and removal with the controller installed. |
| Lid window and drive adapter | 31, 0 | 49 × 45 × 15 at Z 212–227. Panel faces up near the rear. The 41 × 22 adapter goes behind it. Verify header, ribbon bend, window, glass isolation and service loop with actual parts. |
| Enable LED | 20, −35 | 5 × 4 × 49 vertical light-pipe envelope. Lens and glare checks pending. |

The 68 mm mic separation gives up to about 9.5 samples of arrival-time difference at 48 kHz in free air at 343 m/s. Two microphones cannot resolve all front/back ambiguities. Verify the final **external** port spacing separately. The [speaker](https://www.farnell.com/datasheets/4376732.pdf#page=2) needs a baffled 70 × 30 × 16 mm cradle with 63 × 24 mm screw centres, away from both controller magnetometers and mic openings. Its position remains open.

The checked boxes clear each other and the rigid assembly boxes excluding the hollow cover. Board locations avoid existing footprint boxes, front traces and vias. This does not check planes, underside keep-outs, tolerances, PCB routing, flex, vents through the cover, access through the outer Roller shell or magnetic interference. Both controllers need physical checks.

## Power, interference and verification

One battery supplies E04 U3 channel 2 → L2 → F2 → power-board J3 → Pi PWR IN. The amp takes SYS_5V via J1.2/4. The mics and display use PI_3V3 via J1.17. No draw from FC power or servo feeds. These are equivalent Pi-input allowances. Verify available Pi 3.3 V regulator and contact margin separately, including display boost startup.

| Current case | Pi total | With USB high current-limit substitution | Margin to 2.5 A after substitution |
|---|---:|---:|---:|
| Amp off, ignoring shutdown leakage | 2,160 mA | 2,333 mA | +167 mA |
| Low gain | 2,310 mA | 2,483 mA | +17 mA |
| Stress | 2,410 mA | 2,583 mA | −83 mA |

The [2,100 mA baseline](../hub-r09/power-budget.json) includes 500 mA for thermal USB. Add 10 mA for stereo and enable circuits, 50 mA for the display branch and 150 mA for low-gain playback, or 250 mA for the stress case. The high-limit substitution replaces 500 with 673.129 mA using the existing U8 screen. The [2.5 A target](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf#page=3) is for source sizing. The 3 dB gain selection gives a calculated 0.35–0.46 W for a full-scale sine into a resistive 8 Ω load. These estimates do not bound startup or music peaks.

The [F2 hot example](../power/board/ratings.md) allows 2.10 A at 70 °C, **210 mA below** the low-gain case. Existing Pi voltage corners and the supply path remain open. Extend [P10 and P19](../hub-r09/power-tests.csv) to full camera, radio, lighting, stereo, refresh, reconnect and wheel transitions. Measure supply drop, heat, mic noise, missed frames, sound level, live LED indication and fail-safe behaviour. No hardware tests or firmware deployment occurred.

The EMC tool flagged the USB_EN reference plane and USB_FAULT_N return vias on R09, plus filtering near the Pi lead on E04. These are prompts for inspection, not measured failures. Inspect actual filled planes, filter need and cable coupling before layout release. Keep I²S over uninterrupted ground, keep speaker and display boost loops away from the microphones and antenna, and verify the 33 Ω damping values at the actual edge rates.

### Reproduce the evidence

Run [make_draft.py](make_draft.py) and [check_boards.py](check_boards.py) with KiCad 10 Python. Set `ROLLER_SKILLS` if the local skills are outside `~/.codex/skills`. The default verifies the generated files. With reviewed source changes, `--write` regenerates the draft or the checks respectively. Re-export the PDF in KiCad after schematic changes. Keep hand edits safe before regenerating.

The check runs both KiCad skills and the EMC analyser in temporary snapshots of the existing R09 and E04 designs, excluding archived Rev B. KiCad 10.0.9 reports zero native ERC, refilled DRC, open connections and parity issues for those boards. The draft separately passes ERC. Its **338 electrical pins** match the expected 247 unchanged, 12 reassigned and 79 new. The new schematic has no PCB DRC yet. Manufacturer references were reviewed manually. The microphone, amplifier and J10 footprints remain on hold.

Next, verify exact connector revisions, 3.3 V margins and mic land patterns. Model real plugs, speaker and lid in an isolated assembly, then route the new carrier and repeat the electrical, mechanical and EMC checks.
