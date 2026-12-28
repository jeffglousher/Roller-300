"""Independently reopen the native DS12 file and check its saved views."""
import json
from pathlib import Path
import sys
import tempfile
import zipfile

from author import WORK, binding
from render_bench import ReviewDesktop


def main():
    folder=WORK/(sys.argv[1] if len(sys.argv)>1 else "bench")
    project=folder/"Roller-300-DS12-6007-inline.limo"
    output=folder/"desktop-replay.json"
    assert not output.exists()
    with zipfile.ZipFile(project) as archive:
        initial=json.loads(archive.read("model.json"))
    result={"project":binding(project),"captures":[]}
    try:
        with tempfile.TemporaryDirectory(prefix="owned-desktop-",dir=folder) as tmp:
            with ReviewDesktop(project,Path(tmp)/"session") as desktop:
                status=desktop.wait_for_project(timeout_seconds=50,
                    expected_features=len(initial["document"]["history"]["features"]))
                replayed=json.loads(Path(status.pop("native_published_model")).read_bytes())
                assert replayed["views"]==initial["views"]
                result["replay"]=status|{"views_unchanged":True}
                handle=status["session_id"]
                for label, name in (("02 Direct auger servo attachment","direct-adapter.png"),
                                    ("03 Wheel cartridge exploded","6007-cartridge.png")):
                    desktop.call("recall_named_view",{"name":label})
                    desktop.call("cad_interface",{"action":"view","view":"current","fit":True,"session_id":handle})
                    path=folder/name
                    reply=desktop.call("cad_interface",{"action":"capture","path":str(path),
                        "overwrite":False,"session_id":handle})
                    assert reply["status"]=="applied"
                    result["captures"].append(binding(path)|{"view":label})
                    print("Captured",label,flush=True)
        assert binding(project)==result["project"]
    except BaseException as e:
        result["failure"]=repr(e)[:1100]
        raise
    finally:
        output.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
