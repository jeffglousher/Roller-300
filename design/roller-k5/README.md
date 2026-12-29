# Roller K5 · transverse PETG wheel lock

[Five-view walkthrough](review.html) · [Native assembly](review/Roller-300-K5.limo) · [Parts and quantities](register.json) · [21 editable X2D projects](Roller-K5-projects.zip)

**28 December 2026 · Disconnected fit study.** Start with the [stub](bench-print/thread-stud.3mf), [nut](print/nut.3mf) and [clip](print/key.3mf) alone. The three separate projects total **14.63 g PETG HF** and about 62 minutes of slicer time. No wheel, chassis, servo, wire or purchased lock hardware is needed for this check. No print, power, child use or strength release.

![Side entry after seating the nut](review/order.png)

## What changed

Hand-seat the printed nut, line up the two transverse holes and push the red clip straight through. The solid blade keys the nut to the stud. Its curved limb wraps past the crown and keeps the blade in place. The nut still holds the axial load. Use the [stud view](review/nose.png) and [nut view](review/hooks.png) to see the same clip with one part hidden. This is a removable R-clip concept. It has no secondary thread, no pair of legs behind the web and no safety-wire rating.

| Per side | K4 | K5 |
|---|---:|---:|
| Nut outside diameter | 91 mm | 30 mm |
| Wheel windows | 8 | 0 |
| Nut | 21.63 g | 5.90 g |
| Clip | 1.23 g | 1.14 g |
| Combined lock | 22.86 g | **7.04 g** |
| Center trial diameter | 92 mm | 44 mm |
| Center trial | 49.45 g | 29.29 g |

The lock saves 15.82 g per wheel, 69.2%. Most comes out of the nut. The clip itself saves 0.09 g. It is longer end to end at 38 mm so it can cross the nut. Its entire flat envelope is 38 × 22 × 3.2 mm. The [one-side trial](review/coupon.png) drops from 273.60 to **237.68 g**, including the unchanged 131.23 g frame cut. The [vehicle](review/roller.png) drops from 1100.35 to **1065.17 g** in the current print estimates. Totals exclude extra tests, guides, packers, stops, guards, cables and electronics. These are separate-plate slicer estimates. The full wheel estimate changed after closing the slots and reslicing. Do not infer that filling holes reduces solid volume.

The direct-drive servo adapter, TPU for AMS cushion and liner, 20 mm square, Ø35 journal, two 6007-2RS bearings per side, spacers, integrated mounts, keepers, rims and tread interfaces are unchanged. Only the distal receiver, sleeve nut, key and wheel web are revised. The smaller trial is a coaxial cut of the new wheel. Both sides use the same right-hand thread and a rigid half turn about Z. No change to electronics, the main historical model or prior revisions.

## Dimensions and tradeoffs

