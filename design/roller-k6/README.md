# Roller K6 · flat split-nose wheel pin

[Interactive views](review.html) · [Selected pin 3MF](flat/split-pin.3mf) · [Native assembly](review/Roller-300-K6.limo) · [Parts register](register.json) · [Full project pack](Roller-K6-projects.zip)

**28 December 2026 · Unpowered bench candidate.** K6 replaces just the K5 curved clip. The printed nut, stud, wheel, two bearing supports, integrated frame, direct servo drive and TPU for AMS parts are unchanged. Use one pin on each drive. No additional screw, wire, washer or tool is left on the wheel. Nothing has been printed or powered.

![Straight pin and split nose](review/pin.png)

## The first print

If the K5 coupon and nut are available, print **only [split-pin.3mf](flat/split-pin.3mf)**. Otherwise use all three separate plates in `01-cross-lock` from the archive. There is no need to print a wheel for this test.

| Plate | Orientation | Estimated PETG HF | Slicer time |
|---|---|---:|---:|
| [K6 pin](flat/split-pin.3mf) | Broad 39.1 × 9.6 mm face down, split in XY | 0.63 g | 8 min 34 s |
| [K5 nut](../roller-k5/print/nut.3mf) | Outside annulus down, sleeve up | 5.90 g | 23 min 29 s |
| [K5 stud and seat](../roller-k5/bench-print/thread-stud.3mf) | Ø26 foot down, stud up | 7.59 g | 29 min 54 s |
| **Three plates** | | **14.12 g** | **61 min 57 s** |

Use the saved X2D 0.4 mm nozzle settings, 0.20 mm layers, four walls and 15% gyroid. Supports stay disabled. The selected pin has no brim. The other two plates retain their original 3 mm outer brims. The printer profile is Bambu PETG HF. Confirm actual spool and slot. The thin branches are predominantly perimeter lines. The infill setting applies where room remains.

At equal brim settings K6 slices at [0.71 g](print/plates.json) against [1.14 g](../roller-k5/print/plates.json) for K5, a 38% reduction. The [selected slice](flat/slice.json) saves 45% versus K5 including the brim change. The nut plus pin falls from 7.04 to 6.53 g per side. For perspective, the complete one-drive frame cut and drive set falls by only 0.51 g to 237.17 g. The vehicle print total is 1064.15 g. Slicer estimates exclude extra coupons and the exclusions in the register.

## How it works

The 5.0 × 3.2 mm pin slides sideways through the existing 5.6 × 3.8 mm rectangular openings. The broad head stops it on entry. Two ramps taper to a 5.1 mm overall nose, compress through the openings and spring apart after the far wall. The head is solid. The split terminates near the axis with a faceted 0.9 mm radius. The straight legs are 1.6 mm wide and 3.2 mm thick. Each extreme tip narrows to 1.3 mm. The tip projects 5.1 mm past the nut OD. The curved external spring is gone.

The [through-stud view](review/blade.png), [shoulders](review/shoulder.png), [installed center](review/installed.png) and [release end](review/pinch.png) isolate the interfaces. The shoulders oppose straight withdrawal. The pin limits nut rotation relative to the stud. The printed thread and nut seat retain the axial load. The split now extends into the stud opening, so one leg can flex under reversal. There is less solid section there than on K5. Lower part mass and less exposed geometry are established benefits. Reliability, including any increase in play or failure from a cracked branch, needs a physical comparison.

### Receiving procedure

