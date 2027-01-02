# Mechanical design

**[K39 direct-drive housing transfer](roller-k39/README.md)** · [Short bearing check](roller-k39/seat/K39-Seat.3mf) · [Editable twin plate](roller-k39/plate/K39-Drive.3mf) · [K39 assembly](roller-k39/review/Roller-300-K39.limo). Use the matched K38 beam and two lids with the existing servos and bare wheels. Check both sides unpowered.

**[K38 integrated housing and skid](roller-k38/README.md)** · [Full K38 model](roller-k38/Roller-300-K38.limo) · [Short fit sample](roller-k38/coupon/Samples.limo). The [previous review](mechanical-review/README.md) records the original clearances. Keep the K35/K36 rig for comparison and leave the K37 tire parked.

**Full-diameter wheel · [K36 light-duty coupon](roller-k36/README.md)** · [Editable X2D project](roller-k36/plate/K36-Wheel-246.3mf) · [Native assembly, view 67](roller-k36/review/Roller-300-K36.limo). One bare Ø246 PETG wheel per plate. Fit one first, then repeat for the second drive. The internal TPU liners transfer.

**Twin housing · [K35 lightweight fit coupon](roller-k35/README.md)** · [Editable X2D project](roller-k35/plate/K35-Light.3mf) · [Native assembly, view 63](roller-k35/review/Roller-300-K35.limo). One lower and two lids reuse both Ø128 drives. The extra openings and 4% grid are for the unpowered coupon only.

**Original coupon · [K34 one-plate housing coupon](roller-k34/README.md)** · [Editable X2D project](roller-k34/plate/K34-Housings.3mf) · [Native assembly, view 59](roller-k34/review/Roller-300-K34.limo). Transfer the two drives and Ø128 wheels. Keep the original circular sections above the housing underside. No electronics mount.

**Housing reference · [K30 seam-down housing and parts](roller-k30/README.md)** · [Open K30](roller-k30/review/Roller-300-K30.limo) · [Record fit](roller-k30/fit.csv)

Replace the entire lower frame and both lids as a set. Views 53–58 show the K30 split, seating faces, locators, twin drives and relieved bearing pockets. Keep the continuous servos, real bearings and the [K28 free inserts](roller-k28/plates/K28-Inserts.3mf) with 0.05 mm relief on each internal drive face. The [previous K29 split](roller-k29/README.md) remains available for comparison.

**Battery and wall dock** · [K32 forward carrier and tilt review](roller-k32/README.md) · [Open K32 at view 65](roller-k32/review/Roller-300-K32.limo). Check actual balance before fixing the stand.

**Circular chassis study** · [K31 integration and clearance review](roller-k31/README.md) · [Open K31 full wheels](roller-k31/review/Roller-300-K31.limo). Keep K30 for the separate fit trial.

## Original K26 build

[Open K26 in Limo-CAD](roller-k26/review/Roller-300-K26.limo) · [Print and assemble](roller-k26/README.md) · [Measure both sides](roller-k26/fit.csv)

Use view **41** for the complete mechanism, **42** for bench clearance and **43** for wheel and pin access.

![Wheel and pin access](roller-k26/review/outward.png)

## One frame, two direct drives

The table lists the actual sources used by K26. Earlier revision folders remain in place because the current assembly reuses these parts. Each row gives the total for both sides.

| Part | Qty | Source | Print mesh |
| --- | ---: | --- | --- |
| Frame with both lower mounts | 1 | [K21](roller-k21/core/core.limo) | [Frame](roller-k21/core/frame.stl) |
| Combined bearing and servo lid | 2 | [K20](roller-k20/joint/joint.limo) | [Lid](roller-k20/joint/lid.stl) |
| Servo spline adapter | 2 | [DS12 adapter STEP](../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.step) | [Adapter](../work/DS12-6007-inline-2026-12-05/bench-r4/donor-servo-adapter.stl) |
| Servo cushion, TPU | 2 | [K14](roller-k14/input/input.limo) | [Free cushion](roller-k14/input/cushion.stl) |
| Threaded hub and journal | 2 | [K14](roller-k14/hub/hub.limo) | [Hub](roller-k14/hub/receiver.stl) |
| Inner race spacer, 21 mm | 2 | [K13](roller-k13/shaft/shaft.limo) | [Spacer](roller-k13/shaft/inner.stl) |
| Wheel liner, TPU | 2 | [K14](roller-k14/output/output.limo) | [Free liner](roller-k14/output/liner.stl) |
| Bare wheel, 128 mm | 2 | [K26](roller-k26/wheel/Bare-128.limo) | [Wheel](roller-k26/wheel/bare-128.stl) |
| Printed wheel nut | 2 | [K10](roller-k10/hub/hub.limo) | [Nut](roller-k10/hub/nut.stl) |
| Split locking pin | 2 | [K10](roller-k10/lock/lock.limo) | [Pin](roller-k10/lock/key.stl) |
| Pin release fork, shared tool | 1 | [K10](roller-k10/lock/lock.limo) | [Fork](roller-k10/lock/tool.stl) |

Use the [editable PETG plates](roller-k26/plates/Roller-K26-Prepare.3mf) and [TPU inserts](roller-k24/flex/K24-flex.3mf) for the checked orientations. The installed TPU shapes show compression. Print the free shapes in the table. The [bench guide](roller-k26/README.md) covers purchased hardware and service order.

## Related assemblies

| Study | Use |
| --- | --- |
| [K27](roller-k27/README.md) | Separate future drive comparison. No changes to the current servos. |
| [K23](roller-k23/README.md) | Full wheel, retaining ring and tire |
| [K22](roller-k22/README.md) | Battery carrier for the separate integration study |
| [S31](S31.md) and [DS10](../DS10-FIT-TRIAL.md) | Historical belt-drive chassis and one-drive fixture |

## Verify a change

From the repository root run `py -B tools/check_ci.py` for portable checks of current files and retained evidence. On the CAD workstation, run the commands below against the recorded Limo-CAD and Bambu Studio builds.

```powershell
py -B design/roller-k26/check26.py
py -B design/roller-k26/audit26.py
py -B design/roller-k28/check28.py
py -B design/roller-k28/audit28.py
py -B design/roller-k28/section28.py
py -B design/roller-k29/check29.py
py -B design/roller-k29/compare29.py
py -B design/roller-k29/audit29.py
py -B design/roller-k30/check30.py
py -B design/roller-k30/audit30.py
```

These read saved results. They do not replay CAD, reslice, send jobs or qualify physical fit. Save new studies separately so the older source files and their measurements stay paired.
