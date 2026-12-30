"""Independent R05 Limo CAD trial of the KiCad assembly and S31 reference solids.

Run with a RollerPi STEP exported using KiCad's user origin 100x70mm and --no-dnp.
Only reads files. Writes the trial as JSON to standard output.
"""
import argparse
import json
import math
from pathlib import Path
import sys
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from clearance import (ROOT, NativeCadClient, DEFAULT_EXECUTABLE, NativeBoxAudit,
                       import_one, exact_native_pair, check, digest)


def trial(step):
    prior = json.loads((HERE.parent / "clearance.json").read_bytes())
    source = ROOT / "Roller-300.nbcad"
    parameters = json.loads((ROOT / "parameters.json").read_bytes())
    check(prior["source"] == digest(source), "S31 source")
    check(parameters["layout"]["pi_min"] == [-7,-57,158.5], "Pi support changed")
    posts = parameters["electronics_carrier"]["Pi_support_points_xy_mm"]
    check(posts[:2] == [[-3.5,-53.5],[-3.5,4.5]], "post drift")
    pcb = HERE / "RollerPi.kicad_pcb"
    q = math.sqrt(0.5)
    pose = dict(rotation=[0,0,q,q], pivot=dict(x=0,y=0,z=0),
                translation=dict(x=-7,y=-57,z=171.25), copy=False)
    # Independent assembly, connector and sightline gauges in world coordinates.
    # The filled plug volumes include the connector shells on purpose.
    bounds = {
        "pi_full_5p2": [[-7,-57,158.5],[23,8,163.7]],
        "nonheader_5p2": [[0,-57,158.5],[23,8,163.7]],
        "gpio_pcb": [[-7,-57,158.5],[0,8,160.1]],
        "pix_25": [[-14,19,158],[22,55,183]],
        "sh_a": [[-0.1,-47.87,172.85],[8.9,-37.87,190.85]],
        "sh_b": [[0.4,-29.72,172.85],[9.4,-19.72,190.85]],
        "gh": [[1,-11.36,172.85],[11,3.64,190.85]],
        "gh_taller": [[1,-11.36,172.85],[11,3.64,196.85]],
        "gh_plus_2": [[1,-11.36,174.85],[11,3.64,198.85]],
        # Package gauges at the measured KiCad footprint centres. The earlier
        # full plug envelopes start at the board surface. Also test leads
        # that remain within the sockets for the first 2 mm of height.
        "U5_power": [[9.84,-47.91,172.85],[12.96,-44.79,174.30]],
        "U6_accel": [[10.4,-23.5,172.85],[12.4,-21.5,173.65]],
        "U4_air": [[9.65,3.9,174.1],[11.65,5.9,181.1]],
        "sh_a_exit": [[-0.1,-47.87,174.85],[8.9,-37.87,190.85]],
        "sh_b_exit": [[0.4,-29.72,174.85],[9.4,-19.72,190.85]],
        # Nominal adjacent packages and deliberately over-wide negative control.
        "C2_body": [[4,-49.425,172.85],[6,-48.175,174.3]],
        "C3_body": [[4,-12.875,172.85],[6,-11.625,174.3]],
        "C4_body": [[4,-19.075,172.85],[6,-17.825,174.3]],
        "U3_leads": [[2.25,-37.65,172.85],[7.25,-30.35,174.15]],
        "R5_body": [[-0.4,-9.5,172.85],[0.4,-7.9,173.45]],
        "R6_body": [[-0.4,-5.8,172.85],[0.4,-4.2,173.45]],
        "R7_body": [[-0.75,-29.05,172.85],[0.05,-27.45,173.45]],
        "gh_wide": [[1,-11.86,172.85],[11,4.14,190.85]],
        "sensor": [[50,-13,139],[60,13,157]],
        "view": [[60,-3,147],[100,3,153]],
        "other_mounts": [[16,-57,158.5],[23,8,200]],
        "usb_data": prior["bounds_mm"]["R_USB_DATA"],
        "usb_power": prior["bounds_mm"]["R_USB_PWR"],
    }
    pairs = [("carrier", a) for a in ("hood","P08","pi_full_5p2","nonheader_5p2",
                                       "gpio_pcb","pix_25","usb_data",
                                       "usb_power","other_mounts","sensor")]
    pairs += [("hood", a) for a in ("sh_a","sh_b","gh","gh_taller","gh_plus_2","sensor","view")]
    pairs += [("sh_a","sh_b"),("sh_b","gh"),("sensor","P08")]
    pairs += [("U5_power", "sh_a"), ("U6_accel", "sh_b"), ("U4_air", "gh"),
              ("U5_power", "sh_a_exit"), ("U6_accel", "sh_b_exit"), ("U4_air", "hood")]
    pairs += [("C2_body","sh_a"), ("C3_body","gh"), ("C4_body","sh_b"),
              ("U3_leads","sh_a"), ("U3_leads","sh_b"),
              ("R5_body","gh"), ("R6_body","gh"),
              ("R7_body","sh_b"),
              ("U4_air","gh_wide"), ("C3_body","gh_wide")]
    info = dict(source=prior["source"], steps=prior["steps"], pcb=digest(pcb),
                step_sha256=digest(step), application=digest(DEFAULT_EXECUTABLE),
                utc=datetime.now(timezone.utc).isoformat(), pose=pose,
                bounds_mm=bounds, pairs=[],
                scope="R05 base PCB. B, C3, C4 and U6 gauges also test optional fit. KiCad STEP and fixed S31 references. "
                      "Alternative filled boxes are independent. No installed fit claim.")
    with NativeCadClient(timeout_seconds=180) as client:
        ids = {}
        for label,(path,sha) in prior["steps"].items():
            check(digest(ROOT / path) == sha, path)
            ids[label] = import_one(client, ROOT / path)
        audit = NativeBoxAudit(client, {})
        audit.metrics()
        for label,(lo,hi) in bounds.items():
            ids[label] = audit.primitive(label,lo,[round(y-x,4) for x,y in zip(lo,hi)])
        ids["carrier"] = import_one(client, step)
        client.call("solid_move_copy", {"body_ids":[ids["carrier"]], **pose})
        rows = audit.metrics()
        box = [rows[ids["carrier"]][key] for key in ("bbox_min","bbox_max")]
        info.update(ids=ids, assembly_display_bounds_mm=box)
        for label,(lo,hi) in {**bounds,"carrier":[[-7,-57,162.665],[14,8,177.165]]}.items():
            for key,target in [("bbox_min",lo),("bbox_max",hi)]:
                check(all(abs(x-y)<0.0001 for x,y in zip(rows[ids[label]][key],target)),
                      f"{label} {key} {rows[ids[label]][key]}")
        for a,b in pairs:
            item = exact_native_pair(client,ids[a],ids[b])
            info["pairs"].append(dict(labels=[a,b], native=item))
    for path,sha in ((source,info["source"]),(pcb,info["pcb"]),(step,info["step_sha256"])):
        check(digest(path) == sha,"source drift")
    return info


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("step",type=Path)
    print(json.dumps(trial(ap.parse_args().step),indent=2))
