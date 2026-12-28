"""Capture only the newly owned NIW4 desktop, never yesterday's user window."""
import json
from pathlib import Path
import zipfile

from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from design_organic_wheel import sha, GEOMETRY_TABLES, require


def main():
    root = Path(__file__).resolve().parents[1]
    study = root/"design/indoor-wheel-2026-10-18"
    ownership = json.loads((study/"native-capture-session.json").read_text(encoding="utf-8-sig"))
    instance = "40658f91-3174-4e02-9021-a6580428181e"
    proof_path = study/"native-organic-light-R2-prototype.json"
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    source = root/proof["native_project"]["path"]
    require(sha(source) == proof["native_project"]["sha256"], "Final native model changed")
    require(sha(DEFAULT_EXECUTABLE) == ownership["executable_sha256"], "Desktop build changed")
    with zipfile.ZipFile(source) as z:
        text = z.read("model.json").decode()
    original = json.loads(text)
    target = study/"NIW4-organic-light-R2-inboard-native.png"
    record_path = study/"native-capture.json"
    require(not target.exists() and not record_path.exists(), "Do not overwrite capture evidence")
    with NativeCadClient(timeout_seconds=180) as c:
        windows = c.call("cad_list_sessions", {})["windows"]
        owned = [w for w in windows if w["process_instance_id"] == instance]
        require(len(owned) == 1 and instance not in ownership["prior_process_instances"], "Owned desktop identity differs")
        session = owned[0]["active_session_id"]
        c.call("cad_attach", {"session_id": session})
        c.call("cad_refresh", {})
        before = c.call("cad_document", {})
        require(len(before["features"]) == 0, "Newly owned desktop is no longer blank; do not discard its contents")
        try:
            loaded = c.call("cad_load_project_model", {"model_json": text})
        except RuntimeError as error:
            require("generation_conflict" in str(error), "Native desktop load failed:"+str(error))
            c.call("cad_refresh", {})
            require(len(c.call("cad_document", {})["features"]) == 0,
                    "Owned desktop changed after rejected load; do not discard its contents")
            loaded = c.call("cad_load_project_model", {"model_json": text})
        require(not loaded["scene"]["errors"], "Native desktop load failed")
        owned = [w for w in c.call("cad_list_sessions", {})["windows"] if w["process_instance_id"] == instance]
        session = owned[0]["active_session_id"]
        c.call("cad_attach", {"session_id": session})
        actual = json.loads(c.call("cad_project_model", {})["value"])
        for key in GEOMETRY_TABLES:
            require(actual[key] == original[key], "Desktop geometry differs:"+key)
        require(actual["views"] == original["views"], "Desktop named views differ")
        view = "13 NIW4L-R2 corrected organic rotor inboard"
        c.call("recall_named_view", {"name": view})
        state = c.call("cad_interface", {"action": "inspect", "session_id": session})
        refs = [v for s in state["ui"]["surfaces"] for v in s.get("controls", []) if v.get("label") == "Show refs"]
        if refs and refs[0].get("selected"):
            c.call("cad_interface", {"action": "click", "target": refs[0]["id"], "session_id": session})
        c.call("cad_interface", {"action": "view", "view": "current", "fit": True, "session_id": session})
        result = c.call("cad_interface", {"action": "capture", "path": str(target), "overwrite": False, "session_id": session})
        require(result["status"] == "applied" and target.is_file(), "Native capture failed")
        require(sha(source) == proof["native_project"]["sha256"], "Saved native source changed during capture")
        record = {"schema_version": 1, "source_project": proof["native_project"], "source_proof_sha256": sha(proof_path),
            "capture": {"path": target.relative_to(root).as_posix(), "sha256": sha(target), "bytes": target.stat().st_size},
            "native_named_view": view, "native_process_instance_id": instance, "native_session_id": session,
            "native_executable_sha256": sha(DEFAULT_EXECUTABLE), "newly_owned_desktop_launch_pid": ownership["launch_pid"],
            "source_geometry_and_views_matched_before_capture": True, "source_file_unchanged": True,
            "prior_user_desktop_modified": False, "capture_authoring_tool": "tools/capture_organic_wheel.py",
            "capture_authoring_tool_sha256": sha(Path(__file__)), "native_capture_receipt": result}
        record_path.write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
        print(json.dumps({"stage": "native_capture_complete", "capture": record["capture"], "session_id": session}), flush=True)


if __name__ == "__main__":
    main()
