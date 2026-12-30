"""Print an isolated Limo CAD screen of the source STEP solids and planning gauges.

Run with py -B electronics/clearance.py. No desktop attach, model save or file export.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from native_box_audit import NativeBoxAudit
from validate_frame_adjustment import import_one
from validate_added_material_drive_sweep import exact_native_pair

REFIT = ROOT / "design/interior-refit-2026-10-10"
TRIAL = ROOT / "first-prints/interior-fit-gate-2026-10-12"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def run():
    validation = json.loads((REFIT / "validation-summary.json").read_bytes())
    params = json.loads((ROOT / "parameters.json").read_bytes())
    proof = json.loads((TRIAL / "native-coupon-validation.json").read_bytes())
    native = validation["checks"]["current_native_closed_solids"]
    layout = validation["checks"]["current_cassette_layout"]
    cassette = next(x for x in proof["source_solids"] if x["source_body"] == 505)
    check(proof["source_sha256"] == layout["native_query_source_sha256"], "S29 donor")
    check(validation["revision"] == params["revision"] == "S31", "S31 revision")
    check(digest(ROOT / validation["source"]) == validation["source_sha256"], "S31 changed")
    check(cassette["bytes"] == native["505"]["bytes"], "P08 export")
    sources = {"P08": (cassette["path"], cassette["sha256"]),
               "hood": (native["461"]["file"], native["461"]["sha256"])}
    pi = params["layout"]["pi_min"]
    pix = params["layout"]["pixracer_outline_xy"]
    check(pi == [-7, -57, 158.5] and pix == [-14, 22, 19, 55]
          and params["layout"]["pixracer_z"] == 158, "Board datums")
    # Filled gauges test a target, not a claimed location of a specific plug.
    gauges = {"Pi_25": [pi, [23, 8, 183.5]],
              "Pix_25": [[-14, 19, 158], [22, 55, 183]],
              "GPIO_exit": [[-15, -57, 175], [0, -35, 188.5]]}
    for ref in params["connected_packing_proposals"]["references"]:
        if ref["id"] in ("R_I2C4", "R_USB_DATA", "R_USB_PWR", "R_MUX"):
            gauges[ref["id"]] = ref["bounds_xyz_mm"]
    # Change only the inboard face of the bulky shell. The port stays fixed.
    # These alternatives must never be combined into a single fit claim.
    for name, x in (("power_lip", 22.75), ("power_neck", 24.0)):
        start, end = gauges["R_USB_PWR"]
        gauges[name] = [[x, *start[1:]], end]
    # Same port centre at Y=-3. Test width alone, then both constraints.
    gauges["power_slim"] = [[23, -7, 155], [49, 1, 162]]
    gauges["power_slim_neck"] = [[24, -7, 155], [49, 1, 162]]
    results = {"created_utc": datetime.now(timezone.utc).isoformat(),
               "source": validation["source_sha256"], "steps": sources,
               "exe_sha256": digest(DEFAULT_EXECUTABLE),
               "scope": "Independent static pairs only, S29 P08 donor and S31 hood, "
                        "world mm. Filled trial volumes. No installed fit or motion release.",
               "bounds_mm": gauges, "pairs": []}
    with NativeCadClient(timeout_seconds=120) as client:
        audit = NativeBoxAudit(client, {})
        ids = {}
        for label, (filename, expected) in sources.items():
            path = ROOT / filename
            check(digest(path) == expected, filename)
            ids[label] = import_one(client, path)
            check(digest(path) == expected, filename)
        audit.metrics()
        for label, (lo, hi) in gauges.items():
            size = [b-a for a, b in zip(lo, hi)]
            ids[label] = audit.primitive(label, lo, size)
        rows = audit.metrics()
        for label, (lo, hi) in gauges.items():
            row = rows[ids[label]]
            for key, expected in [("bbox_min", lo), ("bbox_max", hi)]:
                check(all(abs(a-b) < 1e-5 for a, b in zip(row[key], expected)), label)
        results["native_body_ids"] = ids
        results["source_bounds_mm"] = {label: [rows[ids[label]][k] for k in ("bbox_min","bbox_max")]
                                       for label in sources}
        pairs = [("hood", "P08")] + [("hood", k) for k in gauges]
        pairs += [("P08", k) for k in gauges if not k.endswith("_25")]
        pairs += [("R_USB_DATA", "R_USB_PWR"), ("R_USB_DATA", "power_slim_neck"),
                  ("GPIO_exit", "R_I2C4"),
                  ("Pi_25", "R_I2C4"), ("Pi_25", "Pix_25")]
        for left, right in pairs:
            pair = exact_native_pair(client, ids[left], ids[right])
            results["pairs"].append({"labels": [left, right], "native": pair})
    check(digest(ROOT / validation["source"]) == validation["source_sha256"], "Source changed")
    return results


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