* The Ø20 sleeve starts at Y130.3, 1 mm clear of the socket taper. It bears via the Ø30 head against the wheel at Y140.3. The Ø12 × 2.4 rounded PETG thread ends at Y140.1. Projected engagement is now 9.8 mm, about **4.08 pitches** before runout, down from six. The annular contact land is 4.7 mm wide outside the Ø20.6 pocket. Leverage and bearing area both decrease.
* A smooth Ø10 pilot extends to Y147.9. The 5.6 × 3.8 mm window runs through it and the nut at Y144.0. The pilot has 2.2 mm side ligaments on center, 2.0 mm to the thread end and 2.0 mm of cap. The head has 1.8 mm to the seat and 2.0 mm to the outside. The blade is 4.8 × 3.2 mm with 0.40 mm nominal side clearance and 0.30 mm axial clearance per face. The main curved section is about 2.8 mm wide. The blade projects 2 mm at the exit and the grip projects 6 mm from the opposite side.
* **Alignment is the first risk.** The ports were cut after rotating the female thread 23° toward the seating flank from its free-running phase. The nut face meets the wheel at the aligned position in CAD. This does not establish preload. Only two equivalent port alignments exist in a turn, 1.20 mm of free advance apart. K4 had 56. Even 0.10 mm of seat error corresponds to 15° of thread phase. At a fixed pin position the nut obstructs a 3° turn in either direction and the stud obstructs 8°. Both parts can have simultaneous play. If the lock misses at a sound seat, record the angular error and axial gap. Re-clock the port in CAD after measurement. Never chase the next half-turn, loosen a clamped joint to find a hole, or hammer the clip through.
* The relaxed lip overlaps the crown by 1.30 mm on a centered straight pull. Nominal sideways play can consume some of this. A prescribed opening motion lifts the lip 1.94 mm and leaves at least 0.28 mm calculated clearance. The spring should return to its relaxed shape when seated. Test spring return, pullout, snagging, reverse torque and hand access on real parts. A ramp can also cam out accidentally. There is no qualified retention force.
* Nominal outside width stays **296.60 mm**. Nut and stud end at 147.90 mm per side, inside the 148.30 mm rim. Clip ends at 145.60 mm, or 145.90 with centered axial clearance taken up. Budget 0.30 outer float, 0.15 bearing play, 0.40 location, 0.35 runout and 0.20 combined print, clamp and residual variation per side. This gives 299.40 mm, leaving 0.40 to the 299.80 receiving limit. These are allocations only. Measure both axial extremes over a full revolution, including tilt, clamp play and any clip migration. Stop above 149.90 per side, 299.80 overall, or on any rub.

## Plate setup and inspection

Use the supplied 3MF orientations. Bambu X2D, 0.4 mm nozzle, 0.20 mm layers, four walls, 15% gyroid, 3 mm outer brim, supports disabled. The six new projects use **Bambu PETG HF**. Verify the actual spool and plate settings. The original flexible inserts and later tread still use **Bambu TPU for AMS**. The lock is entirely PETG. There is no qualified temperature or environmental range.

| Part | Bed face | Inspect before use |
|---|---|---|
| [Clip](print/key.3mf) | Broad face flat, flex in XY | Free the brim fully. Check the inner bend, entrance chamfer and lip for fusion or notches. Bridge feature at layer 12. |
| [Nut](print/nut.3mf) | Broad outside annulus down, sleeve up | Check port roof near layer 30, internal lead, first thread and both walls. |
| [Stub](bench-print/thread-stud.3mf) | Ø26 foot down, stud upright | Check trapped strings in the socket, first thread and port roof near layer 130. |
| [Receiver](print/receiver.3mf) | Servo end down, stud upright | Check square roof, long stem straightness, layer bonds and port roof near layer 449. |
| [Center](print/wheel-center.3mf) | Wheel outside face down | Check pocket shape, taper, bore, journal and narrow edge of the cut. |
| [Wheel](print/wheel.3mf) | Wheel outside face down | Later only. Inspect web, rim bridges, roundness and runout. |

[Main slices](print/plates.json) and [stub slice](bench-print/plates.json) include feature locations and profile hashes. All six new meshes are single closed components. The projects sliced with no warnings and zero support moves. Bridge, floating shell and overhang features remain. A flat part can have internal bridges over infill. Port roofs span 5.6 mm. Reject sag, loose strands, missing thread flanks or distortion. Keep supports off and revisit the geometry if any part needs them.

## Disconnected sequence

