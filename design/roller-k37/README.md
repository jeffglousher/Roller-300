# K37 · Thin removable tire for the K36 wheel

[Open the editable X2D tire plate](plate/K37-Tire.3mf) · [Free tire](tire/K37-Tire.limo) · [STEP](tire/K37-tire.step) · [STL](tire/K37-tire.stl) · [Installed pair, view 71](review/Roller-300-K37.limo) · [Trial record](trial.csv)

![Amber traction bands on both K36 wheels](review/pair.png)

Print **one band** for a bench check on a [K36 wheel](../roller-k36/README.md). Repeat the same plate only after checking fit. The new pair takes two TPU bands, no adhesive, fasteners or new PETG. Keep the drive liner. If removing a wheel, have a [fresh split pin](../roller-k20/pin/K20-pin.3mf) ready for reassembly. Keep the original K36 bare test as a baseline.

## Fit and print

The 1.2 mm smooth tread wraps the existing Ø246 mm rim. Mounted diameter is nominally **248.4 mm**, up 0.98%. Nominal axle height becomes 124.2 mm, giving 83.2 mm under the level housing. The assembly uses the existing axle datum at Z123, so the floor for this study is Z−1.2. Width remains governed by the hubs at 295.8 mm. After 0.30 mm travel per side, the remaining 3.6 mm is shared by print variation, play, runout and measurement uncertainty. Confirm actual width ≤300 mm over a revolution at both endplay limits.

| Section | Relaxed print | Installed gauge |
|---|---:|---:|
| Running OD | 247.2 mm | 248.4 mm |
| Bore on the rim | 244.8 mm | 246.0 mm |
| Lip opening | 242.8 mm | 244.0 mm |
| Channel across a 10.3 mm rim | 10.8 mm | 10.8 mm |
| Overall band width | 13.2 mm | 13.2 mm |

The bore stretches 0.49% at nominal size. The two 1 mm lips limit lateral movement. Only friction transfers torque. A printed joint with insufficient interference can spin even if both lips look perfect. The installed STEP gauge translates the section radially by 0.6 mm to represent contact. It omits elastic thinning, local stretch and creep. **Print only the free tire.** The seated gauge and both tires in the assembly are for clearance review.

Use the saved project at 100% with Bambu TPU for AMS, X2D 0.4 mm main nozzle, textured PEI and Custom filament grouping. Confirm actual spool assignment and use the plate preparation recommended for your TPU. The [Bambu technical sheet](https://store.bblcdn.eu/s8/default/0b83dc5419534babb4287686cb8c7375/Bambu_TPU_for_AMS_Technical_Data_Sheet.pdf) lists Shore 68D. Grip on your floor is unmeasured. Keep the square lip flat on the plate, ramped lip up. The STL uses assembly coordinates. If manually orienting, put the lower Y face down.

| X2D estimate | TPU for AMS | Time | Saved rate |
|---|---:|---:|---:|
| One | 16.41 g | 35 min 14 s | $0.57 |
| Two separate runs | 32.82 g | 1 h 10 min 28 s | $1.15 |

The [repeat slice](plate/audit.json) reproduced the G-code hash and all 218 perimeter tracks across 66 layers. Arachne with four requested wall loops fits three concentric tracks across the running section on 54 layers. The two lips have four or five tracks. Disabling the single-wall top removed the short fill strokes. No infill, support, brim, tower, bridge paths or warnings. Bed margin 4.40 mm. Check for lift, gaps and seam bumps all the way around. No printer submission.

## Fit and compare traction without power

1. Start with the [K36 unloaded checks](../roller-k36/README.md#first-article). Keep the servo uncoupled. Measure the cooled rim width, OD at several angles, wheel runout and relaxed tire circumference. Record the same wheel bare before adding the band. A strip of paper wrapped around the rim is useful for comparing circumferences.
2. Work on the wheel off the chassis. Support the rim close to your fingers. Put the square lip on the bearing side and the ramp on the outside. Seat one sector first, then work both ways around the rim, rolling the ramped lip over the last edge by hand. Stop if the rim buckles, whitens or the band requires tools. Check that both lips are continuous and the band is untwisted. Remove by peeling the ramped lip back progressively.
3. Put matching marks on the tire side and PETG at two opposite spokes. With the wheel off the drive, gently twist the band relative to the rim. Reject movement, slack, damage or a lifted lip. Refit per K36 with the new pin, hand spin, and repeat axial clearance and runout checks. Hold the other side level with independent support. Avoid rolling with one tire fitted.
4. For a repeatable grip comparison, use a loose wheel held upright by a nonrotating fixture at the center, off the servo. Use the same normal load and a clean, replaceable sample of the intended flooring for both runs. Pull the sample horizontally with a spring scale and record first slip force three times bare and three times fitted. Stop at initial movement. If the marks move relative to each other, the tire slipped on the rim. If marks stay together and the floor sample moves, the contact patch slipped. A fixture that rolls or tips invalidates the run. Look for repeatably higher force with unchanged marks and no floor marking.
5. After both wheels pass, repeat the unloaded hand roll, checking for creep after forward and reverse travel and again after 24 hours. Reject rim slip, tread walk, seam thump, permanent wobble, increased drag or rub. Recheck clearance and marks after storage. A thin hard band may still slide. Powered starts, stops, guards, payload and child use remain separate gates. This coupon has no load rating.

## Evidence and scope

The [native reopen](review/reopen.json) found 56 features, 73 views, zero errors. K36 views 1–70 are preserved. Views 71–73 show the pair, rim and separated parts. The last is an exploded illustration. The helper could not load the full historical payload directly, so authoring used the active bodies and retained the full history for desktop replay.

The [native checks](fit.json) preserve the 666 K36 pair results including the two existing smooth servo proxy overlaps. Of 75 added pairs, 65 screened out by padded bounds. The other ten returned empty Common with 12 self controls. A further 47 service operations with 20 controls checked both hands. The relaxed tire intentionally overlaps the rim. The installed gauge clears at ±0.20 mm axial shift and catches at ±0.45 mm. The 0.25 mm nominal side gaps can close due to print variation.

A cylindrical opening expanded to 246.4 mm clears the wheel for insertion. That represents 1.48% uniform expansion at the narrowest free lip. It does not predict localized strain or mounting force. A coaxial annulus covers rotation and 70 mm outward pull with 1 mm axial and 0.8 mm outer radial reserve. The frame, caps, pin tool and 12 straight driver approaches cleared. Remove the lid before lifting a whole drive as in K36. No claim of qualified traction, retention under torque, durability, ride noise or physical assembly.

Run `py -B design/roller-k37/check37.py` for retained evidence and `py -B design/roller-k37/plate37.py` for an independent offline re-slice. Mechanical retains the native design, editable project, receipts and images within 12 MiB until superseded and unreferenced. Temporary G-code and owned CAD sessions are released.
