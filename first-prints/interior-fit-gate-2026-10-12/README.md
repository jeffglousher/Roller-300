# Interior interface print gate

These six small parts are exact native crops of the saved S29 interfaces, not redesigned approximations. The [native geometry record](native-coupon-validation.json) binds the source CAD, crop operations, closed solids, export containment checks and bed placement. The [sliced PETG Bambu project](Roller-300-interior-fit-gate-PETG.3mf) is approximately **2.96 g / 20 min 12 s**. Its [manufacturing geometry](sliced-geometry-validation.json), [toolpath checks](toolpath-validation.json) and [retained settings](Roller-300-interior-fit-gate-PETG.settings-validation.json) are verified. The [portable native plate](Roller-300-interior-fit-gate-unsliced.3mf) remains the geometry source.

Run this gate before a full P08 cassette, guard or fixed-loom interface print. It does not delay the existing unpowered one-drive sequence: that article uses no interior holders or electronics. Keep its small receiving gate, carrier trial, larger fixture and selected wheel order.

Use PETG, the Bambu X2D, a 0.4 mm nozzle and 0.2 mm layers. C01–C03 are floor down, matching P08. C06 is top down, matching the saved guard print position. C04/C05 use local floor-down trials; their results do not qualify the support strategy for the full frame. Keep the native bed placements when preparing the Bambu project.

## What to inspect in the slicer

The default automatic-support P08 trial filled all eight functional nut cavities. Keep supports out of the nut cavity, mouth, keeper release slots and screw channel while preserving useful external support. Inspect the actual extrusion paths, not only the colored solid preview. Both 0.6 mm arms, their keeper tips, open release slots and the crown over each cavity must survive slicing. A support blocker must not remove the part's own paths.

The final project has four local blockers over C01/C02/C05/C06 functional regions and zero support extrusion. Both C01/C02 keeper tips retain eleven layers and each arm twenty-eight layers; C06's 0.6 mm lip retains twenty layers. The selected nut/screw/tie core boxes contain no part or support extrusion. Arc paths are sampled at no more than two-degree steps for these centerline checks; these counts do not qualify bead width, sag, insertion force or physical fit.

Check that C05's AF6 channel remains open and that C06's 0.6 mm keeper lip has a continuous printed root. Keep support accessible for removal. Do not insert the nuts or fit parts around trapped support.

## Receiving checks

1. **C01 Pi cell:** measure the received DIN934 M2.5 nut, then insert and deliberately release it through the side mouth. Start the top screw by hand; check the D2.9 channel, crown and retained nut with the screw removed. Inspect both thin arms after five gentle insertion/removal cycles. Record insertion/release force if a gauge is available. Invert the unloaded coupon for ten seconds and record whether the nut stays retained. Do not use screw torque to force a bad fit.
2. **C02 Pixracer cell:** repeat the C01 checks, then deliberately center the retained nut through its window. Check hand-started screw pickup at the received 30 or 30.5 mm pattern position. The represented corner moves diagonally by 0.25 mm in X and Y between those endpoint patterns. A single cell does not qualify the full board, accessories or four-hole registration.
3. **C03 cassette end mouth:** thread the actual tie through the rotated 8 x 3.5 mm A04 slot. Check head seating, deliberate tie removal and the 0.95 mm nominal edge rails. The reference T18R tail is 2.5 x 1 mm; actual ties and bundled routes remain unselected.
4. **C04 fixed loom mouth:** repeat tie threading and removal through the 3.5 x 8 mm B01 mouth. Check the 4.2 mm keeper depth and its cropped root. This is a local fit test, not a qualified installed power harness.
5. **C05/C06 guard pair:** load the received M3 nut into the fixed tab, offer the guard crop and start the candidate M3x10 screw through its D6.2 head seat. Check the nut channel, guard keeper, selected screw head, clearance and deliberate release. Support the small pair clear of the bench because the nominal screw tip extends below the fixed tab. Control the nut when releasing the guard; positive captivity is not yet claimed.

Record the printer/project hash, PETG type, measured nuts/screws/ties, cleanup needed, fit result and photographs in the project test record. No coupon has been printed, and no physical fit is recorded. Actual board screw lengths require the measured PCB/washer/grommet/head stack; the coupons do not release a board screw length or a complete holder assembly.

Cropping shortens adjacent structure. Passing these local tests does not establish whole-holder supports, installed reach, board pattern fit, cable routing or strength. Fix any failed local interface in canonical CAD, export it again through the installed application, and repeat the small gate before committing to the larger part.
