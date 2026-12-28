"""Read-only drive-stack hardware envelopes and complete hardware-to-part closure.

Execution requires a frozen final handoff and explicit root authorization outside
this program. Never saves a CAD project, changes the source or touches a GUI.
Shared certified native enclosures are the only broad-phase culling oracle.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import sys
import zlib

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from inspect_wheel_mount_local import Inspector
from inspect_wheel_nut_envelopes import hex_prism
from refine_indoor_wheel import cylinder_z
from verify_drive_stack_chassis import (
    Audit, ROLES, GEOMETRY, IDENTITY, STUDY, ROOT, bound_path, bind, sha,
    project, canonical_json, box_certificate, replay, need,
)

TARGET_ROLES = (*ROLES, "candidate-frame")
RECORD_BUDGET = 2 * 1024 * 1024
STUDY_BUDGET = 64 * 1024 * 1024
SOURCES = {
    "ISO7380-1_internal_hex_reference": "https://eshop.wurth.be/Product-categorieen/ISO-7380-1-roestvast-staal-A4-blank/31033511180204.cyid/3103.cgid/nl/NL/EUR/",
    "DIN934_plain_nut_reference": "https://eshop.wuerth.de/Product-categories/DIN-934-stainless-steel-A2-plain/14013512120105.cyid/1401.cgid/en/US/EUR/",
    "DIN985_nyloc_dimensions": "https://www.shanghaimetal.com/non_metal_insert_lock_nuts-2045.htm",
    "DIN985_nyloc_supplier_maxima": "https://www.westfieldfasteners.co.uk/Datasheets/Nut_HexNy_M.pdf",
    "M6_standard_metal_washer": "https://marketplacemedia.witglobal.net/source/marketplace/stmedia/wuerth/documents/documents/std.lang.all/29208639.pdf",
    "M4_wide_washer_reference": "https://us.pts-uk.com/products/washers/large-diameter-flat-washers-200hv-iso7093/metric-304/a709304",
    "ISO7380-1_dimensions_and_length_tolerances": "https://www.westfieldfasteners.co.uk/Standards/ScrewBolt_SHBtn_M.html",
    "ISO7089_M6_washer_maxima": "https://www.westfieldfasteners.co.uk/Standards/Washer_ISO7089_M.html",
    "M3x18_ISO7380_nonflange_catalogue": "https://www.westfieldfasteners.co.uk/Bolts-Screws-Metric/A2-Hex-Round-Head-Screw-M3x18mm.html",
    "M6x80_ISO7380_1_finished_catalogue": "https://eshop.wurth.nl/-/009801680.sku/en/US/EUR/www.wurth.nl/qr/",
    "ISO7380_1_head_maxima": "https://www.aspenfasteners.com/content/pdf/Metric_ISO_7380_spec.pdf",
}


def mirrored_bounds(bounds):
    """Exact AABB under180Z around(0,0,123):(-X,-Y,Z)."""
    low,high=bounds
    return [[-high[0],-high[1],low[2]],[-low[0],-low[1],high[2]]]


def axial_box(axis, lo, hi, radius, x, z=123):
    if axis == "Y":
        return [[x-radius, lo, z-radius], [x+radius, hi, z+radius]]
    return [[x-radius, z-radius, lo], [x+radius, z+radius, hi]]


def circle_axes(radius, angles):
    return [[radius*math.cos(math.radians(v)), 123-radius*math.sin(math.radians(v))] for v in angles]


def definitions():
    """Reviewed maxima/union envelopes; hardware is not a thread model."""
    rows = []
    def add(name, kind, axis, lo, hi, *, diameter=None, inner=0, af=None,
            x=0, z=123, head=None, radial_sweep=None, mode="seated"):
        row = {"name": name, "kind": kind, "axis": axis, "interval_mm": [lo, hi],
               "x_mm": x, "second_center_mm": z, "mode": mode}
        if diameter is not None: row.update(diameter_mm=diameter, inner_mm=inner)
        if af is not None: row["AF_mm"] = af
        if head: row["head"] = head
        if radial_sweep: row["radial_sweep"] = radial_sweep
        rows.append(row)
    for i, (x, y) in enumerate([(-19,57.5),(19,57.5),(-19,92.5),(19,92.5)], 1):
        add(f"mount{i}-M4x25", "screw", "Z", 42.4, 68.2, diameter=4, x=x,z=y,
            head={"diameter_mm":7,"interval_mm":[38.4,42.6]})
        add(f"mount{i}-upper-wide-washer", "ring", "Z",54.5,55.6,diameter=12,inner=4.3,x=x,z=y)
        add(f"mount{i}-lower-wide-washer", "ring", "Z",42.4,43.5,diameter=12,inner=4.3,x=x,z=y)
        add(f"mount{i}-M4-nyloc-union", "hex", "Z",55.4,60.6,af=7,x=x,z=y)
    for i,(x,z) in enumerate(circle_axes(37,[0,60,120,180,240,300]),1):
        add(f"wheel{i}-M4x16", "screw","Y",128.7,145.3,diameter=4,x=x,z=z,
            head={"diameter_mm":7.6,"interval_mm":[145.3,147.5]})
        add(f"wheel{i}-M4-nyloc", "hex","Y",131.2,136.2,af=7,x=x,z=z)
        add(f"wheel{i}-M4-nut-axial-entry", "hex","Y",125,136.2,af=7,x=x,z=z,mode="route")
    add("central-M6x80", "screw","Y",64.6,145.6,diameter=6,
        head={"diameter_mm":10.5,"interval_mm":[145.2,148.9]})
    add("central-M6-standard-washer", "ring","Y",143.8,145.6,diameter=12,inner=6.4)
    add("central-M6-nyloc", "hex","Y",68,74,af=10)
    add("central-M6-nut-axial-entry", "hex","Y",60,74,af=10,mode="route")
    for i,(x,z) in enumerate(circle_axes(28.2,[60,180,300]),1):
        for side,low,high,head,nut in [
            ("front",92.1,110.7,[90.45,92.1],[103.3,107.3]),
            ("rear",111.6,130.2,[130.2,131.85],[114.9,118.9]),
        ]:
            add(f"housing-{side}{i}-M3x18", "screw","Y",low,high,diameter=3,x=x,z=z,
                head={"diameter_mm":5.7,"interval_mm":head})
            add(f"housing-{side}{i}-M3-nyloc", "hex","Y",*nut,af=5.5,x=x,z=z)
            if side=="front" and i==1:
                angle=math.pi/3
                start=[28.2*math.cos(angle),123-28.2*math.sin(angle)]
                finish=[start[0]-22*math.sin(angle),start[1]-22*math.cos(angle)]
                add("housing-front1-nut-tangential-entry","hex-linear-sweep","Y",*nut,af=5.5,
                    mode="route")
                rows[-1]["path_sweep"]={"start_center_XZ_mm":start,"end_center_XZ_mm":finish,
                    "global_hex_orientation_degrees":0,"continuous_path":"one straight leg, reverse for insertion",
                    "authoring_coordinates":{"axis_angle_degrees":60,"seated_r_t_mm":[28.2,0],
                        "outside_r_t_mm":[28.2,-22],"mouth_r_mm":[24.6,31.8],
                        "mouth_t_mm":[-25,3.1],"Y_mm":[103.3,107.6]}}
            else:
                add(f"housing-{side}{i}-nut-radial-entry", "hex-sweep","Y",*nut,af=5.5,
                    radial_sweep={"start_radius_mm":28.2,"distance_mm":10,"angle_degrees":[60,180,300][i-1]},mode="route")
    need(len(rows)==56 and sum(r["mode"]=="seated" for r in rows)==43,"Witness definition count changed")
    return rows


def axis_ring(a, row, label, diameter, inner, lo, hi):
    if row["axis"] == "Y":
        return a.ring(label,diameter,inner,lo,hi,(row["x_mm"],row["second_center_mm"]))
    body=cylinder_z(a,label,diameter,lo,hi,row["x_mm"],row["second_center_mm"])
    if inner:
        tool=cylinder_z(a,label+" bore",inner,lo-.1,hi+.1,row["x_mm"],row["second_center_mm"])
        a.combine(body,tool,"cut")
    return body


def radial_hex_sweep(a, row):
    spec=row["radial_sweep"];af=row["AF_mm"];lo,hi=row["interval_mm"]
    distance=spec["distance_mm"];mid=spec["start_radius_mm"]+distance/2
    result=None
    for i,angle in enumerate([0,math.pi/3,-math.pi/3]):
        width=af+abs(math.sin(angle))*distance
        strip=a.box(row["name"]+f" Minkowski strip{i}",[-30,lo,123-width/2],[60,hi-lo,width],angle)
        a.move(strip,[mid,0,0])
        if result is None: result=strip
        else: a.combine(result,strip,"intersect")
    a.move(result,[0,0,0],math.radians(spec["angle_degrees"]))
    return result


def linear_sweep_strips(row):
    """Exact hex-plus-line supporting strips, without rotating the nut.

    Minkowski addition retains the hex's three pairs of supporting normals and
    adds the line segment's perpendicular pair. Duplicate normals are harmless.
    """
    path=row["path_sweep"];start,finish=path["start_center_XZ_mm"],path["end_center_XZ_mm"]
    dx,dz=finish[0]-start[0],finish[1]-start[1]
    distance=math.hypot(dx,dz);need(distance>0,"Degenerate linear nut route")
    normals=[(math.sin(theta),math.cos(theta)) for theta in (0,math.pi/3,-math.pi/3)]
    normals.append((-dz/distance,dx/distance))
    radius=row["AF_mm"]/math.sqrt(3)
    vertices=[(radius*math.cos(i*math.pi/3),radius*math.sin(i*math.pi/3)) for i in range(6)]
    return [{"normal_XZ":[nx,nz],"angle_rad":math.atan2(nx,nz),
             "width_mm":2*max(abs(nx*x+nz*z) for x,z in vertices)+abs(nx*dx+nz*dz)}
            for nx,nz in normals]


def linear_hex_sweep(a,row):
    path=row["path_sweep"];start,finish=path["start_center_XZ_mm"],path["end_center_XZ_mm"]
    middle=[(start[i]+finish[i])/2 for i in range(2)]
    lo,hi=row["interval_mm"]
    length=4*(row["AF_mm"]+math.dist(start,finish))
    result=None
    for i,spec in enumerate(linear_sweep_strips(row)):
        width=spec["width_mm"]
        strip=a.box(row["name"]+f" fixed-global support{i}",[-length/2,lo,123-width/2],
                    [length,hi-lo,width],spec["angle_rad"])
        a.move(strip,[middle[0],0,middle[1]-123])
        if result is None:result=strip
        else:a.combine(result,strip,"intersect")
    return result


def construct(a, row):
    lo,hi=row["interval_mm"]
    if row["kind"] in {"screw","ring"}:
        body=axis_ring(a,row,row["name"],row["diameter_mm"],row.get("inner_mm",0),lo,hi)
        if row.get("head"):
            head=row["head"]
            other=axis_ring(a,row,row["name"]+" head",head["diameter_mm"],0,*head["interval_mm"])
            a.combine(body,other)
    elif row["kind"]=="hex-sweep":
        body=radial_hex_sweep(a,row)
    elif row["kind"]=="hex-linear-sweep":
        body=linear_hex_sweep(a,row)
    elif row["axis"]=="Y":
        body=hex_prism(a,row["name"],row["AF_mm"],lo,hi,row["x_mm"],row["second_center_mm"])
    else:
        body=hex_prism(a,row["name"],row["AF_mm"],0,hi-lo,0,123)
        a.call("solid_move_copy",{"body_ids":[body],"translation":{"x":0,"y":0,"z":0},
            "rotation":[math.sqrt(.5),0,0,math.sqrt(.5)],"pivot":{"x":0,"y":0,"z":123},"copy":False})
        a.move(body,[row["x_mm"],row["second_center_mm"],lo-123])
    return body


def expected_bounds(row):
    """Independent extrema for the exact conservative construction."""
    lo,hi=row["interval_mm"];x=row["x_mm"];z=row["second_center_mm"]
    if row["kind"] in {"screw","ring"}:
        rad=row["diameter_mm"]/2
        if row.get("head"):
            rad=max(rad,row["head"]["diameter_mm"]/2)
            lo=min(lo,row["head"]["interval_mm"][0]);hi=max(hi,row["head"]["interval_mm"][1])
        return axial_box(row["axis"],lo,hi,rad,x,z)
    radius=row["AF_mm"]/math.sqrt(3)
    if row["kind"]=="hex-linear-sweep":
        centers=[row["path_sweep"][key] for key in ("start_center_XZ_mm","end_center_XZ_mm")]
    elif row["kind"]=="hex-sweep":
        spec=row["radial_sweep"];angle=math.radians(spec["angle_degrees"])
        centers=[(r*math.cos(angle),123-r*math.sin(angle)) for r in
                 [spec["start_radius_mm"],spec["start_radius_mm"]+spec["distance_mm"]]]
    else: centers=[(x,z)]
    xs=[cx+radius*math.cos(i*math.pi/3) for cx,cz in centers for i in range(6)]
    zs=[cz+radius*math.sin(i*math.pi/3) for cx,cz in centers for i in range(6)]
    if row["axis"]=="Z":
        return [[min(xs),min(zs),lo],[max(xs),max(zs),hi]]
    return [[min(xs),lo,min(zs)],[max(xs),hi,max(zs)]]


def target_poses(model,parts):
    structure=model["assembly"]["component_structure"];answer={}
    identity={"translation":[0,0,0],"rotation":[0,0,0,1]}
    for role in TARGET_ROLES:
        body=parts[role]
        ds=[d for d in structure["definitions"] if body in d["body_ids"]]
        need(len(ds)==1,"Target definition not unique: "+role)
        os=[o for o in structure["occurrences"] if o["component_id"]==ds[0]["id"]]
        need(len(os)==1 and os[0]["parent_occurrence_id"] is None,"Target occurrence not unique/unnested: "+role)
        need(ds[0]["local_coordinate_system"]==identity and os[0]["local_pose"]==identity,"Target moved: "+role)
        answer[role]={"definition":ds[0],"occurrence":os[0]}
    return answer


def check_exports(proof):
    required={"wheel-pulley","wheel-core","rotating-hub","inner-spacer","bearing-housing",
              "inboard-housing-cap","outboard-housing-cap","candidate-frame"}
    need(required <= set(proof["exports"]),"Missing critical native exports")
    answer={}
    for role in sorted(required):
        ex=proof["exports"][role];review=ex["mesh_review"]
        need(ex["body_id"]==proof["parts"][role],"Export role/body differs")
        need(review["connected_components"]==1 and review["boundary_edge_count"]==0
             and review["nonmanifold_edge_count"]==0 and review["triangle_count"]>0,
             "Critical export is not closed/connected: "+role)
        bound_path(ex["STL"])
        answer[role]={"body_id":ex["body_id"],"STL":ex["STL"],"mesh_review":review}
    return answer


def runtime_binding():
    manifest_path=DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
    manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    for row in manifest["payload"]:
        path=(DEFAULT_EXECUTABLE.parent/row["path"]).resolve()
        need(path.is_relative_to(DEFAULT_EXECUTABLE.parent.resolve()) and sha(path)==row["sha256"],
             "Installed native payload differs")
    return {"path":str(DEFAULT_EXECUTABLE),"sha256":sha(DEFAULT_EXECUTABLE),
            "manifest_sha256":sha(manifest_path),"all_payloads_verified":True,
            "payload_count":len(manifest["payload"])}


def hardware_contract():
    return {"wheel_bolt_radius_mm":37,"housing_bolt_radius_mm":28.2,
        "wheel_axis_angles_degrees":[0,60,120,180,240,300],"housing_axis_angles_degrees":[60,180,300],
        "front_nut_Y_mm":[103.3,107.3],"rear_nut_Y_mm":[114.9,118.9],
        "wheel_nut_Y_mm":[131.2,136.2],"central_nut_Y_mm":[68,74],
        "housing_M3_screw_nominal_mm":18,"central_M6_screw_nominal_mm":80,"wheel_M4_screw_nominal_mm":16,
        "central_nut_AF_mm":10,"housing_nut_AF_mm":5.5,"wheel_nut_AF_mm":7,
        "central_washer_OD_ID_t_mm":[12,6.4,1.6],"central_button_head_D_h_mm":[10.5,3.3],
        "central_washer_seat_Y_mm":143.8,"central_nominal_underhead_Y_mm":145.4,
        "central_nominal_tip_Y_mm":65.4,"housing_front_underhead_Y_mm":92.1,
        "housing_rear_underhead_Y_mm":130.2,"housing_front_tip_Y_mm":110.1,
        "housing_rear_tip_Y_mm":112.2,"wheel_underhead_Y_mm":145.3,"wheel_tip_Y_mm":129.3,
        "front_nut_cavity_Y_mm":[103.3,107.6],"rear_nut_cavity_Y_mm":[114.6,118.9],
        "wheel_nut_cavity_Y_mm":[130.9,136.2],"central_nut_cavity_Y_mm":[65,74],
        "housing_front_cap_Y_mm":[90.3,93.9],"housing_rear_cap_Y_mm":[128.4,132]}


def check_hardware_fields(hw):
    need(all(hw.get(k)==v for k,v in hardware_contract().items()),
         "Source-controlled hardware stack differs from reviewed envelope")
    for key,value in {"central_washer_max_t_mm":1.8,"central_max_underhead_Y_mm":145.6,
                      "central_max_outer_head_Y_mm":148.9,"central_washer_t_range_mm":[1.4,1.8]}.items():
        need(key not in hw or hw[key]==value,"Source-declared hardware maximum differs: "+key)
    route=hw.get("front_lower_nut_entry",{})
    expected=next(r for r in definitions() if r["kind"]=="hex-linear-sweep")["path_sweep"]["authoring_coordinates"]
    need(all(route.get(k)==v for k,v in expected.items()) and route.get("nut_Y_mm")==[103.3,107.3]
         and route.get("nut_orientation")=="global regular hex, flats horizontal in XZ",
         "Tangential receiving route differs from reviewed fixed-orientation path")


def self_test():
    """Pure hardware extrema/route checks; never starts CAD or creates files."""
    rows=definitions();by_name={r["name"]:r for r in rows}
    need(len(by_name)==56,"Duplicate witness name")
    need(expected_bounds(by_name["central-M6x80"])==[[-5.25,64.6,117.75],[5.25,148.9,128.25]],
         "M6washer/length-tolerance union lost an extreme")
    need(expected_bounds(by_name["mount1-M4x25"])==[[-22.5,54.0,38.4],[-15.5,61.0,68.2]],
         "Mount washer/length union lost an extreme")
    need(mirrored_bounds([[-22.5,54,38.4],[-15.5,61,68.2]])==[[15.5,-61,38.4],[22.5,-54,68.2]],
         "Right-frame mirror has wrong sign/axis")
    front=by_name["housing-front1-M3x18"];rear=by_name["housing-rear1-M3x18"]
    need(abs(rear["interval_mm"][0]-front["interval_mm"][1]-.9)<1e-12,
         "Opposed housing screw worst-case gap differs")
    # Every outward radial route must cover the loaded hex and translate it
    # without shrinking any vertex. The three defining strip normals are the
    # exact supporting normals of a regular point-up-X hex plus a line segment.
    for row in [r for r in rows if r["kind"]=="hex-sweep"]:
        spec=row["radial_sweep"];af=row["AF_mm"];distance=spec["distance_mm"]
        radius=af/math.sqrt(3)
        for angle in (0,math.pi/3,-math.pi/3):
            half=(af+abs(math.sin(angle))*distance)/2
            for tip in (-distance/2,distance/2):
                for i in range(6):
                    x=tip+radius*math.cos(i*math.pi/3)
                    z=radius*math.sin(i*math.pi/3)
                    need(abs(math.sin(angle)*x+math.cos(angle)*z)<=half+1e-12,
                         "Minkowski strip does not contain a swept hex vertex")
        box=expected_bounds(row)
        need(all(a<=b for a,b in zip(*box)),"Inverted radial-route bounds")
    row=by_name["housing-front1-nut-tangential-entry"]
    start,finish=[row["path_sweep"][k] for k in ("start_center_XZ_mm","end_center_XZ_mm")]
    middle=[(start[i]+finish[i])/2 for i in range(2)]
    radius=row["AF_mm"]/math.sqrt(3)
    strips=linear_sweep_strips(row)
    for center in (start,finish):
        for i in range(6):
            point=[center[0]+radius*math.cos(i*math.pi/3),center[1]+radius*math.sin(i*math.pi/3)]
            for spec in strips:
                need(abs(sum(spec["normal_XZ"][j]*(point[j]-middle[j]) for j in range(2)))
                     <=spec["width_mm"]/2+1e-12,"Tangential sweep shrinks fixed-orientation nut")
    need(abs(finish[0]+4.95255888325765)<1e-9 and abs(finish[1]-87.57808361327883)<1e-9,
         "Tangential path transform/sign differs")
    # Independent mouth support check in the author's local radial/tangent axes.
    for center in (start,finish):
        for i in range(6):
            x=center[0]+radius*math.cos(i*math.pi/3)
            z=center[1]+radius*math.sin(i*math.pi/3)-123
            r=x*.5-z*math.sqrt(3)/2;t=x*math.sqrt(3)/2+z*.5
            need(24.6<=r<=31.8 and -25<=t<=3.1,"Continuous tangent hull exceeds declared mouth")
    fixture=hardware_contract()
    fixture["front_lower_nut_entry"]={**row["path_sweep"]["authoring_coordinates"],
        "nut_Y_mm":[103.3,107.3],"nut_orientation":"global regular hex, flats horizontal in XZ"}
    check_hardware_fields(fixture)
    for key,value in (("central_washer_OD_ID_t_mm",[12,6.4,2]),
                      ("central_washer_max_t_mm",2),("central_button_head_D_h_mm",[13.6,3.3]),
                      ("housing_front_underhead_Y_mm",92.2),("wheel_tip_Y_mm",128.9)):
        bad={**fixture,key:value}
        try:check_hardware_fields(bad)
        except RuntimeError:pass
        else:raise AssertionError("Accepted stale hardware-stack witness: "+key)
    bad={**fixture,"front_lower_nut_entry":{**fixture["front_lower_nut_entry"],"outside_r_t_mm":[28.2,22]}}
    try:check_hardware_fields(bad)
    except RuntimeError:pass
    else:raise AssertionError("Accepted wrong-sign tangential path")
    print(json.dumps({"pure_hardware_checks":"PASS","stale_stack_and_route_mutations_rejected":6,
                     "left_witnesses":56,"mirrored_frame_witnesses":56,"pairs":728,"native_CAD_started":False}))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof",type=Path)
    parser.add_argument("--expected-proof-sha256")
    parser.add_argument("--expected-shared-audit-sha256")
    parser.add_argument("--revision",default="DS4")
    parser.add_argument("--output",type=Path,default=STUDY/"native-DS4-hardware.json")
    parser.add_argument("--timeout-seconds",type=float,default=300)
    parser.add_argument("--self-test",action="store_true")
    args=parser.parse_args()
    if args.self_test:
        self_test();return
    need(args.revision=="DS4","Only the reviewed final DS4 hardware contract is supported")
    need(args.proof and args.expected_proof_sha256 and args.expected_shared_audit_sha256,
         "Explicit frozen handoff and shared-audit pins required")
    proof_path=args.proof.resolve();output=args.output.resolve()
    need(proof_path.is_relative_to(STUDY) and sha(proof_path)==args.expected_proof_sha256,"Frozen handoff changed")
    need(output.parent==STUDY and output.suffix==".json" and not output.exists(),"Existing/out-of-scope output")
    shared=ROOT/"tools/verify_drive_stack_chassis.py"
    need(sha(shared)==args.expected_shared_audit_sha256,"Shared enclosure/Common implementation changed")
    proof=json.loads(proof_path.read_text(encoding="utf-8"))
    need(proof["run_complete"] is True and proof["revision"]==args.revision,"Completed requested handoff required")
    need(set(proof["parts"])==set(TARGET_ROLES),"Physical target role roster differs")
    parts=proof["parts"];need(len(set(parts.values()))==12,"Duplicate physical target body identity")
    hw=proof["hardware"]
    check_hardware_fields(hw)
    source=bound_path(proof["native_project"]);original,text=project(source)
    exports=check_exports(proof);poses=target_poses(original,parts)
    runtime=runtime_binding()
    need(runtime["sha256"]==proof["native_runtime"]["sha256"]
         and runtime["manifest_sha256"]==proof["native_runtime"]["manifest_sha256"],
         "Author/verifier installed native runtime differs")
    definitions_list=definitions()
    helpers=[Path(__file__),shared,ROOT/"tools/native_cad_client.py",ROOT/"tools/inspect_wheel_mount_local.py",
             ROOT/"tools/inspect_wheel_nut_envelopes.py",ROOT/"tools/design_indoor_wheel.py",ROOT/"tools/refine_indoor_wheel.py",
             ROOT/"tools/check_wheel_mount_common.py",ROOT/"tools/check_wheel_mount_chassis.py",
             ROOT/"tools/check_battery_corridors.py",ROOT/"tools/check_indoor_wheel_integration.py",
             ROOT/"tools/validate_frame_adjustment.py",ROOT/"tools/inspect_wheel_mount.py",
             ROOT/"tools/design_organic_wheel.py"]
    record={"schema":"roller300.drive-stack-hardware-clearance.v1","revision":args.revision,"owner":"/root/tpu_print_review",
        "run_complete":False,"status":"IN PROGRESS; physical HOLD","inputs":{"handoff":bind(proof_path),
        "native_project":bind(source),"helpers":[bind(p) for p in helpers]},
        "source_target_poses":poses,"critical_native_export_gates":exports,"hardware_configuration":hw,"native_runtime":runtime,
        "hardware_dimension_sources":SOURCES,"dimension_scope":"Conservative sharp envelopes, no chamfers or thread model. DIN985nyloc maxima replace earlier plain-nut examples; mount nut5.2mm union covers declared washer-height extremes. M6standard washer covers1.4..1.8mm. All screw lengths use a conservative inspection allowance of +/-0.6mm; this equals the supplier-reference55..90mm row and deliberately exceeds the25/16mm reference rows. The reference table omits18mm, so the chosen18mm allowance remains an explicitly declared envelope, with actual supplier drawing/received measurement still required.",
        "catalogue_feasibility_checked_on":"2026-10-18",
        "finished_catalogue_parts":{"M3x18":{"supplier":"Westfield Fasteners","part":"WF79521","standard":"ISO7380 nonflange internalhex","head_max_D_h_mm":[5.7,1.65]},
            "M6x80":{"supplier":"Wuerth","part":"009801680","standard":"ISO7380-1 A2-070 internalhex","head_D_h_mm":[10.5,3.3],"thread":"partial; exact selected thread runout and received tip still required"}},
        "thread_projection_screen":{"M3x18_minimum_front_rear_mm":[2.2,2.1],
            "M4x16_minimum_beyond_wheel_nyloc_mm":1.3,"M6x80_minimum_beyond_nyloc_mm":1.8,
            "qualified":False,"reason":"Sharp rod envelopes prove clearance only. Actual complete threads, end chamfer and full nylon engagement require supplier drawing or received hardware."},
        "expected_witness_count":56,"expected_seated_count":43,"expected_route_count":13,
        "expected_mirrored_frame_witness_count":56,"expected_left_pair_count":672,"expected_right_frame_pair_count":56,
        "expected_pair_count":728,"physical_target_roles":parts,"witnesses":[],"pairs":[],
        "native_enclosures":[],"native_boolean_ledger":[],"oracle_controls":{},
        "record_budget_bytes":RECORD_BUDGET,"study_budget_bytes":STUDY_BUDGET,
        "physical_fit_qualified":False,"race_face_contact_qualified":False,"preload_qualified":False,
        "strength_qualified":False,"whole_chassis_hardware_qualified":False,"physical_release":"HOLD",
        "right_side_hardware_vs_actual_candidate_frame_qualified":False,
        "right_side_scope":"All56left hardware witnesses are separately copied180Z and checked against the actual single candidate frame. The frame is never assumed symmetric. Right-module internal relationships require the separate chassis verifier's actual180Zpart-copy proof; this hardware record does not duplicate that module matrix.",
        "source_saved":False,"GUI_touched":False,"native_witness_project_saved":False,
        "scope":"All56conservative left seated/entry groups versus exactly12declared module/frame parts (672rows), plus56actual180Zmirror witnesses versus the same actual candidate frame (728rows total). WholeS31retained equipment and other real metal parts are separate. Exact Common required unless both actual source bodies have certified native containing boxes with a positive guarded gap."}
    def save():
        data=(json.dumps(record,indent=2,allow_nan=False)+"\n").encode()
        need(len(data)<RECORD_BUDGET,"Hardware record exceeds2MiB")
        total=sum(p.stat().st_size for p in STUDY.rglob("*") if p.is_file() and p!=output)
        need(total+len(data)<=STUDY_BUDGET,"64MiB aggregate ceiling")
        output.write_bytes(data)
    def record_failure(error):
        record.update(run_complete=False,status="FAILED/INCOMPLETE; no completed hardware certificate",
                      failure={"type":type(error).__name__,"message":str(error)[:2400]})
        save()
    globals()["_record_failure"]=record_failure
    save()
    with NativeCadClient(timeout_seconds=args.timeout_seconds) as client:
        record["owned_native_process_id"]=client._process.pid
        record["native_executable_sha256"]=sha(DEFAULT_EXECUTABLE)
        record["independent_saved_replay"]=replay(client,original,text,args.revision+" hardware")
        audit=Audit(client,record);scene=audit.metrics()
        # Independent contained material control uses the preserved front foot.
        cube=audit.primitive("HW contained positive cube",[-24,55.5,51],[1,1,1])
        positive=audit.boolean(cube,parts["bearing-housing"],"intersect","contained positive control")
        need(positive["native_topology_counts"]=={"faces":6,"edges":12}
             and positive["result_metrics"]["bbox_min"]==[-24,55.5,51]
             and positive["result_metrics"]["bbox_max"]==[-23,56.5,52],"Contained material Common control failed")
        far=audit.primitive("HW disjoint negative cube",[2000,2000,2000],[1,1,1])
        negative=audit.boolean(far,parts["bearing-housing"],"intersect","disjoint negative control")
        need(negative["empty_native_topology"] is True,"Disjoint Common control failed")
        record["oracle_controls"]={"contained_positive_ledger_id":positive["id"],"disjoint_negative_ledger_id":negative["id"],"passed":True}
        scene=audit.metrics()
        for role in TARGET_ROLES:
            audit.certify_box(parts[role],scene[parts[role]])
        save()
        author=Inspector(client);author.ids=set(audit.ids)
        for index,definition in enumerate(definitions_list):
            witness=construct(author,definition);scene=audit.metrics();metric=scene[witness]
            expected=expected_bounds(definition)
            need(all(abs(v-expected[i][j])<.035 for i,k in enumerate(["bbox_min","bbox_max"])
                     for j,v in enumerate(metric[k])),"Native hardware envelope extrema differ: "+definition["name"])
            row={"index":index,"definition":definition,"body_id":witness,
                 "independent_expected_bbox_mm":expected,"actual_native_metrics":metric}
            record["witnesses"].append(row)
            audit.certify_box(witness,metric)
            for role in TARGET_ROLES:
                target=parts[role];pair={"side":"left","witness_index":index,"witness_name":definition["name"],"witness_body_id":witness,
                                       "target_role":role,"target_body_id":target,"qualified":False}
                certificate=None
                if witness in audit.boxes and target in audit.boxes:
                    certificate=box_certificate(audit.boxes[witness],audit.boxes[target])
                if certificate and certificate["margin_qualified"]:
                    pair.update(method="CERTIFIED_NATIVE_ENCLOSURE_GAP",certificate=certificate,qualified=True)
                else:
                    receipt=audit.boolean(witness,target,"intersect",definition["name"]+" vs "+role)
                    pair.update(method="NATIVE_LITERAL_COMMON",native_boolean_ledger_id=receipt["id"],
                                qualified=receipt["empty_native_topology"] is True)
                record["pairs"].append(pair)
                if not pair["qualified"]:
                    print(json.dumps({"FINDING":True,"side":"left","witness":definition["name"],
                                      "target":role,"native_boolean_ledger_id":pair.get("native_boolean_ledger_id")}),flush=True)
            # The candidate frame is one actual global solid. Its right half
            # is screened directly; no frame-symmetry assumption is used.
            right=audit.copy(witness,mirror=True)
            audit.mirrors.append({"role":definition["name"],"left_body_id":witness,"right_body_id":right})
            right_metric=audit.metrics()[right];right_expected=mirrored_bounds(expected)
            need(all(abs(v-right_expected[i][j])<.035 for i,k in enumerate(["bbox_min","bbox_max"])
                     for j,v in enumerate(right_metric[k])),"Actual180Zhardware mirror extrema differ")
            row["right_frame_witness"]={"body_id":right,"actual_native_metrics":right_metric,
                "independent_expected_bbox_mm":right_expected,"native_mirror_ledger_index":len(audit.mirrors)-1}
            audit.certify_box(right,right_metric)
            target=parts["candidate-frame"]
            pair={"side":"right","witness_index":index,"witness_name":definition["name"],"witness_body_id":right,
                  "target_role":"candidate-frame","target_body_id":target,"qualified":False}
            certificate=box_certificate(audit.boxes[right],audit.boxes[target]) if right in audit.boxes and target in audit.boxes else None
            if certificate and certificate["margin_qualified"]:
                pair.update(method="CERTIFIED_NATIVE_ENCLOSURE_GAP",certificate=certificate,qualified=True)
            else:
                receipt=audit.boolean(right,target,"intersect",definition["name"]+" right vs actualframe")
                pair.update(method="NATIVE_LITERAL_COMMON",native_boolean_ledger_id=receipt["id"],
                            qualified=receipt["empty_native_topology"] is True)
            record["pairs"].append(pair)
            if not pair["qualified"]:
                print(json.dumps({"FINDING":True,"side":"right","witness":definition["name"],
                                  "target":"candidate-frame","native_boolean_ledger_id":pair.get("native_boolean_ledger_id")}),flush=True)
            author.ids=set(audit.ids)
            save();print(json.dumps({"witness":index+1,"name":definition["name"],"pairs":len(record["pairs"])}),flush=True)
        final=json.loads(client.call("cad_project_model",{})["value"])
        audit.attach_actual_history(final)
        need(len(audit.mirrors)==56,"Incomplete actual180Zhardware mirror history")
        record["actual_hardware_mirrors"]=audit.mirrors
        for key in GEOMETRY:
            need(final[key][:len(original[key])]==original[key],"Source geometry prefix changed: "+key)
        history=original["document"]["history"]["features"]
        need(final["document"]["history"]["features"][:len(history)]==history,"Source history prefix changed")
        full_history=final["document"]["history"]
        need(full_history["rollback_index"]==len(full_history["features"])
             and all(f["status"]["state"]=="ok" for f in full_history["features"])
             and all(f["suppressed"] is False for f in full_history["features"][len(history):]),
             "Inspection history is rolled back, suppressed or errored")
        need(final["views"]==original["views"],"Source named views changed")
        for key in ("definitions","occurrences"):
            before=original["assembly"]["component_structure"][key]
            after=final["assembly"]["component_structure"][key]
            need(len({r["id"] for r in after})==len(after) and after[:len(before)]==before,
                 "Source component records changed or duplicated")
        need(target_poses(final,parts)==poses,"Physical target final poses changed")
        source_body_ids={body for definition in original["assembly"]["component_structure"]["definitions"]
                         for body in definition["body_ids"]}
        for row in final["body_features"][len(original["body_features"]):]:
            need(row.get("target_body_id") not in source_body_ids,"Inspection mutated a saved source body")
            if source_body_ids.intersection(row.get("body_ids",[])):
                need(row["type"]=="move_copy" and row["copy"] is True,
                     "Inspection moved a saved source body")
        for row in final["extrudes"][len(original["extrudes"]):]:
            need(not source_body_ids.intersection(row.get("target_body_ids",[])),
                 "Inspection extruded into a saved source body")
        suffix={k:final[k][len(original[k]):] for k in GEOMETRY if len(final[k])>len(original[k])}
        hist=final["document"]["history"]["features"][len(history):]
        ledger=canonical_json({"geometry_suffix":suffix,"history_suffix":hist})
        packed=zlib.compress(ledger,9);need(zlib.decompress(packed)==ledger,"Ledger byte verification failed")
        record["native_replay_ledger"]={"encoding":"zlib-base64","uncompressed_bytes":len(ledger),
            "uncompressed_sha256":hashlib.sha256(ledger).hexdigest(),"compressed_bytes":len(packed),
            "data_base64":base64.b64encode(packed).decode(),"decompression_byte_identity_verified":True}
        record["source_preservation"]={"all_geometry_prefixes_exact":True,"history_prefix_exact":True,
            "source_views_exact":True,"source_component_records_exact":True,"native_final_error_count":client.call("cad_compare_solids",{})["error_count"]}
    need(sha(proof_path)==args.expected_proof_sha256 and sha(source)==proof["native_project"]["sha256"],"Source/handoff changed during inspection")
    need(all(sha(ROOT/p["path"])==p["sha256"] for p in record["inputs"]["helpers"]),"Helper changed during inspection")
    need(runtime_binding()==runtime,"Installed native runtime changed during inspection")
    check_exports(proof)
    keys={(r["side"],r["witness_index"],r["target_role"]) for r in record["pairs"]}
    expected_keys={("left",i,role) for i in range(56) for role in TARGET_ROLES}|{("right",i,"candidate-frame") for i in range(56)}
    need(len(record["pairs"])==728 and keys==expected_keys,"Incomplete Cartesian/mirrored-frame hardware matrix")
    record["findings"]=[r for r in record["pairs"] if not r["qualified"]]
    record.update(run_complete=True,all_728_declared_pairs_qualified=not record["findings"],
        all_672_left_declared_pairs_qualified=all(r["qualified"] for r in record["pairs"] if r["side"]=="left"),
        right_side_hardware_vs_actual_candidate_frame_qualified=all(r["qualified"] for r in record["pairs"] if r["side"]=="right"),
        source_files_unchanged=True,owned_native_helper_closed=True,
        status="COMPLETE scoped hardware envelope screen; physical/race/strength HOLD" if not record["findings"]
               else "COMPLETE with hardware envelope findings; no acceptance claim")
    save();print(json.dumps({"complete":True,"pairs":len(record["pairs"]),"findings":len(record["findings"]),"bytes":output.stat().st_size,"sha256":sha(output)}),flush=True)


if __name__=="__main__":
    try:
        main()
    except BaseException as error:
        if "_record_failure" in globals():
            _record_failure(error)
        raise
