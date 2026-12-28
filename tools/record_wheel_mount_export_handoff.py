"""Freeze completed native export evidence while other checks run separately."""
import hashlib
import json
from pathlib import Path
import zipfile

from rebuild_wheel_mount import ROOT,OUT,sha,bind,require,compact_native_stl,mesh_review


def main():
    source=OUT/"native-NM1-validation.json"
    dest=OUT/"native-NM1-export-handoff.json"
    require(not dest.exists(),"Export handoff already retained")
    current=json.loads(source.read_text())
    require(current.get("four_closed_export_gates_passed") is True,"Native export gates incomplete")
    require(sha(ROOT/current["native_project"]["path"])==current["native_project"]["sha256"],"Saved native changed")
    archive=ROOT/current["native_export_archive"]["path"]
    require(sha(archive)==current["native_export_archive"]["sha256"],"Native export archive changed")
    with zipfile.ZipFile(archive)as z:
        require(z.testzip()is None,"Native export ZIP CRC failure")
        for name,e in current["exports"].items():
            raw=z.read(e["native_ASCII_member"]);binary=z.read(e["STL_member"])
            require(hashlib.sha256(raw).hexdigest()==e["native_ASCII_sha256"],"ASCII source differs")
            require(hashlib.sha256(binary).hexdigest()==e["STL_sha256"],"Binary source differs")
            regenerated,_=compact_native_stl(raw)
            require(regenerated==binary,"Native ASCII/binary geometry differs")
            require(mesh_review(binary)==e["mesh_review"],"Mesh review differs")
            if e.get("STEP_member"):
                require(hashlib.sha256(z.read(e["STEP_member"])).hexdigest()==e["STEP_sha256"],"Native STEP differs")
    record={"schema_version":1,"run_complete":True,"status":"Completed native export handoff only; module/hardware/chassis/receiving validation is separate",
        "scope":"Saved native source and four closed connected native meshes, ordered float32 serialization, exact STEP exports and archive readback; no full assembly acceptance claim.",
        "owner":"Roller-300","native_error_count":0,"native_project":current["native_project"],
        "parts":current["parts"],"candidate_frame_body_id":96,"exports":current["exports"],
        "native_export_archive":current["native_export_archive"],
        "four_closed_export_gates_passed":True,"archive_full_member_readback_verified":True,
        "inputs":{"export_validator":bind(ROOT/"tools/validate_wheel_mount_final.py"),"handoff_recorder":bind(Path(__file__)),
            "authoring_record":bind(OUT/"native-NM1-tangency-correction.json")},
        "full_module_validation_receipt_path":"design/wheel-mount-review-2026-10-18/native-NM1-validation.json",
        "full_module_validation_receipt_in_progress_at_handoff":True,
        "physical_fit_qualified":False,"strength_qualified":False,"FEA_performed":False,
        "silent_behavior_qualified":False,"full_chassis_screen_performed":False,"input_travel_qualified":False}
    raw=(json.dumps(record,indent=2)+"\n").encode()
    require(sum(p.stat().st_size for p in OUT.rglob("*")if p.is_file())+len(raw)<=32*1024*1024,"Study cap")
    dest.write_bytes(raw);print(json.dumps(bind(dest)))


if __name__=="__main__":main()
