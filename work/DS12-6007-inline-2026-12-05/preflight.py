"""Exercise the exact DS12 print definitions locally with supports disabled."""
import json
from pathlib import Path
import sys
import tempfile

from author import WORK, binding, sha
import orientation_review as slicer


def main():
    folder=WORK/(sys.argv[1] if len(sys.argv)>1 else "bench")
    index=folder/"native-receipt.json"
    payload=json.loads(index.read_bytes())
    output=folder/"offline-slicing.json"
    assert not output.exists()
    slicer.WORK=folder
    report={"native_model":payload["model"],"bambu_studio_sha256":sha(
        (slicer.INSTALL/"bambu-studio.exe").read_bytes()),"all_wall":True,
        "submit_or_print":False,"complete":False,"parts":[]}
    for name, part in payload["print_parts"].items():
        original=WORK/part["stl"]["file"]
        stl=original.read_bytes()
        assert sha(stl)==part["stl"]["sha256"]
        for orientation in part["orientations"]:
            with tempfile.TemporaryDirectory(prefix="plate-",dir=folder) as tmp:
                row=slicer.slice_one(name,stl,orientation,Path(tmp),all_wall=True)
                report["parts"].append(row)
                print(name,orientation,row["status"],row.get("toolpaths",{}).get("flagged_layers"),flush=True)
                output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    report["complete"]=True
    assert all(p["enable_support"]=="0" for p in report["parts"])
    assert all(p["toolpaths"]["support_xy_moves"]==0 for p in report["parts"])
    output.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
