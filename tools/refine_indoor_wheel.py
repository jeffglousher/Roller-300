"""Continue NIW1 natively: seat the fixed support against the actual chassis.

The canonical S31 file is read-only. NIW2 is a separate native candidate.
"""
import json
import math
from pathlib import Path
import zipfile

from design_indoor_wheel import Author, NativeCadClient, ROOT, OUT, NATIVE, SOURCE_HASH, digest
from check_battery_corridors import occurrences, query


def cylinder_z(a, name, diameter, low, high, x, y):
    a.call("sketch_begin", {"name":name,"plane":{"type":"origin_plane","plane":"xy"}})
    a.call("sketch_add_circle_locked", {"mode":"center_diameter","anchor":{"x":x,"y":y},
        "edge_hint":{"x":x+diameter/2,"y":y},"diameter_mm":diameter})
    a.call("sketch_finish",{})
    a.call("solid_extrude", {"sketch_name":name,"profile_indices":[0],"operation":"new_body",
        "extent":{"type":"symmetric","distance":high-low},"taper_angle_deg":0,"flip":False,"target_body_ids":[]})
    b=a.added()
    a.move(b,[0,0,(low+high)/2])
    return b


def main():
    source=NATIVE/"Roller-300-indoor-wheel-NIW1.limo"
    prior=json.loads((OUT/"native-authoring.json").read_text())
    assert digest(source)==prior["native_project_sha256"] and digest(ROOT/"Roller-300.nbcad")==SOURCE_HASH
    with NativeCadClient(timeout_seconds=180) as c:
        with zipfile.ZipFile(source) as z: text=z.read("model.json").decode()
        loaded=c.call("cad_load_project_model",{"model_json":text})
        assert not loaded["scene"]["errors"]
        a=Author(c)
        a.ids={b["id"] for b in a.bodies()}
        a.parts=dict(prior["parts"])
        a.call("cad_set_document_name",{"name":"Roller-300 indoor quiet wheel NIW2 - physical HOLD"})
        stator=a.parts["fixed-spindle"]
        # R22 root clears the entire existing input-carrier adjustment band.
        trim=a.ring("NIW2 trim fixed root for input-carrier travel",70,44,53.9,61.1)
        a.combine(stator,trim,"cut")
        a.combine(stator,a.ring("NIW2 flat printable root",44,8,52,54.1))
        for side in [-1,1]:
            x0=15 if side>0 else -21
            a.combine(stator,a.box(f"NIW2 fixed support leg {side}",[x0,52,59],[6,9,55]))
            x0=13 if side>0 else -25
            a.combine(stator,a.box(f"NIW2 fixed support foot {side}",[x0,52,48],[12,11,13]))
        for i in range(3):
            t=(i+.5)*2*math.pi/3
            a.bore(stator,f"NIW2 M3x90 head seat {i+1}",6.2,51.9,59,9.25*math.cos(t),123-9.25*math.sin(t))
        frame=a.import_step("REF exact S31 fixed frame",NATIVE/"source-s31-frame.step")
        # Native subtraction makes the two feet match the actual curved frame.
        a.combine(stator,frame,"cut",keep=True)
        for side in [-1,1]:
            x=side*19
            hole=cylinder_z(a,f"NIW2 foot M4 bore {side}",4.4,39,63,x,57.5)
            a.combine(stator,hole,"cut")
            pocket=a.box(f"NIW2 side-entry M4 nut channel {side}",[x-3.7,51.9,54.5],[7.4,11.2,3.6])
            a.combine(stator,pocket,"cut")
        # Only the separate reference frame is modified; S31 stays untouched.
        a.bore(frame,"NIW2 outer rotor aperture",46,97.9,105.1)
        for side in [-1,1]:
            hole=cylinder_z(a,f"NIW2 frame mount bore {side}",4.4,39,63,side*19,57.5)
            a.combine(frame,hole,"cut")
        print("NIW2 fixed bridge, curved seats and frame bolt interfaces authored",flush=True)

        cap=a.parts["fixed-end-cap"]
        # Reduce the end opening locally to retain material around recessed nuts.
        a.combine(cap,a.ring("NIW2 fixed-cap nut support",12,8,144.1,145.9))
        for i in range(3):
            t=(i+.5)*2*math.pi/3
            x,z=9.25*math.cos(t),123-9.25*math.sin(t)
            cell=a.hex_cell(f"NIW2 recessed axial tie nut {i+1}",6,145.3,146.1,x,z)
            a.combine(cap,cell,"cut")
        print("NIW2 M3x90 positive end retention with recessed nuts authored",flush=True)

        visible=list(a.parts.values())
        a.call("upsert_named_view",{"name":"04 NIW2 fixed bridge and chassis interface",
            "camera":{"position":[300,380,300],"target":[0,70,123],"up":[0,0,1]},"visible_body_ids":[*visible,frame]})
        a.call("upsert_named_view",{"name":"05 NIW2 open bearing and tread service",
            "camera":{"position":[280,400,230],"target":[0,115,123],"up":[0,0,1]},
            "visible_body_ids":visible,"part_offsets":[
                {"body_id":a.parts["tread"],"translation":[0,65,0]},
                {"body_id":a.parts["retaining-ring"],"translation":[0,110,0]},
                {"body_id":a.parts["bearing-retainer"],"translation":[0,35,0]},
                {"body_id":cap,"translation":[0,50,0]}]})
        a.save(NATIVE/"Roller-300-indoor-wheel-NIW2.limo")
        for name in ["fixed-spindle","fixed-end-cap"]:
            a.export(a.parts[name],name)
        a.export(frame,"candidate-frame")
        # A single retained STEP set permits checking against the full S31
        # obstacle set without reconstructing any authored solid outside CAD.
        from native_cad_client import find_base64
        _,data=find_base64(a.call("solid_export_step",{"body_ids":visible}))
        (NATIVE/"NIW2-wheel-module.step").write_bytes(data)

        roster=occurrences(c,set(visible)|{frame})
        byid={r["body_id"]:r for r in roster}
        name_by_id={b:n for n,b in a.parts.items()}
        rows=[]
        for i,body in enumerate(visible):
            for other in visible[i+1:]:
                row=query(c,byid[body],byid[other])
                row.update(first_name=name_by_id[body],second_name=name_by_id[other])
                rows.append(row)
        for body in visible:
            row=query(c,byid[body],byid[frame])
            row.update(first_name=name_by_id[body],second_name="candidate-frame")
            rows.append(row)
        overlaps=[r for r in rows if r["pair"]["interfering"] or r["pair"]["overlap_volume_mm3"]!=0]
        report={"revision":"NIW2","predecessor_project_sha256":digest(source),
            "project":"design/indoor-wheel-2026-10-17/native/Roller-300-indoor-wheel-NIW2.limo",
            "project_sha256":digest(NATIVE/"Roller-300-indoor-wheel-NIW2.limo"),
            "refinement_tool":"tools/refine_indoor_wheel.py","refinement_tool_sha256":digest(__file__),
            "parts":a.parts,"candidate_frame_body_id":frame,"native_body_metrics":a.bodies(),
            "native_error_count":0,"exact_pairs":rows,"overlap_count":len(overlaps),
            "nominal_internal_and_frame_no_penetration":not overlaps,
            "intentional_contacts":["bearing races and shoulders","bolted cap faces","curved chassis foot seats"],
            "nominal_common_inner_race_endplay_mm":.1,
            "nominal_tread_axial_freedom_mm":.3,"nominal_tread_diametral_land_clearance_mm":.4,
            "fasteners":{"axial_ties":{"per_wheel":3,"nominal":"M3x90 DIN912","head_seat_y":59,"nut_seat_y":145.3,
                "max_nut_height_mm":2.4,"nominal_tip_y":149,"assumed_length_tolerance_mm":.8,
                "minimum_thread_projection_mm":.5,"maximum_tip_y":149.8,"received_dimensions_qualified":False},
                "bearing_cap":{"per_wheel":3,"nominal":"M3x16 ISO7380","seat_y":147},
                "tread_flange":{"per_wheel":6,"nominal":"M3x8 ISO7380","seat_y":148.2},
                "frame_feet":{"per_wheel":2,"nominal":"M4x16","axes_xy":[[-19,57.5],[19,57.5]],"side_load_M4_nuts":True}},
            "complete_chassis_integration_qualified":False,"physical_fit_or_sound_qualified":False,
            "canonical_sha256_after":digest(ROOT/"Roller-300.nbcad")}
        (OUT/"native-refinement.json").write_text(json.dumps(report,indent=2)+"\n")
        print(json.dumps({"native_pairs":len(rows),"overlaps":[{"a":r['first_name'],"b":r['second_name'],"volume":r['pair']['overlap_volume_mm3']} for r in overlaps]}),flush=True)


if __name__=="__main__":
    main()
