"""Bounded native inspection of a copied/cropped frame; source stays unchanged."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from inspect_wheel_mount import ROOT, OUT, SOURCE, SOURCE_SHA, CANONICAL, CANONICAL_SHA, sha, bind
from design_indoor_wheel import Author
from native_cad_client import NativeCadClient


class Inspector(Author):
    def call(self, name, args):
        return self.c.call(name, args)


def main():
    assert sha(SOURCE) == SOURCE_SHA and sha(CANONICAL) == CANONICAL_SHA
    report_path = OUT / "native-local-frame-inspection.json"
    witness_path = OUT / "native/NM0-local-frame-inspection.limo"
    assert not report_path.exists() and not witness_path.exists()
    witness_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SOURCE) as archive:
        text = archive.read("model.json").decode()
    record = {"schema_version": 1, "run_complete": False,
              "method": "Installed native CAD identity copy of frame96, followed by native intersection with a local box; no source body modified. Local sections have crop boundaries and are not whole-frame sections.",
              "inputs": {"source": bind(SOURCE), "inspection_tool": bind(Path(__file__))},
              "owner": "Roller-300", "native_budget_bytes": 20*1024*1024,
              "study_budget_bytes": 32*1024*1024, "sections": [],
              "physical_fit_qualified": False, "strength_qualified": False,
              "created_at_utc": datetime.now(timezone.utc).isoformat()}
    def save():
        data=(json.dumps(record, indent=2)+"\n").encode()
        assert len(data)<2*1024*1024
        report_path.write_bytes(data)
    save()
    with NativeCadClient(timeout_seconds=180) as client:
        print("Load pinned source for one bounded frame crop", flush=True)
        loaded=client.call("cad_load_project_model", {"model_json": text})
        assert not loaded["scene"]["errors"]
        a=Inspector(client); a.ids={b["id"] for b in a.bodies()}
        client.call("solid_move_copy", {"body_ids": [96], "translation": {"x":0,"y":0,"z":0},
                    "rotation":[0,0,0,1], "pivot":{"x":0,"y":0,"z":123}, "copy":True})
        crop=a.added()
        mask=a.box("NM0 local frame inspection crop",[-30,48,40],[60,57,76])
        print("Intersect copied native frame with local box",flush=True)
        a.combine(crop,mask,"intersect")
        record["frame_copy_body_id"]=crop
        record["crop"]={"origin_mm":[-30,48,40],"size_mm":[60,57,76],"tool_body_id":mask}
        record["local_frame_metrics"]=next(b for b in a.bodies() if b["id"]==crop)
        for plane,offset,probe in [("xz",57.5,None),("yz",0,None),("yz",19,None),
                                    ("xy",50,None),("xz",100,None),("xy",75,None),
                                    ("xy",95,None)]:
            args={"body_id":crop,"plane":plane,"offset_mm":offset,"include_cutaway":False,"deflection_mm":.01}
            if probe is not None:args["probe_mm"]=probe
            print(f"Local native frame section {plane}={offset}",flush=True)
            try:record["sections"].append({"arguments":args,"result":client.call("solid_section_review",args)})
            except Exception as e:record["sections"].append({"arguments":args,"error":str(e)})
            save()
        saved=json.loads(a.save(witness_path))
        original=json.loads(text)
        record["native_witness_project"]=bind(witness_path)
        record["source_views_preserved"]=saved["views"]==original["views"]
        record["native_operation_suffix"]=saved["body_features"][len(original["body_features"]):]
        record["native_error_count"]=client.call("cad_compare_solids",{})["error_count"]
        assert record["native_error_count"]==0 and record["source_views_preserved"]
    record["source_saved_file_unchanged"]=sha(SOURCE)==SOURCE_SHA
    record["canonical_saved_file_unchanged"]=sha(CANONICAL)==CANONICAL_SHA
    assert record["source_saved_file_unchanged"] and record["canonical_saved_file_unchanged"]
    record["run_complete"]=True
    save()
    print(json.dumps({"sections":len(record["sections"]),"errors":sum("error" in r for r in record["sections"]),
                      "report":str(report_path.relative_to(ROOT))}),flush=True)


if __name__=="__main__":main()
