# Roller-300

**[K39 servo-to-wheel fit trial](design/roller-k39/README.md)** · [Short 6907 check](design/roller-k39/seat/K39-Seat.3mf) · [Twin housing and two pins](design/roller-k39/plate/K39-Drive.3mf) · [Native assembly, view 71](design/roller-k39/review/Roller-300-K39.limo). Reuse a matched pair of bare wheels. Unpowered fit only.

**[K38 mechanical revision](design/roller-k38/README.md)** · [Complete assembly, view 77](design/roller-k38/Roller-300-K38.limo) · [Bench checks](design/roller-k38/fit.csv). Keep the full chassis study separate from the drive trial.

[Full chassis and carrier, K32 view 70](design/roller-k32/review/Roller-300-K32.limo) · [Bare trial, K36 view 67](design/roller-k36/review/Roller-300-K36.limo) · [K30 drive dimensions](design/roller-k30/README.md)

[Open K30 in Limo-CAD](design/roller-k30/review/Roller-300-K30.limo) · [Inspect the split](design/roller-k30/review/seam.png) · [Record both sides](design/roller-k30/fit.csv)

![Matched K30 housing with the bearing stack lifted](design/roller-k30/review/split.png)

## Original K26 bench build

Two continuous servos drive the wheels directly. Each printed hub runs on two 6907 bearings. The bare 128 mm wheels let the mechanism rest on the bench while you check fit and service access.

[Open K26](design/roller-k26/review/Roller-300-K26.limo) · [Parts and CAD](design/README.md) · [Assembly order](design/roller-k26/README.md) · [Fit sheet](design/roller-k26/fit.csv)

![The one-piece frame and both drives on bare test wheels](design/roller-k26/review/pair.png)

## Original K26 print set

In Bambu Studio, use **File → Open Project** on the editable 3MF. Files ending in `.gcode.3mf` open in Preview.

| Project | Contents | Slicer estimate |
| --- | --- | --- |
| [TPU for AMS](design/roller-k24/flex/K24-flex.3mf) | Two servo cushions and two wheel liners | 6.22 g · 33 min |
| [PETG, both plates](design/roller-k26/plates/Roller-K26-Prepare.3mf) | Frame and drives on plate 1, two bare wheels on plate 2 | 232.95 g · 8 h 32 min |

The X2D reported the TPU run finished on 30 December 2026. Both inserts worked and felt equally tight by hand. K28 adds a small allowance to the inside flats. The [bench guide](design/roller-k26/README.md) lists hardware, print settings and the latest recorded trial status.

**Keep both servos disconnected and the assembly unloaded.** The one-wall PETG parts are fit samples. Check the actual spline, bearing play, pin release and 300 mm width limit before considering powered work.

## Other work

- [Full-size wheel study](design/roller-k23/README.md) covers the 246 mm wheel with a replaceable tread.
- [Electronics integration](electronics/installed-s05/README.md) is developed separately. The bench chassis omits the battery and electronics.
- [S31 belt-drive reference](S31.md) covers the older root CAD, plan, workbook and first prints. See the K30 guide for replacement parts.

Run `py -B tools/check_ci.py` for portable checks. The [design index](design/README.md) lists the detailed native and slicer checks. No hardware or source license has been assigned. Third-party materials retain their own terms.
