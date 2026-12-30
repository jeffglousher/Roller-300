# Roller 300 · S05 fixed battery slot

[Rotate S04 and S05 together](review.html) · [Editable frame](Slot.limo) · [STEP](Slot.step) · [STL](Slot.stl) · [Full assembly](S05.limo) · [Installed](installed.png) · [Pack removal](remove.png) · [Dock](dock.png)

**Use S05 for the next inert fit review.** One fixed part supports the battery, chassis and controller arms. The case slides directly between two guides. No removable tray, gate, separate rail, insert or new fastener is required. The previous S04 and mechanical team's source files are unchanged.

## What remains and why

- **Two L-shaped sides** support 8 mm of the nominal case on each edge. Their 2.8 mm walls define a 51.4 mm slot. Two open 13 mm reliefs under the rails locate 10 × 0.8 mm strap loops. They wrap over the rails from outside. The previous threading slots, narrow outer strips and full-length outboard skids are gone.
- **A low front stop** sets insertion depth without covering the USB port. The rear tie keeps the sides linked and carries two short 10 × 14 mm dock faces. Neither crosses the charging end. The two crosspieces leave a 122 × 34 mm opening beneath the pack.
- **Four hollow posts** replace the two blocks. Each has a 16 mm outer diameter and a 10.4 mm driver bore below the washer seat. Two 0.20 mm bridge steps support the shoulder above each bore. The existing screws seat at Z71 and the post tops meet the frame at Z82.
- Keep the four M4 × 20 frame stations at X ±11, Y ±49 and four M4 × 16 arm stations at X ±11, Y ±34. Fit the controller arms first. The same [S04 service sequence](../stack-04/README.md) applies, except that the bands now wrap directly around the rails. There is no need to thread an end through a closed slot.

## Fit and print evidence

Coordinates in mm. X forward, Y left, Z up. The 147 × 50 × 44 A110B gauge occupies X −128 to +19, Y ±25, Z36 to 80. The dock stays at X −128. The lower frame envelope is 150 × 126 × 52. The STL uses assembly coordinates. The checked plate transform is translation (+181, +128, −30) without rotation. Keep the open driver bores on the bed and posts pointing up.

| Offline X2D estimate | Previous S04 | S05 |
|---|---:|---:|
| Filament including brim | 97.24 g | 61.57 g |
| Print time | 3 h 10 min | 2 h 06 min |
| CAD volume | 117.41 cm³ | 68.18 cm³ |
| Supports or slicer warnings | None | None |

[Slice report](slices.json) matches the [previous settings](../stack-04/slices.json). Bambu PETG Basic, 0.4 mm nozzle, 0.20 mm layers, four walls, 15% gyroid, 3 mm outer brim. This saves 35.67 g of filament (36.7%) and about 64 min. Solid volume falls by 41.9%. These are separate quantities. Actual print quality, service loads and strength are unverified.

The [standalone frame](frame.json) replays as one solid with 147 native features, no imported part, and a closed manifold mesh. The [assembly](assembly.json) reopens with 1,568 features, 11 views and [six captures](captures.json). All 352 body bounds match the S04 envelope within 0.002 mm. The arms, wheel datums, electronics, pack and cable coordinates were retained.

The [100 exact checks](clearance.json) on affected interfaces found no overlap above 0.00001 mm³, with bearing contacts allowed. [38 STEP gauges](gauges.json) include deliberate interference controls. Nominal lateral clearance is 0.7 mm per side. A 0.69 mm shift clears, 0.71 mm interferes. With the dock clear, lead removed and both straps open, the 170 mm straight removal sweep clears the frame by 2 mm and both arms by 3 mm. Both stop pads make full nominal contact. Advancing each 0.1 mm produces 14 mm³ of interference. The frame clears the charger body by 1.5 mm. The inherited USB release volume remains only 0.322 mm from the RUN lead.

## Before committing to hardware

1. Check the support-free washer steps, post bores, rail straightness, strap grooves and screw engagement on a sample. Check the new posts and rail roots for flex and twist under an inert 510 g surrogate. The open rails remove the former side bracing. Geometric checks cannot verify the strength of the print.
2. Keep both straps for the first trial. Mark the dummy, support it and inspect after tilt, forward starts and reverse stops with normal and relaxed webbing. Rearward restraint still depends on friction. Check seam and tail clearance, access to the actual controls and screen, USB boot release, and abrasion at the 0.6 mm nominal strap recess margin. Reject any migration. Do not use the USB lead or charger contacts for retention.
3. Measure the assembled resting angle and dock height before fixing the wall mount. The [balance sensitivity](balance.json) reuses the [S03 mass assumptions](../stack-03/metrics.json), solid centroids and estimates including brim. The new nominal free-hanging angle is 1.44° nose down versus 0.44° nose up. The estimated rear centre rises 4.22 mm relative to S04. The 25–45 g board sensitivity alone spans +0.65 to +5.82 mm relative to level. Keep the dock position adjustable until the real hardware is weighed. Verify both stop faces, actual contact compliance, vertical alignment and undocking force. Charging operation remains untested.

## Reproduce and continue

Run `python -B check.py` with the project Python and assertions enabled for read-only validation. For a fresh sibling build use `frame.py`, `slice05.py`, `integrate.py`, `gauges.py`, `pitch.py`, `capture.py`, `compare_mesh.py`, then `check.py --refresh-review`. Frame edits belong in the standalone model or generator. The assembly contains a fixed STEP instance and must be refreshed after edits. The interactive comparison quantizes the CAD mesh vertices to 0.005 mm for display. Dimensions come from native geometry.

Roller electronics owns this folder under 16 MiB until superseded and unreferenced. Offline toolpaths and temporary session files were removed. Mechanical coordination covers the unchanged bolt pattern and revised balance. No live device, shared runtime, printer, fabrication release or electronic design change is part of this revision.
