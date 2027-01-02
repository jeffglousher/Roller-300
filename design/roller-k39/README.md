# K39 · Continuous servo to bare wheel

[Open the twin drive in Limo-CAD](review/Roller-300-K39.limo) · [Editable twin plate](plate/K39-Drive.3mf) · [Short bearing check](seat/K39-Seat.3mf) · [Record results](fit.csv)

**Unpowered fit trial.** This is a housing replacement for two existing direct drives. Start at view **71** with matching bare Ø246 wheels. View **72** lifts both lids, **73** isolates the three housing pieces and **74** follows the motor to the lock. The earlier 70 views are retained for history and may show inactive parts. Use the [K38 beam](../roller-k38/parts/frame.limo) before its circular chassis features and two [K38 lids](../roller-k38/parts/lid.limo). Use all three together. No battery, skid, electronics mount, outer shell, traction band or additional drive hardware is required for this check.

![Twin drive with the two lids lifted off the shared beam](review/housing.png)

## Before spending a plate

1. Try each existing adapter on the real servo spline by hand. Check the center screw length, engagement and bottoming separately. Both smooth Ø5.90 references overlap the Ø5.70 pilots by 0.10 mm radially. The model cannot establish the fit of the teeth. **Never use the screw to draw the adapter on.** Stop on cracking, rocking or forced engagement.
2. Measure the case where it meets the bed and top clamp and check the ear and lead. Nominal opening is **20.16 wide × 40.50 high** with no spare height over the nominal case. An oversize case needs a local clearance change before printing the twin. Check the actual cooled opening again.
3. The revised Ø55 bearing groove has **0.04 mm nominal radial clearance**. If these exact seats have no physical fit result, start with [K39-Seat](seat/K39-Seat.3mf). This plate contains only the bed and cover cut from one K38 bearing station pair. It tests both bearings, the short lid locators and four screw positions. It omits the motor. Cool, fit empty, then try the actual hub, both bearings and spacer as below. Record where it binds before changing any dimension. Avoid scaling the whole housing.
4. If that fit has already passed, open [K39-Drive](plate/K39-Drive.3mf) in Bambu Studio with **Ctrl+O → Open as project**. Check Prepare, the actual PETG slot, 0.4 mm nozzle and textured plate. Slice again and check Preview. Keep the narrow 1.28 mm edge margin, saved placement and variable layers. Recheck placement if changing profiles or adding a brim.

## What to print and transfer

| Editable X2D project | Contents | Estimated PETG | Slicer time |
|---|---|---:|---:|
| [Seat](seat/K39-Seat.3mf) · [preview](seat/top.png) | One short bearing bed and cover | 37.44 g | 1 h 38 min 13 s |
| [Drive](plate/K39-Drive.3mf) · [preview](plate/top.png) | One seam-down beam, two roof-down lids, two flat pins | 160.73 g | 5 h 43 min 19 s |

Both use PETG Basic, one wall, 5% gyroid, five top and three bottom layers, by layer, no brim and no supports. The short parts stay separate from the twin build. All checks used temporary offline jobs. No print was sent.

| Reuse for both drives | Quantity | Check |
|---|---:|---|
| INJORA INJS035-360 with factory center screw | 2 sets | Each spline and case individually |
| Printed adapter, threaded hub, 21 mm inner spacer and nut | 2 of each | [K26 parts](../roller-k26/plates/01-Frame-and-drives.3mf) if a replacement is needed. Select only missing parts in Prepare and reslice. Leave the old housing out. |
| Real 6907-2RS, 35 × 55 × 10 mm | 4 | Two per side, 31 mm center spacing |
| TPU for AMS servo cushion and wheel liner | 2 of each | Keep sound pieces that seat without folds or lost motion. [K28 inserts](../roller-k28/plates/K28-Inserts.3mf) give 0.05 mm relief per internal face if still tight. |
| Matching bare wheels | 2 | Keep the [Ø128 pair](../roller-k26/plates/02-Bare-wheels.3mf) or [Ø246 wheels](../roller-k36/plate/K36-Wheel-246.3mf). The latter plate makes one. |
| M4 × 20 socket head, flat washer and plain nut | 12 sets | Six per lid. Ø9 × 0.8 washer and 7 across flats × 3.2 nut. Check actual head, tip and driver clearance. |
| Release fork | 1 | Keep the K26 fork. Use one fresh printed pin per disturbed lock. [Spare pin](../roller-k20/pin/K20-pin.3mf) |

## Assembly and removal

Keep the unit supported with both servos unplugged. Fit one side first and repeat on the second. Use the [fit sheet](fit.csv). Stop on the first failed check.

