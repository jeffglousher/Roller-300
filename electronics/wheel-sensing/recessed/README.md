# Roller 300 · Recessed axial wheel encoder

**Uniform pattern reference.** Use the [coded print and decoder](../coded/README.md) for the current single-reader design. The R10 mount geometry and wiring below still apply. The equal-width files on this page cannot identify direction.

**Recessed geometry.** The 24 white marks lie on a flat ring printed directly across the K23 wheel spokes. Their faces are parallel to the wheel side. The fixed reader points perpendicular to those faces, along the axle. The earlier edge track is superseded. Leave the bare K26 bench discs alone.

[CAD and section](review.html) · [Native Limo wheel](wheel/Track.limo) · [Native inboard view](wheel/inboard.png) · [Axial view](wheel/axial.png) · [Slicer image](wheel-top.png)

| Editable X2D project | PETG total | Time estimate | Color changes |
|---|---:|---:|---:|
| [Test three marks first](K23-coupon-axial.3mf) | 7.63 g | 28 min 50 s | 4 |
| [One full wheel](K23-wheel-axial.3mf) | 214.22 g | 6 h 08 min 56 s | 4 |

The full wheel uses about 19 g more filament and 38 minutes more than the earlier lip version. The extra material supports the ring. These estimates include the tower and material changes. Both sides use the same part. No separate ring installation, adhesive, magnets, extra board or changes to the hub connector map. No release for manufacture or operation.

## Alignment and service

- The original inner lip stays at |Y|108.4 mm. The new track occupies radii 93 to 101 mm, centered at 97 mm. The reading face is at |Y|127.5 mm, recessed 19.1 mm and standing 1.2 mm above the spokes. A 1.2 mm thick continuous rib starts on the print bed and flares at 45° to carry the 8 mm wide track. It joins the original spokes. The four tire bosses stay outside this ring.
- Aim the [SEN0017 V5](https://wiki.dfrobot.com/sen0017/) optical centers at X65, Y ±114.1, Z195 mm, looking outboard along ±Y. This puts each optical face 5.7 mm inside the opening. The face is shielded around the perimeter. The housing and cable extend back toward the chassis. The wheel remains open between spokes.
- The nominal gap is 13.4 mm. With assumed ±3 mm axial motion, the gap spans 10.4–16.4 mm within the published 10–20 mm range. With ±1 mm radial error, the spot has 3 mm available to the nearer track edge at the center of a mark. These are design allowances. Actual endplay, runout, spot size and contrast remain unmeasured.
- The [Limo placement study](mount.json) uses the unchanged S05 assembly and 26 new solid gauges, including two 14 × 22 × 44.5 mm reader and plug envelopes, two bracket corridors and 2.4 mm cable segments. Nominal left and right cable chords are 113.55 and 132.97 mm. The narrowest modeled lead gap is 1.288 mm. Verify 150 mm leads for slack, bends, installation and retention. The bracket corridors only reserve space. Measure the actual modules before designing the retaining clips.
- The [separate sweep check](validation.json) includes the revised wheel meshes and uses conservative triangle bounds over all angles, including the two motion allowances. The minimum separation to the modeled reader and lead gauges is 5.9 mm. Outward removal increases axial separation. The added ring lies inside R101, clear of the K23 R111.1 nut paths. A circumscribed AF7 nut envelope has 6.06 mm radial margin to the ring. Verify tool and finger access before assembly. No change to the drive, nut pockets, TPU tread or outer retaining ring.

## Electronics and qualification

Use the [R10 hub](../../installed-s05/README.md) with the [existing electrical plan](../README.md#one-reader-and-one-harness-per-side). Left J5 leads to BCM24 and right J6 to BCM23. Hub pins 1, 2, 3 go to sensor 3, 2, 1 respectively for ground, 3.3 V and signal. Verify the keyed lead by continuity. Keep clear of the identically numbered servo power ports. The R10 and Rev G designs are unchanged. Each 7.5° mark now spans 12.70 mm at the reader. The encoder still yields 24 rising edges per revolution, unsigned. The earlier slow-speed timing trial remains a simulation.

1. Open the small test project in Prepare and verify two opaque PETG Basic colors, black body and white marks, 0.4 mm nozzle, 0.20 mm layers, textured PEI and no supports. Keep the parts registered and the outboard face down. In the [coupon](coupon-slice.json) and [wheel](wheel-slice.json), the white inlays occupy layers 61–64. The scanner checks layer 64 where the track ends. The rest of the wheel continues to layer 160. Both offline slices reported no warnings. All 90 and 720 sampled paths respectively matched the intended colors. The slicer does not establish adhesion, print stability or infrared contrast.
2. Check each actual reader on the sample at 10, 13.4 and 17 mm, at ±1 mm radial offset and under onboard lights and room light. With a dark lead-in and exit, require three clean high intervals. Check actual sensor levels and stationary false triggers. Inspect rib integrity, color bleed, adhesion and flatness before committing to a wheel.
3. With a qualified sample, confirm the full wheel clears the head, hardware and cables throughout rotation and removal. Check the actual clip, lateral motion, balance and load. On a free test spindle verify 240 rising and 240 falling edges in ten turns each way, with zero on the stationary wheel. Do not force a connected gearbox. Qualify signal loss and stall response separately before operation.

## Evidence

[Validation](validation.json) · [Reopened native captures](wheel/captures.json) · [Coupon CAD](coupon/Trial.limo) · [Wheel build](track.py) · [Reader fit](mount.py) · [Slicing](optical_plates.py) · [Path checks](axial_paths.py)

Use the project Python with `python -B validate_axial.py` in this folder. It rebuilds the editable project contents in temporary storage, verifies source hashes, captured results, coverage and sweep bounds. For fresh output use an isolated copy with empty output locations. Run `track.py wheel`, `coupon.py`, `capture.py`, `mount.py`, `optical_plates.py coupon wheel` and `validate_axial.py --record`. Keep original mechanical checkout files, printer sessions and shared CAD untouched. Roller electronics owns this review within the 26 MiB wheel-sensing budget until superseded and unreferenced. No printer commands retained.
