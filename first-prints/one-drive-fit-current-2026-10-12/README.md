# Current remaining one-drive fixture print

[Roller-300-one-drive-remaining-PETG.3mf](Roller-300-one-drive-remaining-PETG.3mf) is the sliced S30 four-part stage-three fit candidate: approximately **212.72 g / 6 h 15 min 9 s**, including supports. Use the Bambu X2D main 0.4 mm nozzle, Generic PETG, 0.2 mm layers, five walls, 15% gyroid and a 3 mm outer brim. The printer has received no submission.

Print this only after the original small receiving-fit and carrier-roof trials pass. Keep those projects and the selected open-face wheel unchanged. The older ten-part full-fit project is retained as an immutable baseline; its historical fixture lacks the S30 cap-travel reliefs and must not be selected for the current article.

This plate contains only the four remaining native parts:

- **373:** current one-drive fixture, including both S30 cap-travel reliefs.
- **9:** rigid output pulley.
- **383:** center bearing retainer.
- **378:** input outboard bearing retainer.

Reuse the passing stage-one parts **376, 377, 367, 10 and 301**, plus stage-two carrier **437**. Reprint a failed part or a part whose geometry has changed before assembly. This plate avoids printing those six parts twice. Keep the original four manufacturing placements; the geometry check compares every normal triangle corner to its exact source with a 0.0001 mm tolerance.

[Project validation](project-validation.json) binds the actual S30 CAD, verified 9,820-triangle native fixture export, retained parts, placements, slice settings, G-code MD5, estimates and preview images. [Placement source](placement-source-validation.json) retains the original fixture centering transform. [Sliced geometry](sliced-geometry-validation.json) verifies that the final Bambu project preserves all four normal meshes.

The [functional toolpath audit](functional-toolpath-validation.json) finds **zero support centerline paths** in both cap-travel reliefs, all three M4 nut-channel envelopes and the outer M4 side-loading port. The [bead-margin check](support-bead-margin-validation.json) also finds zero support paths against those nominal envelopes expanded by **0.25 mm plus each sampled arc's error bound**, without the original inset. This conservatively keeps an ideal 0.5 mm wide commanded support-bead envelope clear. Six slicer-only blockers leave the native geometry unchanged. The four M4 exclusions also cover the adjacent overhang that otherwise generates interface ends into the channels. Normal automatic supports remain elsewhere.

Remove exterior supports with the fixture empty, approaching through its open interior before installing bearings, nuts or shafts. Check each relief, nut-loading channel and bearing seat after cleanup. The first centerline audit samples I/J arcs at no more than two-degree steps and uses regions inset 0.1 mm from the nominal envelope. The stronger bead-margin check adds each chord's sag and rounded endpoint-radius error; the maximum measured support-arc allowance is 0.04890 mm. Actual bead shape, sag, printed dimensions and removal force remain physical receiving checks.

The native Bambu CLI [perspective](plate-preview.png) and [top](top-preview.png) previews were visually inspected. Full interactive layer-by-layer inspection of this final project remains open: the Windows helper rejected its own modal target and invalidated its refreshed window token. UI input stopped, the owned isolated review instance was closed, and the user's existing Bambu instance was preserved. The holder and six-coupon projects have separate completed GUI preview records.

The first article remains **unpowered, roof-open and one drive**, with no electronics holders, battery or covers required. Keep the shafts uncut and test cap adjustment over the documented travel range. No physical print, received-hardware fit or powered release has occurred. Record the actual PETG, project hash, cleaned channel/bearing dimensions and fit results before promoting a gate.
