"""Resolve NIW2's native collision findings and underside mounting seats."""
import json
import zipfile

from design_indoor_wheel import Author, NativeCadClient, ROOT, OUT, NATIVE, SOURCE_HASH, digest
from refine_indoor_wheel import cylinder_z
from check_battery_corridors import occurrences, query
from native_cad_client import find_base64


def main():
    prior=json.loads((OUT/"native-refinement.json").read_text())
    path=NATIVE/"Roller-300-indoor-wheel-NIW2.limo"
    assert digest(path)==prior["project_sha256"]
    with NativeCadClient(timeout_seconds=180) as c:
        with zipfile.ZipFile(path) as z: text=z.read("model.json").decode()
        r=c.call("cad_load_project_model",{"model_json":text})
        assert not r["scene"]["errors"]
        a=Author(c);a.ids={b["id"] for b in a.bodies()};a.parts=dict(prior["parts"])
        frame=prior["candidate_frame_body_id"];stator=a.parts["fixed-spindle"]
        a.call("cad_set_document_name",{"name":"Roller-300 NIW3 indoor quiet wheel - physical HOLD"})
        # Exact NIW2 intersections localized both conflicts to Y97..97.9:
        # the retained old 608 shoulder, immediately inboard of the former seat.
        a.bore(frame,"NIW3 clear retired outer 608 shoulder",46,96.5,105.1)
        for side in [-1,1]:
            pad=cylinder_z(a,f"NIW3 flat underside M4 head seat {side}",10,43.5,50,side*19,57.5)
            a.combine(frame,pad)
        # Match the new feet to the added flat pads, then reopen mounting bores.
        a.combine(stator,frame,"cut",keep=True)
        for side in [-1,1]:
            for target in [frame,stator]:
                hole=cylinder_z(a,f"NIW3 M4 passage {side} body{target}",4.4,39,63,side*19,57.5)
                a.combine(target,hole,"cut")
        print("NIW3 old shoulder collision removed; flat M4 head seats and matching feet authored",flush=True)
        # Keep the full wheel below Y150 even at +0.1 nominal axial play.
        # The 39.8 mm envelope remains inside the original 40 mm allocation.
        core=a.parts["wheel-core"];tread=a.parts["tread"]
        for target,limit,name in [(core,146.8,"core"),(tread,146.65,"tread")]:
            trim=a.box(f"NIW3 width allowance {name}",[-130,limit,-10],[260,8,266])
            a.combine(target,trim,"cut")
        a.move(a.parts["retaining-ring"],[0,-.2,0])
        a.call("upsert_named_view",{"name":"06 NIW3 underside fastener seats",
            "camera":{"position":[220,300,-100],"target":[0,57.5,72],"up":[0,0,1]},
            "visible_body_ids":[frame,stator]})
        a.call("upsert_named_view",{"name":"07 NIW3 quiet indoor wheel assembly",
            "camera":{"position":[330,440,300],"target":[0,110,123],"up":[0,0,1]},
            "visible_body_ids":list(a.parts.values())})
        a.save(NATIVE/"Roller-300-indoor-wheel-NIW3.limo")
        for name,body in a.parts.items():
            if not name.startswith("bearing-reference"):
                a.export(body,name,NATIVE/"niw3")
        a.export(frame,"candidate-frame",NATIVE/"niw3")
        ids=list(a.parts.values())
        _,data=find_base64(a.call("solid_export_step",{"body_ids":ids}))
        (NATIVE/"NIW3-wheel-module.step").write_bytes(data)
        print("NIW3 final native exports ready",flush=True)
        roster=occurrences(c,set(ids)|{frame});byid={r["body_id"]:r for r in roster}
        names={b:n for n,b in a.parts.items()};pairs=[]
        for i,body in enumerate(ids):
            for other in ids[i+1:]+[frame]:
                row=query(c,byid[body],byid[other]);row.update(first_name=names[body],second_name=names.get(other,"candidate-frame"));pairs.append(row)
        overlaps=[r for r in pairs if r["pair"]["interfering"] or r["pair"]["overlap_volume_mm3"]!=0]
        report={**{k:v for k,v in prior.items() if k not in ["exact_pairs","overlap_count","nominal_internal_and_frame_no_penetration","project","project_sha256","revision"]},
            "revision":"NIW3","project":"design/indoor-wheel-2026-10-17/native/Roller-300-indoor-wheel-NIW3.limo",
            "project_sha256":digest(NATIVE/"Roller-300-indoor-wheel-NIW3.limo"),
            "finalization_tool":"tools/finalize_indoor_wheel.py","finalization_tool_sha256":digest(__file__),
            "predecessor_project_sha256":digest(path),"native_body_metrics":a.bodies(),
            "exact_pairs":pairs,"overlap_count":len(overlaps),"nominal_internal_and_frame_no_penetration":not overlaps,
            "frame_change_scope":{"outer_aperture_diameter_mm":46,"aperture_y_mm":[96.5,105.1],
                "flat_M4_seat_diameter_mm":10,"flat_M4_head_plane_z_mm":43.5,"pad_inner_plane_z_mm":50,
                "mounts_xy_mm":[[-19,57.5],[19,57.5]],"M4x16_nominal_tip_z_mm":59.5,
                "nut_upper_seat_z_mm":58.1,"nut_height_max_mm":3.2,"nominal_projection_mm":1.4},
            "finished_wheel_envelope_mm":{"outside_diameter":246,"axial_range_left":[110,149.8],
                "axial_width":39.8,"nominal_mirrored_span":299.6,
                "span_including_0p1mm_outward_play_each":299.8,"printed_tolerance_and_runout_qualified":False},
            "tread_axial_range_mm":[111.35,146.65],"tread_contact_width_mm":35.3,
            "flange_M3x8_head_seat_y_mm":148.0,
            "source_S31_unchanged":digest(ROOT/"Roller-300.nbcad")==SOURCE_HASH,
            "physical_fit_or_sound_qualified":False,"complete_chassis_integration_qualified":False}
        (OUT/"native-validation.json").write_text(json.dumps(report,indent=2)+"\n")
        print(json.dumps({"native_exact_pairs":len(pairs),"overlaps":[{"a":r['first_name'],"b":r['second_name'],"mm3":r['pair']['overlap_volume_mm3']} for r in overlaps]}),flush=True)


if __name__=="__main__":
    main()
