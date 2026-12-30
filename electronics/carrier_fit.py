"""Isolated Limo CAD volume checks. No attach, save, export or assembly edits."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
from clearance import (ROOT, NativeCadClient, DEFAULT_EXECUTABLE, NativeBoxAudit,
                       import_one, exact_native_pair, check, digest)


def run(module_step=None):
    prior = json.loads((ROOT / "electronics/clearance.json").read_bytes())
    mount = json.loads((ROOT / "parameters.json").read_bytes())["electronics_carrier"]
    positioning = ROOT / "design/positioning-allowance-review.json"
    study = json.loads(positioning.read_bytes())
    target = next(t for t in study["trials"] if t["id"] == "FRONT_DISTRIBUTOR_ALLOWANCE")
    source = ROOT / "Roller-300.nbcad"
    check(digest(source) == prior["source"] == study["source_sha256"], "S31 changed")
    check(target["origin_mm"] == [23, -15, 169] and target["size_mm"] == [25, 30, 9],
          "Front datum changed")
    check(mount["Pi_support_points_xy_mm"] == [[-3.5,-53.5],[-3.5,4.5],[19.5,-53.5],[19.5,4.5]]
          and mount["Pi_mount_z_mm"] == 158.5, "P08 mount changed")
    boxes = {
        "carrier": [[-7,-57,158.5], [23,8,160.1]],
        "module": [[-8,-44,160.1], [19,-20,184]],
        "camera_high": [[-8,-44,160.1], [19,-20,194.1]],
        "drive_plugs": [[-5,-16,160.1], [18,0,188.5]],
        "tails_3mm": [[-4,-44,155.5], [19,-6,158.5]],
        "front_budget": [[23,-15,169], [48,15,178]],
        "front_body": [[25,-13,171], [46,13,176]],
        "carrier_lift": [[-7,-57,158.5], [23,8,240.5]],
        "front_mate_inboard": [[18,-13,170], [25,1,177]],
        "front_mate_side": [[26,-23,170], [40,-13,177]],
        "pix_stack": [[-14,19,158], [22,55,183]],
    }
    # Individual opposed pairs, never combine alternative boxes in an assembly.
    pairs = [("hood", n) for n in boxes if n != "carrier_lift"]
    pairs += [("P08", n) for n in ("carrier", "tails_3mm", "front_body", "front_mate_side")]
    pairs += [("carrier_lift", n) for n in ("front_budget", "front_body", "front_mate_inboard",
                                            "front_mate_side", "pix_stack")]
    pairs += [("drive_plugs", "front_body"), ("drive_plugs", "front_mate_inboard"),
              ("module", "front_mate_side"), ("module", "drive_plugs")]
    if module_step:
        pairs += [(label, "sense") for label in ("hood", "P08", "drive_plugs", "front_mate_side")]
    results = dict(utc=datetime.now(timezone.utc).isoformat(), source=prior["source"],
                   step_sources=prior["steps"], positioning_sha256=digest(positioning),
                   application=digest(DEFAULT_EXECUTABLE), bounds_mm=boxes, pairs=[],
                   scope="Unselected envelopes in world mm. Individual native pairs only. "
                         "No complete installed or powered release.")
    with NativeCadClient(timeout_seconds=120) as client:
        ids = {}
        for label, (name, sha) in prior["steps"].items():
            check(digest(ROOT / name) == sha, name)
            ids[label] = import_one(client, ROOT / name)
        if module_step:
            sha = digest(module_step)
            check(sha == "a50dd280ba3c1bc97d0c53add8ae6d08bc5400e1846476801501f8799adbdc8f",
                  "Different module STEP")
            ids["sense"] = import_one(client, module_step)
            q = 0.5**0.5
            pose = dict(rotation=[0,0,q,q], pivot=dict(x=0,y=0,z=0),
                        translation=dict(x=6,y=-32,z=160.1), copy=False)
            client.call("solid_move_copy", {"body_ids":[ids["sense"]], **pose})
            results["sense"] = dict(file=module_step.name, sha256=sha, pose=pose)
            check(sha == digest(module_step), "STEP changed")
        audit = NativeBoxAudit(client, {})
        audit.metrics()
        for label, (lo, hi) in boxes.items():
            try:
                ids[label] = audit.primitive(label, lo, [round(b-a, 4) for a,b in zip(lo,hi)])
            except RuntimeError as error:
                raise RuntimeError(label) from error
        metrics = audit.metrics()
        if module_step:
            actual = [metrics[ids["sense"]][k] for k in ("bbox_min", "bbox_max")]
            results["sense"]["display_bounds_mm"] = actual
            check(all(a-1e-5 <= b < c <= d+1e-5 for a,b,c,d in
                      zip(boxes["module"][0], *actual, boxes["module"][1])), "Module outside gauge")
        for label, (lo,hi) in boxes.items():
            for k, xyz in (("bbox_min", lo), ("bbox_max", hi)):
                check(all(abs(a-b)<1e-5 for a,b in zip(metrics[ids[label]][k], xyz)), label)
        results["native_ids"] = ids
        for left,right in pairs:
            pair = exact_native_pair(client, ids[left], ids[right])
            results["pairs"].append(dict(labels=[left,right], native=pair))
    check(digest(source) == prior["source"], "Source changed during check")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--module", type=Path, help="Original Seeed Sense STEP (read only)")
    print(json.dumps(run(parser.parse_args().module), indent=2))
