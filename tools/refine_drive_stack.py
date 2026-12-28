"""Append DS3 corrections to a pinned saved DS2; never changes its source.

Prepare/review this script without running native CAD. Execution requires the
operator-supplied frozen DS2 report and project SHA256 values. No GUI is used.
Closed exports are independently replayed; chassis/hardware Common checks are
separate verifier scopes and no physical or strength release is inferred here.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import re
import sys
import time
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE, find_base64
from inspect_wheel_mount_local import Inspector
from inspect_wheel_nut_envelopes import hex_prism as small_hex
from refine_indoor_wheel import cylinder_z
from design_organic_wheel import mesh_review
from finish_organic_wheel_hardware import compact_native_stl

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "design/drive-stack-redesign-2026-10-18"
NATIVE = OUT / "native"
REPORT = OUT / "native-DS3.json"
HANDOFF = OUT / "native-DS3-export-handoff.json"
DEST = NATIVE / "Roller-300-DS3-6906-rotating-hub.limo"
CANONICAL = ROOT / "Roller-300.nbcad"
CANONICAL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
MAX_BYTES = 64 * 1024 * 1024
MAX_REPORT = 2 * 1024 * 1024
PART_KEYS = {"wheel-pulley", "wheel-core", "rotating-hub", "tread", "tread-ring",
             "inner-spacer", "bearing-housing", "inboard-housing-cap",
             "outboard-housing-cap", "bearing-reference-1", "bearing-reference-2",
             "candidate-frame"}
GEOMETRY = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs",
            "fillets", "chamfers", "holes", "datum_planes", "body_features")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def binding(path):
    path = Path(path).resolve()
    require(path.is_relative_to(ROOT), "Binding escapes repository")
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path),
            "bytes": path.stat().st_size}


def checked_binding(row):
    path = (ROOT / row["path"]).resolve()
    require(path.is_relative_to(ROOT), "Source path escapes repository")
    require(sha(path) == row["sha256"], "Source SHA mismatch: " + row["path"])
    if "bytes" in row:
        require(path.stat().st_size == row["bytes"], "Source byte count mismatch")
    return path


def study_bytes():
    return sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())


def write_bytes(path, data, replace=False):
    require(replace or not path.exists(), "Refuse output overwrite: " + str(path))
    previous = path.stat().st_size if path.exists() else 0
    require(study_bytes() - previous + len(data) <= MAX_BYTES, "Study64MiB ceiling")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def write_json(path, value, replace=False):
    data = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
    require(len(data) <= MAX_REPORT, "Bounded record ceiling")
    write_bytes(path, data, replace)


def native_save(client):
    payload = client.call("cad_project_model", {})["value"]
    model = json.loads(payload)
    manifest = {"application":"Limo CAD", "application_version":"0.2.2", "container_version":1,
        "format":"limo-cad-project", "model":"model.json", "model_schema_version":model["schema_version"],
        "saved_at":datetime.now(timezone.utc).isoformat()}
    stream = io.BytesIO()
    with zipfile.ZipFile(stream,"w",zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("manifest.json",json.dumps(manifest,indent=2))
        archive.writestr("model.json",payload)
    write_bytes(DEST,stream.getvalue())
    return model


def metadata(value, key=""):
    """Retain warnings/status, replacing encoded output rather than logging it."""
    if isinstance(value, dict):
        return {k: metadata(v, k) for k, v in value.items()}
    if isinstance(value, list):
        require(len(value) <= 256, "Unexpected unbounded export metadata list")
        return [metadata(v, key) for v in value]
    if isinstance(value, str) and len(value) > 1024:
        try:
            parsed = json.loads(value)
        except ValueError:
            parsed = None
        if isinstance(parsed, (dict, list)):
            return {"parsed_JSON_text": metadata(parsed)}
        if ("base64" in key.lower() or key.lower() in {"data", "blob"}
                or re.fullmatch(r"[A-Za-z0-9+/=\r\n]+", value)):
            return {"encoded_characters": len(value),
                    "encoded_text_sha256": hashlib.sha256(value.encode()).hexdigest()}
        return {"characters": len(value), "text": value[:8192],
                "complete_text_retained": len(value) <= 8192,
                "text_sha256": hashlib.sha256(value.encode()).hexdigest()}
    return value


def warning_values(value, location=""):
    found = []
    if isinstance(value, dict):
        for key, item in value.items():
            where = location + "/" + key
            if key.lower() in {"warning", "warnings", "error", "errors"} and item:
                found.append({"location": where, "value": metadata(item)})
            if key.lower() in {"iserror", "failed"} and item is True:
                found.append({"location": where, "value": True})
            if key.lower() in {"status", "state"} and isinstance(item,str) and item.lower() in {"error","failed","warning","invalid","failure"}:
                found.append({"location":where,"value":item})
            found.extend(warning_values(item, where))
    elif isinstance(value, list):
        for i, item in enumerate(value):
            found.extend(warning_values(item, location + f"/{i}"))
    elif isinstance(value, str):
        try:
            parsed = json.loads(value)
        except ValueError:
            parsed = None
        if isinstance(parsed, (dict, list)):
            found.extend(warning_values(parsed, location + "/JSON"))
        elif re.search(r"not a closed|invalid links|export (?:failed|failure)", value, re.I):
            found.append({"location": location, "value": metadata(value)})
    return found


class ReceiptClient(NativeCadClient):
    """Preserve export responses, including complete bounded native errors."""
    last_export = None

    def call(self, tool, arguments=None):
        start = time.monotonic()
        if not tool.startswith("solid_export_"):
            result = super().call(tool, arguments)
        else:
            raw = self._request("tools/call", {"name": tool, "arguments": arguments or {}})
            self.last_export = {"tool": tool, "arguments": arguments,
                                "raw_response_metadata": metadata(raw),
                                "warnings_or_errors": warning_values(raw)}
            require(isinstance(raw, dict), "Native export result is not an object")
            require(not raw.get("isError"), "Native export rejected: " + json.dumps(self.last_export))
            require(not self.last_export["warnings_or_errors"], "Native export warnings: " + json.dumps(self.last_export))
            if raw.get("structuredContent") is not None:
                result = raw["structuredContent"]
            else:
                values = []
                for item in raw.get("content", []):
                    if item.get("type") == "text":
                        try:
                            values.append(json.loads(item["text"]))
                        except ValueError:
                            pass
                require(len(values) == 1, "Expected one structured export result")
                result = values[0]
            require(not warning_values(result), "Structured native export contains a warning")
        if time.monotonic() - start > 3:
            print(f"DS3 native {tool}: {time.monotonic()-start:.1f}s", flush=True)
        return result


def runtime_binding():
    manifest_path = DEFAULT_EXECUTABLE.parent / "runtime-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    require(all(sha(DEFAULT_EXECUTABLE.parent / f["path"]) == f["sha256"]
                for f in manifest["payload"]), "Installed payload/manifest mismatch")
    return {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE),
            "manifest_sha256": sha(manifest_path), "payload_count": len(manifest["payload"]),
            "all_payloads_verified": True}


def true_hex(a, client, record, name, af, lo, hi, x=0, z=123):
    """Native three-strip hex, with sufficiently long strips for large drives."""
    require(af > 0 and hi > lo, "Invalid regular hex dimensions")
    if af <= 12:
        body = small_hex(a, name, af, lo, hi, x, z)
        length = 20
    else:
        # The imported hardware helper's20mm strip cropsAF25.8. Use the same
        # construction with strip length4*AF, exceeding the corner diameter.
        length = 4 * af
        body = None
        for i, angle in enumerate((0, math.pi / 3, -math.pi / 3)):
            strip = a.box(name + f" strip{i}", [-length / 2, lo, 123-af/2],
                          [length, hi-lo, af], angle)
            if body is None:
                body = strip
            else:
                a.combine(body, strip, "intersect")
        a.move(body, [x, 0, z-123])
    _, raw = find_base64(client.call("solid_export_stl", {"body_ids": [body],
        "scope": "definition", "linear_deflection": .01, "angular_deflection": .1}))
    review = mesh_review(raw)
    expected = math.sqrt(3) / 2 * af * af * (hi-lo)
    require(review["connected_components"] == 1 and review["boundary_edge_count"] == 0
            and review["nonmanifold_edge_count"] == 0, "Regular hex is not one closed native solid")
    require(abs(review["absolute_signed_mesh_volume_mm3"]-expected) <= max(.002, expected*2e-5),
            "Regular hex exported volume differs from independent prism formula")
    expected_box = ([x-af/math.sqrt(3), lo, z-af/2], [x+af/math.sqrt(3), hi, z+af/2])
    require(all(abs(actual-ideal) < .0001 for actuals, ideals in
                zip((review["bbox_min_mm"], review["bbox_max_mm"]), expected_box)
                for actual, ideal in zip(actuals, ideals)), "Regular hex bounds differ from intended vertices")
    record["true_hex_receipts"].append({"name": name, "body_id": body,
        "AF_mm": af, "Y_mm": [lo, hi], "center_XZ_mm": [x, z],
        "strip_length_mm": length, "strip_angles_rad": [0, math.pi/3, -math.pi/3],
        "native_export_sha256": hashlib.sha256(raw).hexdigest(), "mesh_review": review,
        "independent_expected_volume_mm3": expected, "native_export_response": client.last_export})
    return body


def clipped_fill(a, target, tool, lo, hi, outer=64, inner=41):
    envelope = a.ring("DS3 fill envelope only", outer, inner, lo, hi)
    a.combine(tool, envelope, "intersect")
    a.combine(target, tool)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-record", type=Path, default=OUT / "native-DS2.json")
    parser.add_argument("--record-sha", required=True)
    parser.add_argument("--source-sha", required=True)
    args = parser.parse_args()
    require(not REPORT.exists() and not HANDOFF.exists() and not DEST.exists(), "DS3 already exists; preserve it")
    require(sha(args.source_record) == args.record_sha, "DS2 report changed")
    donor = json.loads(args.source_record.read_text(encoding="utf-8"))
    source = checked_binding(donor["native_project"])
    require(sha(source) == args.source_sha and donor.get("native_error_count") == 0, "DS2 save/replay binding invalid")
    require(set(donor["parts"]) == PART_KEYS and len(set(donor["parts"].values())) == len(PART_KEYS), "Unexpected DS2 physical roster")
    require(sha(CANONICAL) == CANONICAL_SHA, "Canonical changed")
    for key in ("NM1", "canonical", "README.md", "PLAN.md", "parameters.json", "test-record.json"):
        checked_binding(donor["inputs"][key])
    runtime = runtime_binding()
    require(runtime["sha256"] == donor["native_runtime"]["sha256"]
            and runtime["manifest_sha256"] == donor["native_runtime"]["manifest_sha256"],
            "DS2/DS3 installed build pair differs; coordinate before authoring")
    with zipfile.ZipFile(source) as archive:
        source_text = archive.read("model.json").decode()
    original = json.loads(source_text)
    parts = dict(donor["parts"])
    old_parts = dict(parts)
    r = {"schema_version": 1, "revision": "DS3", "run_complete": False,
        "status": "AUTHORING; physical/strength HOLD", "owner": "Roller-300 /root/indoor_design_audit",
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "output_budget_bytes": MAX_BYTES,
        "inputs": {"source_record": binding(args.source_record), "source_native": binding(source),
                   "canonical": binding(CANONICAL), "authoring_tool": binding(Path(__file__)),
                   "robust_small_hex_helper": binding(ROOT / "tools/inspect_wheel_nut_envelopes.py")},
        "native_runtime": runtime, "parts": parts, "retired_source_parts": {},
        "true_hex_receipts": [], "exports": {}, "operation_receipts": [],
        "hardware": {"wheel_bolt_radius_mm": 37, "housing_bolt_radius_mm": 28.2,
            "housing_axis_angles_degrees": [60, 180, 300], "wheel_axis_angles_degrees": [0,60,120,180,240,300],
            "front_nut_cavity_Y_mm": [103.3,107.6], "rear_nut_cavity_Y_mm": [114.6,118.9],
            "front_nut_Y_mm": [103.3,107.3], "rear_nut_Y_mm": [114.9,118.9],
            "wheel_nut_cavity_Y_mm": [130.9,136.2], "wheel_nut_Y_mm": [131.2,136.2],
            "central_nut_cavity_Y_mm": [65,74], "central_nut_Y_mm": [68,74],
            "central_nut_AF_mm": 10, "housing_nut_AF_mm": 5.5, "wheel_nut_AF_mm": 7,
            "central_M6_screw_nominal_mm": 80, "housing_M3_screw_nominal_mm": 18,
            "wheel_M4_screw_nominal_mm": 16, "central_washer_OD_ID_t_mm": [12,6.4,1.6],
            "central_button_head_D_h_mm": [10.5,3.3], "central_washer_seat_Y_mm": 143.8,
            "central_nominal_underhead_Y_mm": 145.4, "central_nominal_tip_Y_mm": 65.4,
            "central_washer_thickness_range_mm":[1.4,1.8],
            "central_maximum_underhead_Y_mm":145.6, "central_maximum_head_end_Y_mm":148.9,
            "housing_front_underhead_Y_mm":92.1, "housing_rear_underhead_Y_mm":130.2,
            "housing_front_tip_Y_mm":110.1, "housing_rear_tip_Y_mm":112.2,
            "housing_front_rod_channel_Y_mm":[93.8,110.8], "housing_rear_rod_channel_Y_mm":[111.5,128.5],
            "housing_opposed_nominal_tip_gap_mm":2.1,
            "wheel_underhead_Y_mm":145.3, "wheel_tip_Y_mm":129.3,
            "nut_plan": "DIN985 nyloc M6/M3/M4; nominal envelopes, actual nylon engagement/tip tolerances remain physical gates",
            "inner_race_contact_OD_mm":33.5, "pulley_land_Y_mm":[93.6,94],
            "spacer_OD_ID_Y_mm":[33.5,30.3,103,119], "outboard_shoulder_Y_mm":[128,133.2],
            "housing_OD_mm":64, "cap_OD_ID_mm":[64,41], "frame_aperture_D_mm":66,
            "housing_front_cap_Y_mm":[90.3,93.9], "housing_rear_cap_Y_mm":[128.4,132],
            "male_hex_AF_Y_mm":[25.5,80,94.2], "female_hex_AF_Y_mm":[25.8,78,94.1],
            "nominal_hex_tip_gap_mm":2, "round_journal_relief_D_Y_mm":[30.3,92,94.2],
            "effective_hex_engagement_Y_mm":[80,92],
            "calibrated_inner_spacer_length_required":True,
            "gap_does_not_qualify_bearing_preload_or_wrong_spacer":True,
            "actual_hardware_or_selected_QJZ_seal_faces_qualified":False},
        "module_Common_checks": "NOT RUN here; independent module/hardware/chassis verifiers required",
        "physical_fit_qualified": False, "strength_qualified": False, "print_release": False}

    def checkpoint():
        write_json(REPORT, r, replace=REPORT.exists())

    checkpoint()
    try:
        with ReceiptClient(timeout_seconds=360) as c:
            print("DS3: load pinned DS2 in owned authoring helper", flush=True)
            loaded = c.call("cad_load_project_model", {"model_json": source_text})
            require(not loaded["scene"]["errors"], "DS2 native replay errors")
            a = Inspector(c); a.ids = {b["id"] for b in a.bodies()}
            require(set(parts.values()) <= a.ids, "Source parts missing on replay")
            c.call("cad_set_document_name", {"name":"Roller-300 DS3 corrected6906 support - PHYSICAL HOLD"})
            pulley, rotor, wheel, housing, frame = [parts[k] for k in
                ("wheel-pulley","rotating-hub","wheel-core","bearing-housing","candidate-frame")]
            print("DS3: rebuild female drive and central locknut receiving geometry", flush=True)
            a.combine(pulley,a.ring("DS3 fill old female hex",38,0,78,94))
            a.combine(pulley,a.ring("DS3 fill old M6 cell",13,0,65.25,74))
            a.combine(pulley,true_hex(a,c,r,"DS3 true female AF25.8",25.8,78,94.1),"cut")
            a.combine(pulley,true_hex(a,c,r,"DS3 true M6 AF10.3",10.3,65,74),"cut")
            a.bore(pulley,"DS3 central M6 through",6.6,64.9,94.2)
            a.bore(pulley,"DS3 round journal relief prevents clamp bypass",30.3,92,94.2)
            a.combine(pulley,a.ring("DS3 trim inner-race land to33.5",44,33.5,93.8,94.2),"cut")
            r["operation_receipts"].append({"role":"pulley","target":pulley,
                "female_AF_Y":[25.8,78,94.1],"M6_AF_Y":[10.3,65,74],"contact_OD":33.5})
            print("DS3: rebuild male axle and continuous center bore", flush=True)
            a.combine(rotor,a.box("DS3 remove old male below94",[-40,60,83],[80,34,80]),"cut")
            male=true_hex(a,c,r,"DS3 true male AF25.5 gap2",25.5,80,94.2)
            a.bore(male,"DS3 male complete central bore",8,77,147)
            a.combine(rotor,male)
            a.combine(rotor,a.ring("DS3 trim axial inner-race shoulder",60,33.5,128,133),"cut")
            # Fill all six legacyPCD33 rotor holes/cells by rebuilding the full
            # flange, then add the longer nut-support annulus outside the cap.
            a.combine(rotor,a.ring("DS3 full86mm coupling flange",86,8,133,138))
            a.combine(rotor,a.ring("DS3 M4nyloc entry annulus",86,65,131,133.2))
            # Clear the enlarged flange in the existing root backing. Main wheel
            # hub begins138, the intended mating plane, so stop this cut there.
            a.combine(wheel,a.ring("DS3 root backing flange clearance",87,81,131.9,138),"cut")
            a.combine(wheel,a.ring("DS3 restore exact inboard tread stop",244,235.2,110,111.2))
            for i in range(6):
                angle=i*math.pi/3
                oldx,oldz=33*math.cos(angle),123-33*math.sin(angle)
                a.combine(wheel,a.ring(f"DS3 fill old wheel hole{i}",8.4,0,138,146.8,(oldx,oldz)))
                x,z=37*math.cos(angle),123-37*math.sin(angle)
                a.combine(rotor,true_hex(a,c,r,f"DS3 M4nyloc AF7.4 cell{i}",7.4,130.9,136.2,x,z),"cut")
                a.bore(rotor,f"DS3 M4flange through{i}",4.4,130.8,138.3,x,z)
                a.bore(wheel,f"DS3 wheel M4through{i}",4.4,137.9,147,x,z)
                a.bore(wheel,f"DS3 wheel M4head{i}",8,145.3,147,x,z)
            a.bore(rotor,"DS3 FINAL continuous D8 bore after ALL rotor unions",8,77,147)
            # Old spacer retained in history/source views; fresh complete ring
            # avoids changing the radial bore or claiming old mass evidence.
            parts["inner-spacer"]=a.ring("DS3 inner-race spacer33.5",33.5,30.3,103,119)
            r["retired_source_parts"]["inner-spacer"]=old_parts["inner-spacer"]
            print("DS3: enlarge housing and rebuild cap/nut interfaces", flush=True)
            # Positive0.2mm overlap with the oldOD60 shell, never a tangent join.
            a.combine(housing,a.ring("DS3 housing OD64 reinforcement",64,59.6,93.9,128.4))
            for i in range(3):
                angle=(i+.5)*2*math.pi/3
                x,z=26.3*math.cos(angle),123-26.3*math.sin(angle)
                for end,lo,hi,clo,chi in [("front",103.8,106.6,93.9,110),("rear",115.7,118.5,113,128.4)]:
                    clipped_fill(a,housing,a.ring(f"DS3 fill old {end} channel{i}",4,0,clo,chi,(x,z)),clo,chi)
                    clipped_fill(a,housing,a.ring(f"DS3 fill old {end} hex{i}",8.2,0,lo,hi,(x,z)),lo,hi)
                    entry=a.box(f"DS3 fill old {end} radial entry{i}",[25.8,lo,119.9],[8,hi-lo,6.2],angle)
                    clipped_fill(a,housing,entry,lo,hi)
            front=a.ring("DS3 stationary front cap64",64,41,90.3,93.9)
            back=a.ring("DS3 stationary rear cap64",64,41,128.4,132)
            parts["inboard-housing-cap"],parts["outboard-housing-cap"]=front,back
            for role in ("inboard-housing-cap","outboard-housing-cap"):
                r["retired_source_parts"][role]=old_parts[role]
            for i in range(3):
                angle=(i+.5)*2*math.pi/3
                x,z=28.2*math.cos(angle),123-28.2*math.sin(angle)
                for cap,lo,hi,hlo,hhi in [(front,90.2,94,90.2,92.1),(back,128.3,132.1,130.2,132.1)]:
                    a.bore(cap,f"DS3 cap{cap} screw{i}",3.4,lo,hi,x,z)
                    a.bore(cap,f"DS3 cap{cap} head{i}",6.4,hlo,hhi,x,z)
                a.bore(housing,f"DS3 front M3channel{i}",3.4,93.8,110.8,x,z)
                a.bore(housing,f"DS3 rear M3channel{i}",3.4,111.5,128.5,x,z)
                for end,lo,hi in [("front",103.3,107.6),("rear",114.6,118.9)]:
                    a.combine(housing,true_hex(a,c,r,f"DS3 {end} M3nyloc AF6.05 cell{i}",6.05,lo,hi,x,z),"cut")
                    entry=a.box(f"DS3 {end} M3 radial entry{i}",[27.7,lo,119.9],[8.3,hi-lo,6.2],angle)
                    a.combine(housing,entry,"cut")
            # Final frame match follows aperture enlargement, never the oldD46
            # endwall. Recut every foot void after every new housing union.
            a.bore(frame,"DS3 left housing aperture66",66,89,105.2)
            a.bore(frame,"DS3 right housing aperture66",66,-105.2,-89)
            a.combine(housing,frame,"cut",keep=True)
            for x in (-19,19):
                for y in (57.5,92.5):
                    a.combine(housing,cylinder_z(a,f"DS3 M4foot through{x} {y}",4.4,39,70,x,y),"cut")
                    lo=14.6 if x>0 else -29.1
                    a.combine(housing,a.box(f"DS3 nyloc entry{x} {y}",[lo,y-3.7,55.3],[14.5,7.4,5.6]),"cut")
                    lo=12.85 if x>0 else -29.1
                    a.combine(housing,a.box(f"DS3 topwasher entry{x} {y}",[lo,y-6.2,54.5],[16.25,12.4,1.3]),"cut")
            r["operation_receipts"].append({"role":"four-feet final void recuts","axes_XY_mm":[[x,y]for x in(-19,19)for y in(57.5,92.5)],
                "through_D_Z":[4.4,39,70],"nyloc_Y_width_Z":[7.4,55.3,60.9],"washer_Y_width_Z":[12.4,54.5,55.8],"side_exit_abs_X_mm":29.1})
            for name,ids,pos,target in [
                ("30 DS3 corrected6906 complete",list(parts.values()),[320,390,300],[0,105,123]),
                ("31 DS3 stationary housing and captive nuts",[housing,front,back,frame],[240,280,230],[0,100,100]),
                ("32 DS3 axle and wheel coupling",[rotor,wheel,pulley],[260,330,250],[0,123,123]),
                ("33 DS3 bearing inner stack",[rotor,pulley,parts["inner-spacer"],parts["bearing-reference-1"],parts["bearing-reference-2"]],[210,270,230],[0,110,123])]:
                c.call("upsert_named_view",{"name":name,"visible_body_ids":ids,
                    "camera":{"position":pos,"target":target,"up":[0,0,1]}})
            saved=native_save(c)
            require(saved["views"][:len(original["views"])]==original["views"],"Source view objects changed")
            for table in GEOMETRY:
                require(saved[table][:len(original[table])]==original[table],"Source geometry prefix changed: "+table)
            for key in ("definitions","occurrences"):
                before=original["assembly"]["component_structure"][key]
                require(saved["assembly"]["component_structure"][key][:len(before)]==before,"Source component identities/poses changed")
            history=original["document"]["history"]["features"]
            require(saved["document"]["history"]["features"][:len(history)]==history,"Source history prefix changed")
            r["native_project"]=binding(DEST)
            r["source_view_count_preserved"]=len(original["views"])
            r["new_views"]=[v["name"]for v in saved["views"][len(original["views"]):]]
            r["native_feature_count"]=len(saved["document"]["history"]["features"])
            r["native_error_count"]=c.call("cad_compare_solids",{})["error_count"]
            require(r["native_error_count"]==0,"DS3 replay errors")
            r["native_body_feature_suffix"]=saved["body_features"][len(original["body_features"]):]
            r["status"]="SAVED; independent closed exports pending; no clearance claim"
            checkpoint()
        # Independent process, loading the SAVED archive. Author-session cached
        # geometry is not substituted for a fresh replay/export receipt.
        require(runtime_binding()==runtime,"Installed runtime changed before independent replay")
        with ReceiptClient(timeout_seconds=360) as c:
            with zipfile.ZipFile(DEST) as archive:
                final_text=archive.read("model.json").decode()
            loaded=c.call("cad_load_project_model",{"model_json":final_text})
            require(not loaded["scene"]["errors"],"Independent DS3 replay failed")
            snapshot=json.loads(c.call("cad_project_model",{})["value"])
            require(snapshot["views"]==saved["views"],"Fresh replay changed saved view objects")
            r["independent_replay"]={"fresh_owned_process":True,"source_saved_sha256":sha(DEST),
                "feature_count":len(snapshot["document"]["history"]["features"]),
                "view_count":len(snapshot["views"]),"error_count":c.call("cad_compare_solids",{})["error_count"]}
            for role,body in parts.items():
                print("DS3 independent closed export: "+role,flush=True)
                response=c.call("solid_export_stl",{"body_ids":[body],"scope":"definition","linear_deflection":.03,"angular_deflection":.15})
                export_meta=c.last_export
                _,raw=find_base64(response);binary,serialization=compact_native_stl(raw)
                review=mesh_review(binary)
                r["exports"][role]={"body_id":body,"mesh_review":review,"serialization":serialization,
                    "STL_native_response":export_meta}
                checkpoint()
                require(review["connected_components"]==1 and review["boundary_edge_count"]==0
                        and review["nonmanifold_edge_count"]==0,"DS3 invalid/disconnected native mesh: "+role)
                path=NATIVE/("DS3-"+role+".stl");write_bytes(path,binary)
                r["exports"][role]["STL"]=binding(path)
                response=c.call("solid_export_step",{"body_ids":[body]})
                r["exports"][role]["STEP_native_response"]=c.last_export
                _,step=find_base64(response);path=NATIVE/("DS3-"+role+".step");write_bytes(path,step)
                r["exports"][role]["STEP"]=binding(path);checkpoint()
            require(r["independent_replay"]["error_count"]==0,"Independent replay error count")
        require(sha(source)==args.source_sha and sha(args.source_record)==args.record_sha,"DS2 inputs changed during authoring")
        require(sha(CANONICAL)==CANONICAL_SHA,"Canonical changed during authoring")
        require(sha(DEST)==r["native_project"]["sha256"],"DS3 saved file changed during exports")
        r["run_complete"]=True
        r["status"]="AUTHORING AND INDEPENDENT CLOSED EXPORTS COMPLETE; module/hardware/chassis and physical/strength HOLD"
        r["source_saved_file_unchanged"]=True;r["canonical_saved_file_unchanged"]=True
        checkpoint()
        handoff={k:r[k]for k in("revision","status","native_project","parts","hardware","exports","native_runtime",
            "native_feature_count","native_error_count","source_view_count_preserved","new_views","retired_source_parts",
            "independent_replay","physical_fit_qualified","strength_qualified","print_release")}
        handoff.update({"schema":"roller300.drive-stack-export-handoff.v1","run_complete":True,
            "source_record":binding(REPORT),"source_native":binding(source),"source_DS2_record":binding(args.source_record),
            "authoring_tool":binding(Path(__file__)),"scope":"Frozen handoff for independent native verification; not a fit/strength release"})
        write_json(HANDOFF,handoff)
    except BaseException as error:
        r["status"]="INCOMPLETE/REJECTED DS3; no clearance or print release"
        r["error"]={"type":type(error).__name__,"text":str(error)[:24000]}
        if "c" in locals() and c.last_export:
            r["last_native_export_response"]=c.last_export
        checkpoint()
        raise
    print(json.dumps({"handoff":binding(HANDOFF),"native_project":r["native_project"],"export_count":len(r["exports"])}),flush=True)


if __name__ == "__main__":
    main()
