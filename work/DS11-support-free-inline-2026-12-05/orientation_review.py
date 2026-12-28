"""Offline, support-disabled Bambu preflight on exact DS10 or DS11 exports."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[1]
sys.path.insert(0, str(WORK.parent / "DS10-review-2026-12-05"))
from slice_review import INSTALL, PLANS, STUDY, create_project, payload, sha
from prepare_holder_projects import verify_sliced_geometry
import xml.etree.ElementTree as ET

ALTERNATES = {
    "wheel-core": ["outboard down", "inboard down"],
    "rotating-hub": ["outboard down", "inboard down"],
    "bearing-housing": ["outboard down", "inboard down"],
    "candidate-frame": ["assembly Z up", "assembly Z down"],
    "wheel-pulley": ["inboard down", "outboard down"],
    "input-24T-pulley": ["inboard down", "outboard down"],
    "input-carrier": ["assembly Z down", "inboard down", "outboard down"],
    "input-horn-REX-adapter": ["inboard down", "outboard down"],
    "positive-rail": ["assembly Z down", "assembly Z up"],
    "negative-rail": ["assembly Z down", "assembly Z up"],
}

def inspect_gcode(raw):
    feature = ""
    in_model = False
    layer = 0
    counts = {}
    first = set()
    flags = {}
    xy = re.compile(rb"\b[XY]-?[0-9.]")
    extrusion = re.compile(rb"\bE([+-]?(?:\d+(?:\.\d*)?|\.\d+))(?:\s|$)")
    for line in raw.splitlines():
        if line == b"; CHANGE_LAYER":
            layer += 1
            in_model = True
        if line.startswith(b"; FEATURE: "):
            feature = line[11:].decode("ascii", "replace")
        if not line.startswith((b"G1 ",b"G2 ",b"G3 ")) or not xy.search(line):
            continue
        match = extrusion.search(line)
        if not match or float(match[1]) <= 0:
            continue
        if not in_model and "support" not in feature.lower():
            continue
        counts[feature] = counts.get(feature,0)+1
        if layer==1 and feature not in {"Brim","Skirt","Custom",""}:
            first.add(feature)
        if feature in {"Bridge", "Internal bridge", "Floating vertical shell", "Overhang wall"}:
            flags.setdefault(feature,set()).add(layer)
    return {"positive_xy_moves_by_feature":counts,"first_model_layer_features":sorted(first),
            "flagged_layers":{k:sorted(v) for k,v in flags.items()},
            "support_xy_moves":sum(v for k,v in counts.items() if "support" in k.lower()),"layers":layer}

def slice_one(role, raw, orientation, folder, supports_allowed=False, all_wall=False):
    assert not supports_allowed
    source = folder / "source.stl"
    source.write_bytes(raw)
    project, settings, refs, bounds = create_project(source,folder,role,orientation,False)
    if all_wall:
        # Eliminate internal bridge-over-infill on small prismatic parts with
        # adjacent perimeters rather than filling fit bores or adding support.
        settings["wall_loops"]="30"
        updated=folder/"all-wall.3mf"
        with ZipFile(project) as original, ZipFile(updated,"w",ZIP_DEFLATED) as copy:
            for member in original.infolist():
                raw_member=original.read(member)
                if member.filename=="Metadata/project_settings.config":
                    raw_member=json.dumps(settings).encode("utf-8")
                copy.writestr(member,raw_member)
        project=updated
    assert settings["enable_support"] == "0"
    output = folder / "sliced.3mf"
    exe = INSTALL / "bambu-studio.exe"
    command = [str(exe),"--debug","2","--arrange","0","--slice","0","--export-3mf",str(output),str(project)]
    with (folder / "slice.log").open("wb") as log:
        process = subprocess.run(command,cwd=folder,stdout=log,stderr=subprocess.STDOUT,
            env=dict(os.environ,TEMP=str(folder),TMP=str(folder)),timeout=140,creationflags=subprocess.CREATE_NO_WINDOW)
    row = {"role":role,"orientation":orientation,"source_sha256":sha(raw),"placed_bounds_mm":bounds,
           "slicer_version_settings":settings["version"],"profile_bindings":refs,"returncode":process.returncode,
           "enable_support":settings["enable_support"],"process":{k:settings[k] for k in ("layer_height","wall_loops","brim_width","brim_type","printer_settings_id","filament_settings_id")}}
    if process.returncode or not output.exists():
        lines = (folder/"slice.log").read_text(encoding="utf-8",errors="replace").splitlines()
        return dict(row,status="slicer rejected",log_tail=lines[-20:])
    with ZipFile(output) as z:
        p,=ET.fromstring(z.read("Metadata/slice_info.config")).findall("plate")
        metadata={v.get("key"):v.get("value") for v in p.findall("metadata")}
        warnings=[v.attrib for v in p.findall("warning")]
        nozzles=[v.attrib for v in p.findall("nozzle")]
        paths=inspect_gcode(z.read("Metadata/plate_1.gcode"))
        applied=json.loads(z.read("Metadata/project_settings.config"))
        assert applied["enable_support"]=="0"
        assert metadata["outside"]=="false" and metadata["support_used"]=="false"
        assert nozzles and all(n["extruder_id"]=="1" for n in nozzles)
        assert paths["support_xy_moves"]==0 and paths["layers"]>0 and paths["first_model_layer_features"]
        assert float(metadata["weight"]) > 0 and float(metadata["prediction"]) > 0
        thumb=z.read("Metadata/plate_1.png")
    geometry=verify_sliced_geometry(project,output)
    assert geometry["passed"]
    pic=WORK/"previews"/(role+"-"+orientation.replace(" ","-")+".png")
    pic.parent.mkdir(exist_ok=True)
    pic.write_bytes(thumb)
    return dict(row,status="zero-support slice",warnings=warnings,geometry=geometry,toolpaths=paths,
                estimate_g=float(metadata["weight"]),estimate_s=int(metadata["prediction"]),
                preview=str(pic.relative_to(WORK)),sliced_sha256=sha(output.read_bytes()))

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--native-index")
    p.add_argument("--all-wall",action="store_true")
    p.add_argument("--role",action="append",default=[])
    args=p.parse_args()
    specs=[]
    if args.native_index:
        index_path=WORK/args.native_index
        index=json.loads(index_path.read_text())
        for role, row in index["print_parts"].items():
            raw=(WORK/row["stl"]["file"]).read_bytes()
            assert sha(raw)==row["stl"]["sha256"]
            specs.append((role,raw,row["orientations"]))
        dest=index_path.parent/(index_path.stem+("-all-wall-slices.json" if args.all_wall else "-support-free-slices.json"))
    else:
        index_path=STUDY/"DS10-export-register.json"
        index=json.loads(index_path.read_text())
        for row in index["rows"]:
            role=row["role"]
            if role.startswith("bearing-reference"):
                continue
            if row["side"]=="right":
                role="right-"+role
            ref=next(v for v in row["files"] if v["format"]=="STL")
            specs.append((role,payload(ref),ALTERNATES.get(role,[PLANS[role][0]])))
        dest=WORK/("DS10-selected-all-wall-slices.json" if args.all_wall else "DS10-zero-support-orientations.json")
    if args.role:
        specs=[row for row in specs if row[0] in args.role]
        assert {row[0] for row in specs}==set(args.role)
    assert specs
    assert not dest.exists()
    result={"source_index":str(index_path),"source_index_sha256":sha(index_path.read_bytes()),
        "method":"Exact native STL, rigid manufacturing placement, local Bambu 0.4 mm X2D main nozzle. Supports disabled and emitted support paths checked. Bridge and floating-shell flags retained. Physical print and qualification remain pending.",
        "slicer_exe_sha256":sha((INSTALL/"bambu-studio.exe").read_bytes()),
        "slicer_engine_sha256":sha((INSTALL/"BambuStudio.dll").read_bytes()),
        "physical_print":False,"printer_submission":False,"results":[],"run_complete":False}
    for role, raw, options in specs:
        for orientation in options:
            with tempfile.TemporaryDirectory(dir=WORK,prefix="plate-") as name:
                folder=Path(name).resolve()
                assert folder.parent==WORK.resolve()
                try:
                    record=slice_one(role,raw,orientation,folder,all_wall=args.all_wall)
                except Exception as e:
                    log=folder/"slice.log"
                    record={"role":role,"orientation":orientation,"status":"inspection error","error":repr(e),
                            "log_tail":log.read_text(encoding="utf-8",errors="replace").splitlines()[-12:] if log.exists() else []}
                result["results"].append(record)
                print(role,orientation,record["status"],
                    {k:len(v) for k,v in record.get("toolpaths",{}).get("flagged_layers",{}).items()},record.get("error",""),flush=True)
            dest.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    result["run_complete"]=True
    dest.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    main()
