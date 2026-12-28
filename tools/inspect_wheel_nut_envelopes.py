"""Inspect conservative received-nut envelopes in an owned native CAD scratch process.

No source file, final candidate, GUI session or printer is changed. Temporary
sharp hex prisms are inspection witnesses, not purchased-hardware CAD models.
"""
import hashlib
import json
import math
from pathlib import Path
import zipfile

from native_cad_client import NativeCadClient
from design_organic_wheel import PrototypeAuthor
from check_battery_corridors import occurrences, query

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/"design/indoor-wheel-2026-10-18/native/NIW4-organic-light-R2-prototype.limo"
EXPECTED = "c20011493f53593442baf6e1f1297625723314ef2d7b7c03fa76b984d3af2319"
OUT = ROOT/"design/wheel-mount-review-2026-10-18/native-nut-envelope-inspection-box-union.json"


def hex_prism(author, name, across_flats, low, high, x, z):
    # Intersection of three wide strips creates a true regular hexagon with
    # flats across5.5. Native box/move/combine avoids sketch endpoint snapping.
    first = None
    for i, angle in enumerate((0, math.pi/3, -math.pi/3)):
        strip = author.box(name+f" strip{i}", [-10, low, 123-across_flats/2], [20, high-low, across_flats], angle)
        if first is None:
            first = strip
        else:
            author.combine(first, strip, "intersect")
    author.move(first, [x, 0, z-123])
    return first


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(record):
    data = (json.dumps(record, indent=2)+"\n").encode()
    if len(data) >= 256*1024:
        raise ValueError("Inspection record budget exceeded")
    OUT.write_bytes(data)


def validate_pair(row, boxes):
    p = row["pair"]
    for field in ("minimum_clearance_mm", "overlap_volume_mm3"):
        if not math.isfinite(p[field]) or p[field] < 0:
            raise ValueError("Invalid native distance/volume")
    if abs(math.dist(p["closest_point_a"], p["closest_point_b"])-p["minimum_clearance_mm"]) > .0001:
        raise ValueError("Native witness distance mismatch")
    for suffix in ("a", "b"):
        point, box = p["closest_point_"+suffix], boxes[p["body_"+suffix]]
        if not all(math.isfinite(v) and box["bbox_min"][i]-.2 <= v <= box["bbox_max"][i]+.2 for i, v in enumerate(point)):
            raise ValueError("Native witness point outside matching body")