1. Print only the three parts in **01-cross-lock**. The short sample incorporates a dummy web stop at the production depth and a native cut of the actual stud. Measure port height and width, blade dimensions and pilot cap. Try the clip through each loose component first. Check that the nut threads freely from the end, then seats by hand without shaving, skipping or bottoming on the pilot. Record the seating angle, axial play and alignment before inserting the clip.
2. With the holes aligned, slide the tapered blade through the near wall, smooth pilot and far wall. Ease the flared end over the crown. Confirm visible exit, full spring return and positive rotation stops both ways. Mark the nut and stud. Apply gentle alternating hand twist and a straight pull without lifting the arm. Stop on rotation past the lock or uncommanded release.
3. **Removal**. Restrain the receiver. Lift the curved lip radially away from the nut. Push the exposed blade nose toward the grip with a blunt tip if needed, then pull the grip sideways until completely clear. Only then unscrew the nut. A 2.8 × 2.3 mm straight push envelope was screened. Try ten cycles and a 24-hour seated dwell on the coupon. Record insertion and removal effort, free play and residual set. Stop on whitening, cracks, permanent opening, jam, creep, shaving, loss of retention or any need to pry against the threads. Keep the loose clip contained and away from children. Use a fresh clip for the next trial.
4. If that passes, use **03-mount-check** and the [existing fit gates](../roller-kit/README.md) for the actual servo, center screw, fasteners, packers, wire exit, bearing seats and seals. One side still needs two 6007-2RS bearings, one INJS035-360 with its matching center screw, six M4 × 20 socket caps, six M4 flats and six M4 plain nuts. The servo center screw is absent in CAD. Verify its thread and depth physically. No M6 hardware is required.
5. Use **04-drive**, **05-keepers**, **06-trial-only** and the service guide. Fit the free TPU liner in the receiver, center the bearings and spacers, insert the journal and align the drive square. Reject rolled TPU, forced fits, seal drag and eccentricity. Seat the nut and clip using steps 1–3. Support both ends while docking the adapter and lowering into the integrated frame cut. Fit keepers and strap, nuts from the side and screws from above. Check outside-only release twice, support loose spacers and slide the wheel center out 72 mm after removing the lock. Do not force the servo around. Hold the full wheel, power and vehicle tests pending receiving checks, axle retention, physical access, guards and a separate safety review.

## Verification and limits

[Assembly](review/views.json) · [Independent reopen](review/reopen.json) · [Native fit ledger](fits.json) · [Bench coupon ledger](trial.json) · [Helix bounds](flanks.json) · [Clip path](spring.json)

The saved assembly reopened with 57 bodies, 18 named views and zero errors. Views 01–11 carry forward the earlier configurations. Views 12–18 show the revised lock and service order. [Clip source](clip/clip.limo), [nut and stud](lock/lock.limo), [wheel and cut](hub/hub.limo) and [coupon](bench/bench.limo) have adjacent STEP and STL exports. The failed first snap-inferred sketch is recorded separately in [rejected profile](clip-profile-failed/build.json). The selected sketch checks every vertex before extrusion.

All 199 native topology operations matched the expected result, including 89 controls. The audit uses positive self-intersections, seated Common, deliberately blocked poses, enclosing sweeps, mirrored frame checks and two-way cuts for both trial sections. The blade and side access have swept rigid envelopes. The native screw-motion samples alone cannot certify a compliant path. The clip calculation separately bounds straight polygon edges during a prescribed constant-curvature opening, full 40 mm slide and relaxation. It includes interpolation padding between curvature samples. It assumes an ideal round nut and an aligned blade. It does not predict PETG stress or force. The helical calculation bounds whole native mesh triangles in 1440 pitch intervals, including phase take-up. The free screw path gives a nominal lower radial gap of 0.234 mm and the 23° seating arc gives 0.062 mm. These mesh results exclude manufacturing error, load and wear.

The next physical gate is the three-piece lock trial. Thread stripping, axial layer separation, side-hole cracks, spring fatigue, impact, heat and moisture, clamp relaxation, loss of the small part, backlash, quietness and child use remain open. There is no test data on these risks. No print submission or electronics change was made.

Run `py -B design/roller-k5/verify5.py` and `py -B design/roller-k5/test_k5.py` from the repository root. Keep the original evidence intact. Authoring requires new output directories. Roller mechanical owns this study under 64 MiB until superseded and unreferenced.
