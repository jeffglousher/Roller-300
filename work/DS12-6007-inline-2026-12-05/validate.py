"""Check the selected DS12 evidence against model and source hashes."""
import json
import subprocess

from author import WORK, ROOT, AUGER, AUGER_COMMIT, AUGER_HASH, CANONICAL_HASH, binding, sha
from native_review import EXPORTS
from slice_review import read_ref


def main():
    def read(path):
        return json.loads((WORK/path).read_bytes())

    base="bench-r4"
    proof=read(f"{base}/native-receipt.json")
    assert proof["sources_preserved"] and proof["status"]=="bench geometry screened; chassis hold"
    assert len(proof["checks"])>=50 and all(r["pass"] for r in proof["checks"])
    assert {r["name"] for r in proof["findings"]}=={
        "Servo press-fit reference Common","New barrel versus existing frame",
        "Servo versus existing center web","One-side servo case service with opposite servo seated"}
    assert all(r["pass"] for r in proof["findings"])
    assert next(r for r in proof["checks"] if r["name"]=="Wheel hub vs Outboard cap")["pass"]
    assert all(r["pass"] for r in proof["checks"] if "open approach" in r["name"])
    model=proof["model"]
    assert binding(WORK/model["file"])["sha256"]==model["sha256"]
    replay=read(f"{base}/desktop-replay.json")
    assert replay["project"]["sha256"]==model["sha256"]
    assert replay["replay"]["error_count"]==0 and replay["replay"]["views_unchanged"]
    assert replay["replay"]["named_views"]==model["named_views"]==4
    for capture in replay["captures"]:
        assert binding(WORK/capture["file"])["sha256"]==capture["sha256"]
    assert len(proof["print_parts"])==8
    for data in proof["print_parts"].values():
        for kind in ("stl","step"):
            reference=data[kind]
            assert binding(WORK/reference["file"])==reference
    slices=read(f"{base}/offline-slicing.json")
    assert slices["complete"] and slices["native_model"]["sha256"]==model["sha256"]
    assert not slices["submit_or_print"] and len(slices["parts"])==9
    assert all(r["enable_support"]=="0" and r["toolpaths"]["support_xy_moves"]==0 and
               r["source_sha256"]==proof["print_parts"][r["role"]]["stl"]["sha256"]
               for r in slices["parts"])
    clean={r["role"] for r in slices["parts"] if not r["toolpaths"]["flagged_layers"]}
    assert clean==set(proof["print_parts"])-{"wheel-hub-35mm","donor-servo-adapter"}
    assert sha((ROOT/"Roller-300.nbcad").read_bytes())==CANONICAL_HASH
    read_ref(EXPORTS["selected_native"])
    donor=subprocess.check_output(["git","-C",str(AUGER.parent),"show",
                                   f"{AUGER_COMMIT}:{AUGER.name}"])
    assert sha(donor)==AUGER_HASH
    assert len(read("PARTS.json")["printed"])==11
    assert not any(path.suffix in (".gcode",".3mf") for path in WORK.rglob("*"))
    retained=sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    assert retained<24*1024*1024
    print(f"{len(proof['checks'])} native bench checks, four named views, nine support-disabled slices and source hashes verified")
    print(f"Retained evidence: {retained} bytes")


if __name__=="__main__":
    main()
