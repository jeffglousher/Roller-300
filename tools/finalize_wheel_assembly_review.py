"""Read-only final assembly overlay; independently replay the compact nut ledger.

No saved CAD model, source, prior audit, mesh, printer or GUI is changed.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import math
from pathlib import Path
import sys
import zipfile
import zlib

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/wheel-mount-review-2026-10-18"
OUTPUT = STUDY / "assembly-final.json"
SOURCE = STUDY / "native/Roller-300-NM1-wheel-mount-final.limo"
FINAL = STUDY / "native/Roller-300-NM1-wheel-mount-final2.limo"
TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
          "fillets", "chamfers", "holes", "datum_planes", "body_features")
EXPECTED = {
    SOURCE: "42e201c00810e80b10591972a0899b14702d8f99b01cbb3a3e8f94acd3e2218a",
    FINAL: "9d8365d85b70d7030a7da85fae603c1d7e9c99178b50b5ee0602002419e78c10",
    STUDY / "native-NM1-final2.json": "78624c9a982cb56717393aefa6fb075d591c85e665bc909d155181053f17d25c",
    STUDY / "native-final-nut-common.json": "b52342db1850f473300302d57d807f8e175faf53c703b6950c00e6405b430f0c",
    STUDY / "native-NM1-hardware-common.json": "943f00064d0f8d9c2a68f0009ffdc54e43ef1baf1d706e891b02eedc9afa1f80",
    STUDY / "assembly-audit.json": "5e10dbd846b30d28f7b96a1f191d5dd6d4bce7b5c01e3e9ca4b493bf4365084f",
    STUDY / "native-NM1-final.json": "bedca26a6380676fdcbbd126b4042d92213d17fbf7bcff5f09a44ddb9d789327",
}
CUTS = [
    ([23.2, 29.9, 83.8], [3.9, 68.2, 64.2]),
    ([-27.1, 29.9, 83.8], [3.9, 68.2, 64.2]),
    ([19.7, 29.9, 98.8], [7.4, 14.3, 10.4]),
    ([-27.1, 29.9, 98.8], [7.4, 14.3, 10.4]),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def bind(path):
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size}


def read_model(path):
    with zipfile.ZipFile(path) as archive:
        return json.loads(archive.read("model.json"))


def near(actual, expected):
    assert math.isfinite(actual) and abs(actual - expected) < 1e-9, (actual, expected)


def lineage(source, final, proof):
    for key in TABLES:
        assert final[key][:len(source[key])] == source[key], key
        assert len(final[key]) - len(source[key]) == {"sketches": 4, "extrudes": 4, "body_features": 8}.get(key, 0), key
    h0, h1 = [m["document"]["history"] for m in (source, final)]
    assert len(h0["features"]) == h0["rollback_index"] == 940
    assert len(h1["features"]) == h1["rollback_index"] == 956
    assert h1["features"][:940] == h0["features"]
    assert [f["kind"] for f in h1["features"][940:]] == ["sketch", "extrude", "move_copy", "combine"] * 4
    assert all(f["status"] == {"state": "ok"} and f["suppressed"] is False for f in h1["features"][940:])
    assert len({f["id"] for f in h1["features"]}) == 956
    assert source["document"]["name"] == final["document"]["name"]
    assert source["document"]["settings"] == final["document"]["settings"]
    for key in set(source) - set(TABLES) - {"document", "assembly", "views", "counters"}:
        assert source[key] == final[key], key
    assert final["views"][:17] == source["views"] and len(final["views"]) == 19
    a0, a1 = source["assembly"], final["assembly"]
    assert {k: v for k, v in a0.items() if k != "component_structure"} == {k: v for k, v in a1.items() if k != "component_structure"}
    for key in ("definitions", "occurrences"):
        assert a0["component_structure"][key] == a1["component_structure"][key], key
    for key in ("next_component_id", "next_occurrence_id"):
        assert a0["component_structure"][key] == 231 and a1["component_structure"][key] == 235
    assert final["counters"] == {**source["counters"], "sketch": 227, "extrude": 227}
    new = {key: final[key][len(source[key]):] for key in TABLES}
    assert len(proof["native_cuts"]) == 4
    records = []
    for i, (origin, size) in enumerate(CUTS):
        sketch, extrude = new["sketches"][i], new["extrudes"][i]
        move, cut = new["body_features"][2*i:2*i+2]
        tool = 231 + i
        assert [sketch["feature_id"], extrude["feature_id"], move["feature_id"], cut["feature_id"]] == list(range(941+4*i, 945+4*i))
        assert sketch["plane"] == {"type": "origin_plane", "plane": "xy"}
        assert sketch["basis"] == {"origin": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "normal": [0, 0, 1]}
        snapshot = sketch["snapshot"]
        points = [[0, 0], [size[0], 0], [size[0], size[1]], [0, size[1]]]
        assert len(snapshot["entities"]) == 8 and snapshot["reference_edges"] == [] and snapshot["offset_sides"] == {}
        for entity, expected in zip(snapshot["entities"][:4], points):
            assert entity[1]["type"] == "point"
            for axis, value in zip("xy", expected):
                near(entity[1]["position"][axis], value)
        assert snapshot["entities"][4:] == [[j+5, {"type": "line", "start": j+1, "end": (j+1)%4+1}] for j in range(4)]
        assert sketch["profile_identities"]["records"] == [{"id": 0,
            "key": [[[{"entity": j}], 1] for j in range(5, 9)],
            "shape": [[round(v*1e6) for v in p] for p in points]}]
        assert extrude["sketch_name"] == sketch["name"] and extrude["profile_indices"] == [0]
        assert extrude["operation"] == "new_body" and extrude["target_body_ids"] == []
        assert extrude["extent"] == {"type": "distance", "distance": size[2]}
        assert extrude["new_body_ids"] == [tool] and extrude["flip"] is False and extrude["taper_angle_deg"] == 0
        assert {k: v for k, v in move.items() if k not in {"feature_id", "name"}} == {
            "type": "move_copy", "body_ids": [tool], "translation": dict(zip("xyz", origin)),
            "rotation": [0, 0, 0, 1], "pivot": {"x": 0, "y": 0, "z": 123}, "copy": False, "result_body_ids": [tool]}
        assert {k: v for k, v in cut.items() if k not in {"feature_id", "name"}} == {
            "type": "combine", "target_body_id": 137, "tool_body_ids": [tool], "operation": "cut", "keep_tools": False}
        claimed = proof["native_cuts"][i]
        assert claimed["origin_mm"] == origin and claimed["size_mm"] == size
        assert claimed["tool_body_id"] == tool and claimed["target_body_id"] == 137
        assert claimed["operation"] == "cut" and claimed["keep_tools"] is False and claimed["cut_feature_ids"] == [cut["feature_id"]]
        records.append({"origin_mm": origin, "size_mm": size, "new_tool_body_id": tool,
                        "target_body_id": 137, "native_cut_feature_id": cut["feature_id"]})
    return {"all_11_geometry_table_prefixes_identical": True, "all_940_history_entries_identical": True,
        "all_source_component_definitions_and_occurrences_identical": True,
        "all_17_source_named_views_preserved": True, "appended_features_active_and_ok": True,
        "exclusively_four_new_tool_cuts_on_stator137": records,
        "rotor1_and_fixed_cap71_geometry_and_poses_unchanged": True,
        "transfer": "All21 rotor1/cap71 empty receiving Commons transfer exactly; no mutation of either target occurs. No rerun of21 Commons against final2 is claimed."}


def main():
    assert not OUTPUT.exists(), "Preserve the final overlay"
    for path, expected in EXPECTED.items():
        assert sha(path) == expected, path
    source, final = read_model(SOURCE), read_model(FINAL)
    proof = json.loads((STUDY / "native-final-nut-common.json").read_text())
    final_proof = json.loads((STUDY / "native-NM1-final2.json").read_text())
    assert final_proof["run_complete"] is True and final_proof["native_error_count"] == 0
    transfer = lineage(source, final, final_proof)
    assert proof["source_sha256"] == EXPECTED[SOURCE] and proof["run_complete"] is True and proof["all_21_literal_empty_Common"] is True
    assert len(proof["rows"]) == 21
    assert {(r["role"], r["cell"], r["leg"]) for r in proof["rows"]} == {
        ("flange-entry", i, leg) for i in range(1, 7) for leg in "ABC"} | {
        ("fixed-cap-seated-nut", i, "loaded") for i in range(1, 4)}
    for key in TABLES:
        assert digest(source[key]) == proof["source_geometry_table_canonical_digests"][key]
    assert digest(source["document"]["history"]["features"]) == proof["source_history_canonical_digest"]
    for pin in [{"path": proof["helper"], "sha256": proof["helper_sha256"]}] + proof["shared_helpers"]:
        assert sha(ROOT / pin["path"]) == pin["sha256"], pin["path"]
    packed = base64.b64decode(proof["native_replay_ledger"]["data_base64"], validate=True)
    raw = zlib.decompress(packed)
    assert len(raw) == proof["native_replay_ledger"]["uncompressed_bytes"]
    assert hashlib.sha256(raw).hexdigest() == proof["native_replay_ledger"]["uncompressed_sha256"]
    ledger = json.loads(raw)
    reconstructed = copy.deepcopy(source)
    for key, rows in ledger["geometry_suffix"].items():
        assert key in TABLES
        reconstructed[key].extend(rows)
    reconstructed["document"]["history"]["features"].extend(ledger["history_suffix"])
    reconstructed["document"]["history"]["rollback_index"] = len(reconstructed["document"]["history"]["features"])
    for key in ("sketch", "extrude"):
        reconstructed["counters"][key] += len(ledger["geometry_suffix"][key + ("es" if key == "sketch" else "s")])
    suffix = ledger["geometry_suffix"]["body_features"]
    for row in proof["rows"]:
        assert row["literal_empty_Common"] is True and row["native_errors"] == []
        assert row["raw_native_topology"] == {"body_id": row["scratch_identity_copy_body_id"], "faces": [], "edges": []}
        assert row["actual_native_Common_feature"] in suffix and row["actual_native_identity_copy_feature"] in suffix
        target = 1 if row["role"] == "flange-entry" else 71
        assert row["target_body_id"] == target
        assert row["actual_native_Common_feature"]["target_body_id"] == row["scratch_identity_copy_body_id"]
        assert row["actual_native_Common_feature"]["tool_body_ids"] == [target]
        assert row["actual_native_Common_feature"]["operation"] == "intersect" and row["actual_native_Common_feature"]["keep_tools"] is True
    audit = json.loads((STUDY / "assembly-audit.json").read_text())
    stale = []
    def find_stale(value, pointer=""):
        if isinstance(value, dict):
            if value.get("path") == "design/wheel-mount-review-2026-10-18/native-NM1-final.json":
                stale.append({"json_pointer": pointer, "captured_in_progress_pin": value})
            for k, v in value.items(): find_stale(v, pointer + "/" + k)
        elif isinstance(value, list):
            for i, v in enumerate(value): find_stale(v, pointer + "/" + str(i))
    find_stale(audit)
    assert len(stale) == 2 and all(x["captured_in_progress_pin"]["bytes"] == 117353 for x in stale)
    report = {"schema": "roller300.wheel-assembly-final-overlay.v1", "owner": "/root/tpu_print_review",
        "run_complete": False, "status": "IN PROGRESS; no physical release", "physical_release": "HOLD",
        "inputs": {p.name: bind(p) for p in EXPECTED}, "checker": bind(Path(__file__)),
        "native_receiving_proof_transfer": transfer,
        "historical_audit_erratum": {"frozen_audit_preserved": True,
            "stale_snapshot_pin_locations": stale,
            "completed_rejection_record": bind(STUDY / "native-NM1-final.json"),
            "explanation": "Two old pins captured an in-progress rejection record that was later completed. They do not validate against its current bytes. The frozen rejection audit is preserved; only the explicitly supported conclusions below are superseded.",
            "blanket_historical_binding_validity_claim": False},
        "native_ledger_replay": {"method": "Fresh installed CAD replay of source42e201 plus losslessly retained native geometry/history suffix; no new witness geometry or project saved.", "complete": False},
        "superseded_findings": [
            "Three conservative seated M3 envelope findings are resolved geometrically by true receiving cuts on rotor1/cap71.",
            "Six flange insertion routes are proved continuously with three full envelope legs per nut: advance atR110, radial moveR110to115, then advance to loaded floorY143.5.",
            "The localized floorbar correction has a closed connected native export; final2 is the source-bound four-cut stator revision, not the rejected rebuild."],
        "assembly_sequence": [
            "With the wheel off the chassis and the tread/ring absent, insert six plain M3 flange nuts through the three-leg route, then load the other required nuts before obstructing their mouths.",
            "Bench assemble both bearing references, inner spacer, rotor, outer bearing retainer and fixed end cap; seat the cap on journal hard stopY144.1 rather than adjusting bearing preload with tie torque.",
            "Install the three M3x90 ties and verify actual thread engagement/free rotation. The plain tie nuts still require a qualified anti-loosening choice.",
            "Install keyed TPU tread and removable ring with ISO7380 M3x8 button heads; verify all six screws engage without bottoming or rubbing.",
            "Insert the four M4x25 floor bolts through underside wide washers/frame, slide upper wide washers and M4 nylocs into their channels, then tighten while checking full seating and accessible tools.",
            "Fit belt and remaining chassis only after the bench assembly passes; plan to remove the complete module to withdraw the long tie screws."],
        "axial_stack": {"bearing_reference_Y_mm": [[69,76],[137,144]], "bearing_spacing_center_mm": 68,
            "inner_spacer_length_mm": 61, "inner_stack_length_mm": 75, "journal_stop_to_cap_stop_mm": 75.1,
            "nominal_inner_stack_freedom_mm": .1, "measured_endplay": False,
            "inboard_outer_race_limit": "FaceY76 nominally touches shoulderY76. The open inboard mouth permits one-sided motion; a proven bidirectional locating/floating arrangement is not established.",
            "remaining_gate": "Measure received race/seal faces, printed fits, stop lengths, temperature drift and endplay. The0.1mm nominal arithmetic is not a preload or free-rotation qualification."},
        "M4_stack_corrections_and_limits": {"bolt": "M4x25", "wide_washers_per_bolt": 2,
            "axes_XY_mm": [[-19,57.5],[19,57.5],[-19,92.5],[19,92.5]],
            "nominal_tip_Z_mm": 67.5, "tip_with_max_bottom_washer_Z_mm": 67.4,
            "nut_top_with_max_top_washer_Z_mm": 60.6, "projection_with_both_max_washers_mm": 6.8,
            "before_supplier_screw_length_tolerance": True,
            "erratum": "The frozen audit's legacy tip_with_max_washer_Z_mm62.4 scalar is superseded by67.4; its later explicit bottom-washer scalar67.4 was correct.",
            "nominal_PETG_floor_Z_mm": [50,54.5], "outer_row_washer_overhang_mm": .5,
            "limits": "Wide washers spread load and nylocs resist rotation; neither prevents PETG clamp creep. The outer-row washer extends0.5mm past footY98; no full annular contact-area claim or compression sleeve is made."},
        "remaining_qualification_gates": [
            "Received hardware and small printed fit gate: actual bearing/shaft faces, M3/M4 nut and washer dimensions, screw lengths and tool clearance.",
            "Plain M3 tie-nut anti-loosening and long-term PETG clamp retention. No drop-in nyloc/washer solution is qualified within the width.",
            "Physical axial endplay, alignment, no rubbing, runout, tread retention, screw engagement and repeated assembly/service.",
            "Final print orientation, supports and layer strength for the revised mount; no new slice or mass estimate is provided by this audit.",
            "Fixture deflection/proof/creep, belt resultant and repeated/impact load tests. No child-use, silence, powered or strength rating follows from geometric fit."],
        "qualification": {"continuous_flange_route_geometrically_qualified": False,
            "fixed_cap_seated_envelopes_geometrically_qualified": False,
            "physical_print_occurred": False, "physical_hardware_fit_qualified": False,
            "axial_endplay_measured": False, "strength_qualified": False, "powered_test_occurred": False,
            "off_screw_nut_captivity_claim": False, "physical_release": "HOLD"},
        "source_saved": False, "GUI_touched": False, "new_mesh_saved": False,
        "scope_limit": "This overlay qualifies the stated receiving envelopes and their exact transfer only. Whole-chassis collision/travel, positive washer-floor material and final2 export records are independent gates owned by the parent review."}
    def save():
        raw_report = (json.dumps(report, indent=2) + "\n").encode()
        assert len(raw_report) < 64*1024
        total = sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p != OUTPUT)
        assert total + len(raw_report) <= 32*1024*1024
        OUTPUT.write_bytes(raw_report)
    save()
    with NativeCadClient(timeout_seconds=240) as client:
        replay = report["native_ledger_replay"]
        replay["owned_process_id"] = client._process.pid
        replay["executable_sha256"] = sha(DEFAULT_EXECUTABLE)
        assert replay["executable_sha256"] == proof["native_executable_sha256"]
        print("Replaying frozen source plus compact21-Common ledger", flush=True)
        loaded = client.call("cad_load_project_model", {"model_json": json.dumps(reconstructed, separators=(",", ":"))})
        assert loaded["scene"]["errors"] == []
        assert all(f["status"] == {"state": "ok"} for f in loaded["document"]["features"])
        metrics = client.call("cad_compare_solids", {})
        assert metrics["error_count"] == 0
        bodies = {b["id"]: b for b in metrics["bodies"]}
        receipt = []
        for row in proof["rows"]:
            scratch = row["scratch_identity_copy_body_id"]
            body = bodies[scratch]
            assert body["triangle_count"] == 0 and body["vertex_count"] == 0, scratch
            receipt.append({"role": row["role"], "cell": row["cell"], "leg": row["leg"],
                "scratch_body_id": scratch, "triangle_count": 0, "vertex_count": 0})
        replay.update(complete=True, replay_error_count=0, all_feature_states_ok=True,
            replayed_feature_count=len(loaded["document"]["features"]), all21_empty_display_meshes=receipt,
            reconstructed_native_geometry_sha256=digest({k: reconstructed[k] for k in TABLES}),
            reconstructed_history_sha256=digest(reconstructed["document"]["history"]["features"]))
    for path, expected in EXPECTED.items():
        assert sha(path) == expected, path
    report["native_ledger_replay"]["owned_helper_closed"] = True
    report["qualification"].update(continuous_flange_route_geometrically_qualified=True,
                                   fixed_cap_seated_envelopes_geometrically_qualified=True)
    report.update(run_complete=True, status="PASS21 receiving Commons and exact final2 transfer; physical release HOLD", source_files_unchanged=True)
    save()
    print(json.dumps({"run_complete": True, "receiving_Common_count": 21, "output": str(OUTPUT), "bytes": OUTPUT.stat().st_size, "sha256": sha(OUTPUT)}), flush=True)


if __name__ == "__main__":
    main()
