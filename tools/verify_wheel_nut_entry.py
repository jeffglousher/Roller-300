"""Continuous, native sharp-nut entry envelopes against a pinned final rotor.

Only an owned scratch process is changed. No source save, GUI or printer action.
"""
import argparse
import json
import math
from pathlib import Path
import zipfile

from inspect_wheel_nut_envelopes import (ROOT, sha, hex_prism, validate_pair,
    NativeCadClient, PrototypeAuthor, occurrences, query)

TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
          "fillets", "chamfers", "holes", "datum_planes", "body_features")


def radial_sweep(a, name, index):
    # Minkowski sum of a regular hexagon and a radial line segment of length5.
    # Each sloping pair of support planes expands by abs(n dot segment).
    first = None
    for j, angle in enumerate((0, math.pi/3, -math.pi/3)):
        width = 5.5 + 5*abs(math.sin(angle))
        strip = a.box(name+f" support strip{j}", [-20, 137.1, 123-width/2], [40, 2.4, width], angle)
        if first is None:
            first = strip
        else:
            a.combine(first, strip, "intersect")
    angle = index*math.pi/3
    if angle:
        a.move(first, [0, 0, 0], angle)
    a.move(first, [112.5*math.cos(angle), 0, -112.5*math.sin(angle)])
    return first


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--record", type=Path, required=True)
    args = parser.parse_args()
    source, output = args.source.resolve(), args.record.resolve()
    if not source.is_relative_to(ROOT) or not output.is_relative_to(ROOT/"design/wheel-mount-review-2026-10-18"):
        raise ValueError("Paths outside owned scope")
    if output.exists() or sha(source) != args.sha256:
        raise ValueError("Existing record or source mismatch")
    with zipfile.ZipFile(source) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    if original["document"]["history"]["rollback_index"] != len(original["document"]["history"]["features"]):
        raise ValueError("Source native history is rolled back")
    record = {"schema": "roller300.continuous-nut-entry.v1", "owner": "Roller-300",
        "source": source.relative_to(ROOT).as_posix(), "source_sha256": args.sha256,
        "helper": Path(__file__).relative_to(ROOT).as_posix(), "helper_sha256": sha(Path(__file__)),
        "shared_helpers": [{"path": "tools/"+name, "sha256": sha(ROOT/"tools"/name)} for name in
            ("inspect_wheel_nut_envelopes.py", "design_indoor_wheel.py", "design_organic_wheel.py", "native_cad_client.py", "check_battery_corridors.py")],
        "run_complete": False, "gui_touched": False, "source_saved": False,
        "record_budget_bytes": 512*1024,
        "scope": "Bench insertion into final rotor1; no installed-chassis tool-access claim.",
        "additional_scope": "Three seated fixed-end-cap71 plain M3 nut envelopes after targeted cell2/3 repairs.",
        "hardware": {"standard": "M3 DIN934", "AF_mm": 5.5, "height_mm": 2.4,
            "model": "Conservative full sharp regular hex outer envelope; no thread/chamfer geometry.",
            "dimension_source": "https://eshop.wuerth.de/Sechskantmutter-DIN-934-Stahl-I6I-I8I-blank-MU-6KT-DIN934-I6I-SW55-M3/03103.sku/de/DE/EUR/"},
        "continuous_path": {"nut_global_hex_orientation": "Vertices0/60/120/180/240/300degrees; unchanged under60degree rotations.",
            "A": "At centerR110, advance from nutY100..102.4 to137.1..139.5; covered by oneY100..139.5 hex prism.",
            "B": "AtY137.1..139.5, translate centerR110→115 radially outward; exact Minkowski hex+5mm segment via3support strips.",
            "C": "At centerR115, advance nutY137.1..139.5 to loaded141.1..143.5; covered by oneY137.1..143.5 hex prism.",
            "junctions": "A ends at B start pose; B ends at C start pose. Entire swept material, not endpoint samples, is queried.",
            "radial_strip_derivation": "For line segment centered at origin with lengthL5 alongX, each original hex support slab of full widthAF5.5 gainsL*abs(sin(theta)); theta0,+60,-60. Slabs are longer than the bounded hull. Translate midpoint toR112.5 and rotate by cell anglei*60."},
        "rows": [], "physical_fit_qualified": False, "release": "HOLD pending printed and received-hardware assembly"}
    def save():
        data = (json.dumps(record, indent=2)+"\n").encode()
        if len(data) > record["record_budget_bytes"]:
            raise ValueError("Record budget exceeded")
        study_bytes = sum(p.stat().st_size for p in output.parent.rglob("*") if p.is_file() and p != output)
        if study_bytes+len(data) > 32*1024*1024:
            raise ValueError("32MiB study budget exceeded")
        output.write_bytes(data)
    save()
    with NativeCadClient(timeout_seconds=180) as c:
        record["owned_native_process_id"] = c._process.pid
        record["native_executable_sha256"] = sha(Path(c._process.args[0]))
        loaded = c.call("cad_load_project_model", {"model_json": text})
        if loaded["scene"]["errors"]:
            raise ValueError("Native source replay failed")
        a = PrototypeAuthor(c)
        a.ids = {b["id"] for b in a.bodies()}
        source_body_ids = set(a.ids)
        record["source_active_body_ids"] = sorted(source_body_ids)
        for i in range(6):
            angle = i*math.pi/3
            poses = (("A", 110, 100, 139.5), ("B", None, None, None), ("C", 115, 137.1, 143.5))
            for leg, radius, low, high in poses:
                if leg == "B":
                    witness = radial_sweep(a, f"AUDIT cell{i+1} radial sweep", i)
                else:
                    witness = hex_prism(a, f"AUDIT cell{i+1} {leg}", 5.5, low, high,
                                        radius*math.cos(angle), 123-radius*math.sin(angle))
                boxes = {b["id"]: b for b in a.bodies()}
                radii = (110, 115) if leg == "B" else (radius, radius)
                y_range = (137.1, 139.5) if leg == "B" else (low, high)
                # Independent extrema of the endpoint hexagons, whose convex
                # hull is the exact translated sweep. This catches a wrong
                # native strip rotation, sign, midpoint or filament-axis pose.
                xs = [r*math.cos(angle)+5.5/math.sqrt(3)*math.cos(j*math.pi/3)
                      for r in radii for j in range(6)]
                zs = [123-r*math.sin(angle)+5.5/math.sqrt(3)*math.sin(j*math.pi/3)
                      for r in radii for j in range(6)]
                expected_min = [min(xs), y_range[0], min(zs)]
                expected_max = [max(xs), y_range[1], max(zs)]
                if any(abs(v-w) > .002 for key, values in (("bbox_min", expected_min), ("bbox_max", expected_max))
                       for v, w in zip(boxes[witness][key], values)):
                    raise ValueError("Actual native sweep extrema differ from independent path hull")
                by = {b["body_id"]: b for b in occurrences(c, {1, witness})}
                native = query(c, by[1], by[witness])
                validate_pair(native, boxes)
                pair = native["pair"]
                record["rows"].append({"role": "flange-entry", "cell": i+1, "leg": leg, "witness_body_id": witness,
                    "witness_native_metrics": boxes[witness], "independent_path_hull_bbox_min_mm": expected_min,
                    "independent_path_hull_bbox_max_mm": expected_max, "native_hull_extrema_tolerance_mm": .002,
                    "rotor_native_metrics": boxes[1],
                    "native_query": native, "entire_sweep_no_penetration": not pair["interfering"] and pair["overlap_volume_mm3"] == 0})
                save()
                print(json.dumps({"cell": i+1, "leg": leg, "overlap_mm3": pair["overlap_volume_mm3"]}), flush=True)
        for i in range(3):
            angle = (i+.5)*2*math.pi/3
            x, z = 9.25*math.cos(angle), 123-9.25*math.sin(angle)
            witness = hex_prism(a, f"AUDIT cap71 seated nut{i+1}", 5.5, 145.3, 147.7, x, z)
            boxes = {b["id"]: b for b in a.bodies()}
            by = {b["body_id"]: b for b in occurrences(c, {71, witness})}
            native = query(c, by[71], by[witness])
            validate_pair(native, boxes)
            pair = native["pair"]
            record["rows"].append({"role": "fixed-cap-seated-nut", "cell": i+1, "target_body_id": 71,
                "witness_body_id": witness, "witness_native_metrics": boxes[witness], "target_native_metrics": boxes[71],
                "native_query": native, "entire_envelope_no_penetration": not pair["interfering"] and pair["overlap_volume_mm3"] == 0})
            save()
            print(json.dumps({"role": "fixed-cap-seated-nut", "cell": i+1, "overlap_mm3": pair["overlap_volume_mm3"]}), flush=True)
        model = json.loads(c.call("cad_project_model", {})["value"])
        history = original["document"]["history"]["features"]
        record["source_geometry_prefix_preserved"] = all(model[k][:len(original[k])] == original[k] for k in TABLES)
        record["source_history_prefix_preserved"] = model["document"]["history"]["features"][:len(history)] == history
        record["temporary_geometry_suffix"] = {k: model[k][len(original[k]):] for k in TABLES if len(model[k]) > len(original[k])}
        record["temporary_history_suffix"] = model["document"]["history"]["features"][len(history):]
        additions = model["body_features"][len(original["body_features"]):]
        record["temporary_features_do_not_mutate_source_bodies"] = all(
            f.get("target_body_id") not in source_body_ids and not source_body_ids.intersection(f.get("body_ids", []))
            for f in additions)
        component = original["assembly"]["component_structure"]
        final_component = model["assembly"]["component_structure"]
        record["source_component_definitions_and_occurrences_unchanged"] = all(
            {r["id"]: r for r in final_component[key]}.get(row["id"]) == row
            for key in ("definitions", "occurrences") for row in component[key])
        record["saved_named_views_unchanged"] = model["views"] == original["views"]
        record["native_error_count"] = c.call("cad_compare_solids", {})["error_count"]
    record["source_saved_bytes_unchanged"] = sha(source) == args.sha256
    record["shared_helpers_unchanged"] = all(sha(ROOT/p["path"]) == p["sha256"] for p in record["shared_helpers"])
    record["run_complete"] = True
    entry = [r for r in record["rows"] if r["role"] == "flange-entry"]
    cap = [r for r in record["rows"] if r["role"] == "fixed-cap-seated-nut"]
    record["continuous_all_six_clear"] = len(entry) == 18 and all(r["entire_sweep_no_penetration"] for r in entry)
    record["seated_fixed_cap_all_three_clear"] = len(cap) == 3 and all(r["entire_envelope_no_penetration"] for r in cap)
    checks = ("source_geometry_prefix_preserved", "source_history_prefix_preserved", "source_saved_bytes_unchanged",
              "temporary_features_do_not_mutate_source_bodies", "source_component_definitions_and_occurrences_unchanged", "saved_named_views_unchanged", "shared_helpers_unchanged")
    if not all(record[k] for k in checks) or record["native_error_count"]:
        raise ValueError("Source preservation/native error gate failed")
    save()
    print(json.dumps({"complete": True, "all_six_continuous_clear": record["continuous_all_six_clear"], "bytes": output.stat().st_size}), flush=True)


if __name__ == "__main__":
    main()
