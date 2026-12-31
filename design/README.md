# Mechanical design

**Next fit check · [K29 matched housing](roller-k29/README.md)** · [Open K29](roller-k29/review/Roller-300-K29.limo) · [Record fit](roller-k28/fit.csv)

Keep the existing continuous servos. The K29 project combines the grooved K28 frame and two K29 lids. Both halves have corresponding bearing seats. Use the K28 free inserts for the 0.05 mm trial change on each internal drive face. Views 49–52 show the updated mechanism.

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
```

These read saved results. They do not replay CAD, reslice, send jobs or qualify physical fit. Save new studies separately so the older source files and their measurements stay paired.
