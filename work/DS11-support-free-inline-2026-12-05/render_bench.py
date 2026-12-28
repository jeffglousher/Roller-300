"""Independently reopen the saved bench scene and capture named native views."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
import zipfile

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from inline_native import file_ref
from slice_review import sha
from native_cad_client import DEFAULT_EXECUTABLE, NativeCadClient
from native_cad_project_client import NativeProjectClient


class ReviewDesktop(NativeProjectClient):
    def __init__(self, project, spool):
        self.session_directory=spool
        spool.mkdir()
        launch=subprocess.Popen
        def start(args,**options):
            assert args==[str(DEFAULT_EXECUTABLE),"--headless"]
            env=os.environ.copy()
            env["LIMO_CAD_SESSION_DIR"]=str(spool)
            info=subprocess.STARTUPINFO()
            info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
            info.wShowWindow=0
            return launch([str(DEFAULT_EXECUTABLE),str(project)],env=env,startupinfo=info,**options)
        with patch("native_cad_client.subprocess.Popen",side_effect=start):
            NativeCadClient.__init__(self,timeout_seconds=45)


def main():
    folder=WORK/"bench"
    project=folder/"Roller-300-DS11-inline-bench.limo"
    result=folder/"desktop-receipt.json"
    assert not result.exists()
    with zipfile.ZipFile(project) as z:
        expected=json.loads(z.read("model.json"))
    status={"native":file_ref(project),"captures":[]}
    try:
        with tempfile.TemporaryDirectory(dir=folder,prefix="owned-desktop-") as d:
            with ReviewDesktop(project,Path(d)/"session") as c:
                ready=c.wait_for_project(timeout_seconds=40,expected_features=len(expected["document"]["history"]["features"]))
                handle=ready["session_id"]
                actual=json.loads(Path(ready.pop("native_published_model")).read_bytes())
                assert expected["views"]==actual["views"]
                assert not actual["document"]["history"]["rollback_index"]<len(actual["document"]["history"]["features"])
                status["replay"]=ready|{"saved_views_match":True}
                for label,filename in (("01 Inline bench drive","assembled-native.png"),
                                       ("02 Torque coupling exploded","coupling-native.png"),
                                       ("03 Independent bearing stack exploded","bearings-native.png"),
                                       ("04 Wheel-to-servo exploded","wheel-to-servo-native.png")):
                    c.call("recall_named_view",{"name":label})
                    c.call("cad_interface",{"action":"view","view":"current","fit":True,"session_id":handle})
                    path=folder/filename
                    reply=c.call("cad_interface",{"action":"capture","path":str(path),"overwrite":False,"session_id":handle})
                    assert reply["status"]=="applied" and path.is_file()
                    status["captures"].append(file_ref(path)|{"view":label})
                    assert sum(p.stat().st_size for p in Path(d).rglob("*") if p.is_file())<100*1024*1024
                    print("Captured",label,flush=True)
        assert status["native"]["sha256"]==sha(project.read_bytes())
    except BaseException as error:
        status["failure"]=repr(error)[:1400]
        raise
    finally:
        result.write_text(json.dumps(status,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