1. Check the first layer for lift and the slot for strings, fused lines or elephant foot. Inspect the slot root, both hook returns and tips. Measure the 1.8 mm straight split, 6.8 mm free catch width, leg thickness and both rectangular openings. Reject sag at the K5 port bridges or a damaged thread. Do not file away the shoulders to make them pass.
2. Hand-seat the nut on the disconnected stub and inspect the port alignment with light through both walls. Keep the nut firmly seated. If the holes miss, stop and record angular error and axial play. Do not force the pin or loosen the nut to the next alignment. K5's two alignments per turn remain 1.20 mm apart in free advance.
3. Slide in the tapered end, with the broad faces parallel to the wheel face. Press the head straight in and watch for **both catches emerging and separating fully**. Reject a false click inside, one-sided engagement, loose rotation past the stops or pullout on a gentle straight pull. Mark the nut and stud to see movement. Measure endplay before and after fitting the pin.
4. To release, squeeze the exposed flats together using narrow, smooth jaws. Keep them pinched as you push toward the head about 1–1.5 mm, until the nut wall contains the raised shoulders. Then release and withdraw by the head. Stop if either catch hangs up internally. Never unscrew the nut against the pin. Keep the loose piece contained and away from children.
5. Compare against the [K5 clip](../roller-k5/print/key.3mf) on the same coupon if available. Use fresh samples, the same spool and plate, and record which went first. Record insertion effort, release effort, free width, play, pull resistance and visible damage at first fit, after ten cycles and after 24 hours seated. Stop on cracks, whitening, permanent set, accidental release, gouging, loss of grip or snagging. These observations screen the mechanism only. They do not establish a rated force, service life or temperature range.
6. Only after the coupon passes, use a fresh pin for the [one-side frame cut](review/coupon.png). Follow the [K5 drive, bearing, fastener, receiving and width gates](../roller-k5/README.md) with this insertion and release procedure replacing the curved clip steps. Check that the actual jaws can reach, the pin stays engaged and the hub can be removed from outside. Hold power, impact, rider and child-use tests.

## What was checked

* [Native pin](pin/pin.limo), [STEP](pin/key.step), [STL](pin/key.stl) and [build receipt](pin/build.json) describe a single closed part. The [assembly](review/views.json) and [desktop reopen](review/reopen.json) show 57 bodies, 20 saved views and zero errors. The two new detail views show the pinch and head ends. The first 14 view titles are preserved. Detail views 15–17 are retitled for the straight pin. The historical K5 file remains intact.
* [Native fit ledger](fits.json) contains **67 operations including 37 nonempty controls**. Seated checks cover the nut, receiver, center and coupon. Opposing 3° nut and 8° stud attempts hit the fixed pin. Each cropped catch independently obstructs a 0.95 mm straight withdrawal. These rigid stops do not quantify actual torque or retention. Full-stroke bounds check the wheel, trims, ring, tread, frame, opposite side and trial cut. Narrow jaw envelopes cover 1.35 mm of contact length, 2.8 mm axial thickness and the first 1.5 mm push. A real tool must still be tried.
* [Travel calculation](travel.json) treats the split as two symmetric bending beams, with a prescribed 0.70 mm inward movement per side at the shoulder. At fixed longitudinal coordinates, the closing shape stays within 5.352 mm, with a minimum 0.40 mm slot at the flexing section. The native 5.42 mm gauge encloses this moving section through the 40 mm stroke. Squeeze and release take place outside the nut. The head stays clear on the entry side. The assumed motion supplies a geometric path. It does not demonstrate that passive contact will produce that motion.
* **Tightest transition.** Each raised flat runs 2.45 mm. At the edge of the opening the break between the Ø10 stud and Ø13 counterbore is about 1.724 mm. A flat can bridge it. Under the assumed centered bend, the estimated margin for the return shoulder crossing the internal edge is just 0.071 mm. The straight retaining face overlaps by 0.40 mm per side when centered, potentially 0.10 mm on one side when the body shifts. Any misalignment, sag or wear can consume these margins. The pin may also slide roughly 0.98 mm along its own axis between stops. Check for chatter.
* The saved brimless toolpath audit covers all 16 layers and 1967 extruding XY moves. It found separate outer walls on each side of the straight split on every layer, with no deposited centerline crossing that gap. There were no warnings, support moves or bridge moves. Layer 12 has an internal floating-shell feature on the solid side. Adhesion, actual bead spread and elastic recovery are unmeasured.
* The remaining 20 project members match the K5 archive byte for byte. The [prior screw and chassis proof](../roller-k5/fits.json) and [thread bounds](../roller-k5/flanks.json) are retained for unchanged geometry. Prior curved-clip travel results do not qualify this pin. Nominal width remains 296.60 mm. The outer pin faces at ±145.60 mm remain inside the rim. K5 allocations total 1.40 mm per side, for 299.40 mm overall. Reject measured width over 149.90 mm per side or 299.80 mm overall at either axial extreme or any rubbing.

Run `py -B design/roller-k6/verify6.py` and `py -B design/roller-k6/test_k6.py` from the repository root. The next unmeasured step is the three-piece bench test. No CAD jobs, print submissions or powered tests are required to review the files. Roller mechanical owns this isolated study under 16 MiB until superseded and unreferenced.
