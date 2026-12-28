"""Native NIW3-R1 symmetric root flats; preserve the NIW3 donor unchanged."""
import json
import zipfile

from design_indoor_wheel import Author, NativeCadClient, ROOT, OUT, NATIVE, SOURCE_HASH, digest


def main():
    donor = NATIVE / "Roller-300-indoor-wheel-NIW3.limo"
    proof_path = OUT / "native-validation.json"
    proof = json.loads(proof_path.read_text())
    assert digest(donor) == proof["project_sha256"]
    destination = NATIVE / "Roller-300-indoor-wheel-NIW3-R1.limo"
    report_path = OUT / "native-root-relief.json"
    assert not destination.exists() and not report_path.exists()
    with NativeCadClient(timeout_seconds=180) as c:
        with zipfile.ZipFile(donor) as z:
            donor_model = json.loads(z.read("model.json"))
        loaded = c.call("cad_load_project_model", {"model_json": json.dumps(donor_model)})
        assert not loaded["scene"]["errors"]
        a = Author(c)
        a.ids = {b["id"] for b in a.bodies()}
        a.parts = dict(proof["parts"])
        spindle = a.parts["fixed-spindle"]
        before = a.bodies()
        cuts = []
        for x in [21, -24]:
            tool = a.box(f"NIW3-R1 symmetric input-retainer relief x{x}", [x, 51.9, 98], [3, 9.2, 50])
            a.combine(spindle, tool, "cut")
            cuts.append({"target_body_id": spindle, "tool_body_id": tool,
                         "origin_mm": [x, 51.9, 98], "size_mm": [3, 9.2, 50]})
        a.call("cad_set_document_name", {"name": "Roller-300 NIW3-R1 indoor quiet wheel - physical HOLD"})
        a.call("upsert_named_view", {"name": "08 NIW3-R1 symmetric root relief",
               "camera": {"position": [180, -160, 170], "target": [0, 57.5, 117], "up": [0, 0, 1]},
               "visible_body_ids": [spindle, proof["candidate_frame_body_id"]]})
        a.call("upsert_named_view", {"name": "09 NIW3-R1 quiet indoor wheel assembly",
               "camera": {"position": [330, 440, 300], "target": [0, 110, 123], "up": [0, 0, 1]},
               "visible_body_ids": list(a.parts.values())})
        saved = json.loads(a.save(destination))
        assert saved["views"][:len(donor_model["views"])] == donor_model["views"]
        a.export(spindle, "fixed-spindle", NATIVE / "niw3-r1")
        after = a.bodies()
        report = {"revision": "NIW3-R1", "method": "Installed native CAD subtractive booleans only",
                  "authoring_tool": "tools/relieve_indoor_wheel_root.py", "authoring_tool_sha256": digest(__file__),
                  "donor_project": str(donor.relative_to(ROOT)).replace("\\", "/"), "donor_project_sha256": digest(donor),
                  "donor_validation": str(proof_path.relative_to(ROOT)).replace("\\", "/"), "donor_validation_sha256": digest(proof_path),
                  "project": str(destination.relative_to(ROOT)).replace("\\", "/"), "project_sha256": digest(destination),
                  "parts": a.parts, "candidate_frame_body_id": proof["candidate_frame_body_id"],
                  "cuts": cuts, "native_body_metrics_before": before, "native_body_metrics_after": after,
                  "native_error_count": 0, "preserved_donor_named_views": len(donor_model["views"]),
                  "scope": "Only the fixed-spindle root changes. Symmetric flats permit the same printed spindle on both sides; legs end at |X|21 and feet lie below Z98. Other eight module bodies and candidate frame are unchanged.",
                  "clearance_transfer": "A native subtraction cannot add interference or reduce a donor clearance lower bound. The full chassis proof supplies new retainer-travel distances for the two failed donor endpoints.",
                  "coupon_transfer": "All five donor coupon crops lie outside the relief volume; C04 journal/tie coupon is at Y124..134, outside cut Y51.9..61.1.",
                  "physical_fit_or_sound_qualified": False,
                  "canonical_saved_file_unchanged": digest(ROOT / "Roller-300.nbcad") == SOURCE_HASH,
                  "exports": {}}
        for kind in ["stl", "step"]:
            path = NATIVE / "niw3-r1" / ("fixed-spindle." + kind)
            report["exports"][kind] = {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": digest(path), "bytes": path.stat().st_size}
        report_path.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"revision": report["revision"], "project_sha256": report["project_sha256"], "exports": report["exports"]}), flush=True)


if __name__ == "__main__":
    main()
