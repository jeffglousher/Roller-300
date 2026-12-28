"""Localize a proposed flange-nut insertion path in an owned scratch CAD process."""
import json
from pathlib import Path
import zipfile

from inspect_wheel_nut_envelopes import (ROOT, SOURCE, EXPECTED, sha, hex_prism,
    validate_pair, NativeCadClient, PrototypeAuthor, occurrences, query)

OUT = ROOT/"design/wheel-mount-review-2026-10-18/native-flange-entry-inspection.json"


def main():
    if OUT.exists() or sha(SOURCE) != EXPECTED:
        raise ValueError("Inspection exists or source changed")
    with zipfile.ZipFile(SOURCE) as z:
        text = z.read("model.json").decode()
    record = {"run_complete": False, "owner": "Roller-300", "source": str(SOURCE.relative_to(ROOT)),
        "source_sha256": EXPECTED, "helper_sha256": sha(Path(__file__)), "gui_touched": False,
        "physical_fit_qualified": False,
        "source_opening": "Original flange cell1 is cutY139.7..143.5; authored inboard entry; outboard floor143.5.",
        "prior_attempt": "First scratch run stopped on copy request missing required pivot; no source save or inspection output. Corrected request supplies explicit identity pivot.",
        "scope": "Regular cell1 only. Localize the long straight-Y sharp-nut sweep overlap, not prove every possible insertion path.",
        "rows": []}
    with NativeCadClient(timeout_seconds=180) as c:
        record["owned_process_id"] = c._process.pid
        r = c.call("cad_load_project_model", {"model_json": text})
        if r["scene"]["errors"]:
            raise ValueError("Source replay error")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        for name, low, high in [("long chosen approach", 130, 143.5),
                                ("immediate inboard approach", 137.3, 143.5),
                                ("inside pocket from mouth", 139.7, 143.5)]:
            nut = hex_prism(a, name, 5.5, low, high, 115, 123)
            boxes = {b["id"]: b for b in a.bodies()}
            by = {b["body_id"]: b for b in occurrences(c, {1, nut})}
            native = query(c, by[1], by[nut])
            validate_pair(native, boxes)
            row = {"name": name, "swept_Y_mm": [low, high], "native_query": native,
                   "witness_body_metrics": boxes[nut], "source_body_metrics": boxes[1]}
            if native["pair"]["overlap_volume_mm3"] > 0:
                c.call("solid_move_copy", {"body_ids": [1], "translation": {"x": 0, "y": 0, "z": 0},
                                           "pivot": {"x": 0, "y": 0, "z": 123}, "copy": True})
                copy = a.added()
                a.combine(copy, nut, "intersect", keep=True)
                row["intersection_body_id"] = copy
                row["intersection_native_body_metrics"] = {b["id"]: b for b in a.bodies()}[copy]
            record["rows"].append(row)
            OUT.write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
            print(json.dumps({"name": name, "volume": native["pair"]["overlap_volume_mm3"],
                              "intersection": row.get("intersection_native_body_metrics")}), flush=True)
        original = json.loads(text)
        model = json.loads(c.call("cad_project_model", {})["value"])
        history = original["document"]["history"]["features"]
        record["source_native_history_prefix_preserved"] = model["document"]["history"]["features"][:len(history)] == history
        record["temporary_witness_history"] = model["document"]["history"]["features"][len(history):]
        record["native_final_error_count"] = c.call("cad_compare_solids", {})["error_count"]
    record["source_bytewise_unchanged"] = sha(SOURCE) == EXPECTED
    record["run_complete"] = True
    data = (json.dumps(record, indent=2)+"\n").encode()
    if len(data) > 128*1024:
        raise ValueError("Bounded record exceeded")
    OUT.write_bytes(data)
    print(json.dumps({"complete": True, "output_bytes": len(data)}), flush=True)


if __name__ == "__main__":
    main()
