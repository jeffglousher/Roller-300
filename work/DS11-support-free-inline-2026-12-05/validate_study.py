"""Cross-check final DS11 evidence, immutable sources and the local report links."""
import json
from pathlib import Path
import re
import sys
import zipfile

WORK=Path(__file__).resolve().parent
sys.path.insert(0,str(WORK.parent/"DS10-review-2026-12-05"))
from slice_review import ROOT, STUDY, read_ref, sha


def load(name):
    return json.loads((WORK/name).read_bytes())


def bound(ref):
    raw=(WORK/ref["file"]).read_bytes()
    assert len(raw)==ref["bytes"] and sha(raw)==ref["sha256"],ref
    return raw


def native(folder, expected):
    r=load(f"{folder}/native-receipt.json")
    assert r["status"]=="geometry screened"
    checks=r["checks"]
    if isinstance(checks,dict):
        checks=checks.values()
    assert len(checks)==expected and all(q["pass"] for q in checks)
    for row in r.get("print_parts",{}).values():
        bound(row["step"])
        bound(row["stl"])
        mesh=row["mesh"]
        assert mesh["connected_components"]==1 and mesh["boundary_edge_count"]==mesh["nonmanifold_edge_count"]==0
    return r


def main():
    ds10=json.loads((STUDY/"DS10-export-register.json").read_bytes())
    read_ref(ds10["selected_native"])
    assert sha((ROOT/"Roller-300.nbcad").read_bytes())=="36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
    bench=native("bench",24)
    native("open-barrel-r2",34)
    native("receiver-ramp-r2",9)
    native("frame-window-r2",14)
    native("wheel-plane",6)
    assert load("r3/native-receipt.json")["status"]=="incomplete"
    assert load("open-barrel/native-receipt.json")["status"]=="recorded with findings"
    replay=load("bench/desktop-receipt.json")
    assert replay["replay"]["error_count"]==0 and replay["replay"]["saved_views_match"]
    assert bench["native_model"]["sha256"]==replay["native"]["sha256"]
    bound(bench["native_model"])
    for clip in replay["captures"]:
        bound(clip)
    path=WORK/bench["native_model"]["file"]
    with zipfile.ZipFile(path) as z:
        project=json.loads(z.read("model.json"))
    assert len(project["views"])==len(replay["captures"])==4
    baseline=load("DS10-zero-support-orientations.json")
    assert len(baseline["results"])==30 and len({r["role"] for r in baseline["results"]})==19
    clean={
        "bench/print-index-all-wall-slices.json":{"flush-horn-adapter"},
        "receiver-ramp-r2/native-receipt-all-wall-slices.json":{"ramped-inline-receiver"},
        "open-barrel-r2/native-receipt-all-wall-slices.json":{"straight-bearing-barrel",
            "outer-race-spacer","flat-cap-inboard","flat-cap-outboard","flat-horn-register","flat-horn-adapter"},
    }
    for file, roles in clean.items():
        receipt=load(file)
        assert {r["role"] for r in receipt["results"]}==roles
        assert sha(Path(receipt["source_index"]).read_bytes())==receipt["source_index_sha256"]
        assert all(r["process"]["wall_loops"]=="30" and not r["toolpaths"]["flagged_layers"] for r in receipt["results"])
    plate_count=0
    for path in sorted(WORK.rglob("*.json")):
        if not (path.name.endswith("-slices.json") or path.name=="DS10-zero-support-orientations.json"):
            continue
        receipt=json.loads(path.read_bytes())
        assert receipt["run_complete"] and not receipt["physical_print"] and not receipt["printer_submission"]
        for result in receipt["results"]:
            assert result["status"]=="zero-support slice" and result["enable_support"]=="0"
            assert result["geometry"]["passed"] and result["toolpaths"]["support_xy_moves"]==0
            plate_count+=1
    parts=load("PARTS.json")
    for row in parts["printed_parts"]:
        if "export_base" in row:
            for suffix in (".step",".stl"):
                assert (WORK/(row["export_base"]+suffix)).is_file()
    report=(WORK/"REPORT.md").read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)",report):
        if not link.startswith("https://"):
            assert (WORK/link).is_file(),link
    assert not any(p.suffix in {".gcode",".3mf"} for p in WORK.rglob("*"))
    print(f"{plate_count} offline zero-support trials, source hashes, selected geometries, report links and four replayed views verified")


if __name__=="__main__":
    main()
