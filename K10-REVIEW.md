# Roller-300 · K10 direct drive

**Use [K14](design/roller-k14/README.md) for the 31 mm span 6907 trial.** Pair its new hub and cushion. [Inspect both inserts and the frame](design/roller-k14/review.html) and use the [fit card](design/roller-k14/PRINT.md). [K13](design/roller-k13/README.md) keeps the earlier 19 mm input socket. [K12](design/roller-k12/README.md) keeps the earlier 21 mm span. [K11](design/roller-k11/README.md) remains the 6007 alternative. Keep K10 for the disconnected bench check.

Open the [complete chassis and wheels](design/roller-k10/review/Roller-300-K10.limo) in Limo-CAD and select **01 Integrated Roller**. The root README and PLAN are preserved S31 belt-drive records.

[Browse eight native views](design/roller-k10-review/review.html) · [Read the fit review](design/roller-k10-review/README.md) · [Inspect the servo cutaway](design/roller-k10-review/detail/K10-adapter.limo) · [Check the parts](design/roller-k10/register.json)

The [current AMS set](design/roller-k10-ams/README.md) is a disconnected bench check. Use a copy of the [measurement sheet](design/roller-k10-review/measurements.csv) to record the cooled lock, liner and bearing stack. The clear rings are for assembly order only. Check the actual servo spline and support the hub during removal before advancing to an installed drive.

Run `py -B design/roller-k10-review/check.py` for the installed review, `py -B design/roller-k10/verify10.py` for the underlying design and `py -B audit.py plates` inside `design/roller-k10-ams` for the saved slices. The S31 gate has its own source bindings.