def main():
    if OUT.exists():
        raise ValueError("Refusing to overwrite a native inspection run")
    if sha(SOURCE) != EXPECTED:
        raise ValueError("R2 source changed")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SOURCE) as archive:
        text = archive.read("model.json").decode()
    record = {"owner": "Roller-300", "run_complete": False, "physical_fit_qualified": False,
        "source": str(SOURCE.relative_to(ROOT)), "source_sha256": EXPECTED,
        "inspection_helper": str(Path(__file__).relative_to(ROOT)), "inspection_helper_sha256": sha(Path(__file__)),
        "record_budget_bytes": 256*1024,
        "method": "Exact native pairs against temporary sharp regular hex prisms AF5.5 and height2.4 representing a conservative DIN934 M3 outer envelope. No threads/chamfers; positive overlap is an envelope finding, not proof every actual chamfered nut fails. Full same-orientation straight insertion sweep uses one longer prism.",
        "hardware_dimension_source": "https://eshop.wuerth.de/Sechskantmutter-DIN-934-Stahl-I6I-I8I-blank-MU-6KT-DIN934-I6I-SW55-M3/03103.sku/de/DE/EUR/",
        "release_condition": "Retain inspection evidence while source interfaces are reviewed or physically qualified",
        "gui_touched": False, "source_saved_or_modified": False, "rows": []}
    write(record)
    definitions = []
    for i in range(6):
        angle = i*math.pi/3
        definitions.append({"role": "flange-nut", "index": i+1, "source_pocket_sketch_feature_id": 71+12*i,
            "target_body_id": 1, "x": 115*math.cos(angle), "z": 123-115*math.sin(angle),
            "final_Y_interval_mm": [141.1, 143.5], "insertion_sweep_Y_interval_mm": [130, 143.5]})
    for i in range(3):
        angle = (i+.5)*2*math.pi/3
        definitions.append({"role": "fixed-end-cap-tie-nut", "index": i+1, "source_pocket_sketch_feature_id": 421+4*i,
            "target_body_id": 71, "x": 9.25*math.cos(angle), "z": 123-9.25*math.sin(angle),
            "final_Y_interval_mm": [145.3, 147.7], "insertion_sweep_Y_interval_mm": [145.3, 155]})
    for i in range(3):
        angle = i*2*math.pi/3
        definitions.append({"role": "R2-bearing-cap-nut-control", "index": i+1,
            "target_body_id": 1, "x": 25*math.cos(angle), "z": 123-25*math.sin(angle),
            "final_Y_interval_mm": [133.45, 135.85]})
    with NativeCadClient(timeout_seconds=180) as client:
        record["owned_native_process_id"] = client._process.pid
        record["native_executable_sha256"] = sha(Path(client._process.args[0]))
        loaded = client.call("cad_load_project_model", {"model_json": text})
        if loaded["scene"]["errors"]:
            raise ValueError("Source native replay errors")
        record["source_native_feature_count"] = len(loaded["document"]["features"])
        author = PrototypeAuthor(client)
        author.ids = {body["id"] for body in author.bodies()}
        for definition in definitions:
            for mode, key in (("loaded", "final_Y_interval_mm"), ("straight-insertion-sweep", "insertion_sweep_Y_interval_mm")):
                if key not in definition:
                    continue
                low, high = definition[key]
                witness = hex_prism(author, f"AUDIT ONLY {definition['role']} {definition['index']} {mode}", 5.5, low, high, definition["x"], definition["z"])
                boxes = {body["id"]: body for body in author.bodies()}
                by = {body["body_id"]: body for body in occurrences(client, {definition["target_body_id"], witness})}
                native = query(client, by[definition["target_body_id"]], by[witness])
                validate_pair(native, boxes)
                p = native["pair"]
                record["rows"].append({"definition": definition, "mode": mode, "witness_body_id": witness,
                    "witness_body_metrics": boxes[witness], "target_body_metrics": boxes[definition["target_body_id"]],
                    "native_query": native, "sharp_envelope_clear": not p["interfering"] and p["overlap_volume_mm3"] == 0})
                write(record)
                print(json.dumps({"role": definition["role"], "index": definition["index"], "mode": mode,
                    "overlap_volume_mm3": p["overlap_volume_mm3"], "clearance_mm": p["minimum_clearance_mm"]}), flush=True)
        snapshot = json.loads(client.call("cad_project_model", {})["value"])
        original = json.loads(text)
        history = original["document"]["history"]["features"]
        record["source_native_history_prefix_preserved"] = snapshot["document"]["history"]["features"][:len(history)] == history
        record["temporary_witness_history"] = snapshot["document"]["history"]["features"][len(history):]
        record["native_final_error_count"] = client.call("cad_compare_solids", {})["error_count"]
    record["source_saved_file_sha256_after"] = sha(SOURCE)
    record["source_saved_file_unchanged"] = record["source_saved_file_sha256_after"] == EXPECTED
    record["run_complete"] = True
    record["envelope_findings"] = [{"role": r["definition"]["role"], "index": r["definition"]["index"],
        "mode": r["mode"], "source_pocket_sketch_feature_id": r["definition"].get("source_pocket_sketch_feature_id"),
        "overlap_volume_mm3": r["native_query"]["pair"]["overlap_volume_mm3"]} for r in record["rows"] if not r["sharp_envelope_clear"]]
    write(record)
    print(json.dumps({"complete": True, "native_pairs": len(record["rows"]), "envelope_findings": record["envelope_findings"]}), flush=True)


if __name__ == "__main__":
    main()