1. Check cooled rails, the servo bed bridge, nut slots and pad pockets for flare, bow and sag. A level empty lid should locate without screws. Rotate the opposite lid 180° about vertical. Check the four corners, both pads and the center opening. Swap lids to isolate a bad print. Never use screws to pull the seam shut.
2. With the servo removed, check each bearing on the printed journal. Slide on the inboard bearing, one spacer and outboard bearing, supporting only the inner rings on the shaft. Lower both into their grooves together. Hold each side nut until its washered screw engages. Close the four bearing stations evenly across diagonals. Check drag, seal clearance and outer-ring movement before and after closing. The two bearings and spacer nominally occupy 41.00 mm between 41.30 mm stops. Measure **0–0.30 mm** float without preload or rattle. Stop for shaving, binding, ring creep or damage. Open the lid before lifting out.
3. Try the small cushion in the hub and the large liner in the wheel separately, then test each peg. Keep the lead clear. Couple the supported servo and hub with both bearings and lower vertically. Close the lid straight, starting the four bearing screws before the two case screws. Check for case movement, crushing or a lifted seam. Confirm at least **0.15 mm** at the hub parking face throughout travel. Under gentle reversal check both ends of the coupling for at most **0.10 mm** axis error. Opposite limits of the two seats could project to about 0.15 mm at the coupling. Keep the servo shaft free of alignment loads.
4. Slide the bare wheel on axially with the socket toward the bearings. Hand-seat the printed nut. If the port does not align naturally, stop. Insert a fresh pin and check both catches recover. Do not back the nut off. Mark the nut, hub and wheel. Repeat on the opposite side and check the first again. Never force the gearbox through a turn. Check runout and free rotation with the servo decoupled.
5. Measure the widest rotating or fixed feature with both stacks outward through a full revolution. Nominal width is 295.80 mm. Reserving 0.30 mm outward per side gives 296.40 mm and leaves **3.60 mm combined** for other play, print variation, runout and measurement uncertainty. Count each contribution once. Aim for ≤299.80 mm and require ≤300 mm including uncertainty. Repeat after 24 hours.
6. Support the wheel, pinch the pin with the fork and leave 52 mm for withdrawal. Undo the nut, pull the wheel straight outward and catch the liner. Allow 70 mm of unobstructed pull. Catch the side nuts when undoing the screws. **Remove the lid before lifting the drive**. Leave the other drive in place and repeat on both sides. Replace any disturbed pins.

## Evidence and limits

- The [native reopen](review/reopen.json) preserved 54 features and 74 views with zero errors. The [static screen](review/scan.json) covered 666 pairs of 37 active bodies with 102 close intersections and 37 self controls. The only seated hits were the two spline references. The installed TPU volumes represent the mating condition. The free inserts, tooth shape, screw depth, print shrinkage, cable flex and clamp pressure need hands-on checks.
- The [transfer checks](review/transfer.json) ran 64 native operations including 23 positive controls. The beam material beyond the integrated lower is bounded by two strips at X 23–28, |Y| 31–45 and Z ≤116.2. The [motor and adapter envelopes](../roller-k38/review/drive.json) stay within |X| 14.4 there. The hub starts at |Y| 57.5. The [lid](../roller-k38/review/lidpath.json) stays above these strips and the [side nut routes](../roller-k38/review/access.json) lie outside that Y band. This preserves the centered K38 entry paths. The exact lid, motor, drive and hardware sources are matched in [check39.py](check39.py).
- A filled Ø246.2 outer envelope and Ø50 socket envelope bound straight axial travel and rotation of either wheel against the housing. Both wheel solids fit at zero and 70 mm pull. The upward envelope clears the open beam. Actual wheels at +14 mm hit a seated lid on both sides for both diameters. Preserve the blocked route. Centered Ø9 driver and Ø4 shank envelopes clear at the six repeated screw stations. See the [Ø246 fork and wheel checks](../roller-k36/service.json) and [Ø128 checks](../roller-k30/service.json). These checks exclude tilted entry, hand room, lead movement and pin bending.
- [Full plate audit](plate/audit.json) and [short plate audit](seat/audit.json) matched STL placements and saved slice geometry. The lower sections each have 26 bridge moves across the pocket roof, up to 6.97 mm. Lid crowns are closed through 3.44 mm and open at 3.56 mm. The 20.50 mm servo clamp step is retained. Both pin slots remain open through 16 layers. No slicer warnings or support paths. The longest interval between previous-layer crossings or endpoints over sparse infill was 27.16 mm. Check actual sag, especially at the 20.16 mm servo bed.
- Run `py -B design/roller-k39/check39.py` in the checkout for the retained checks. K39 retains the models, project files and evidence within 8 MiB until superseded and unreferenced. Keep the historical evidence intact.

**Physical fit remains unverified.** One-wall PETG may creep, crush or split around clamps and pin roots. Wheel strength, fatigue, shock loads, noise, guarding, balance and powered starting or stopping remain outside this trial. Keep it unloaded and unpowered. No rider or child-use release.
