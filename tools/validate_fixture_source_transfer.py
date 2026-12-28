"""Bind an adopted S30 fixture-only cut to unchanged S29 query provenance.

Two isolated installed-native replays export the prior/current fixture. A new
owned native helper proves current-minus-prior EMPTY. This never authors or
saves the shared model; historical queries and their source files stay intact.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

sys.dont_write_bytecode = True
from fixture_source_transfer import (RECORD_KIND, SOURCE_SHA, SOURCE_FEATURES,
    SOURCE_MODEL_SEMANTIC_SHA, CURRENT_FEATURES, DONOR_PATHS, TRANSFER_PATH,
    semantic_digest, prior_metadata_model, validate_transfer)
from native_cad_client import DEFAULT_EXECUTABLE, NativeCadClient, find_base64
from native_stl_payload import payload
from validate_current_native_exports import closed_step
from validate_frame_adjustment import import_one
from validate_added_material_drive_sweep import empty_native_counts
from validate_service_access import checked, require


def digest(data):
    return hashlib.sha256(data).hexdigest()


def archive_model(path, expected_sha):
    data = path.read_bytes()
    require(digest(data) == expected_sha, "Native archive source binding changed")
    with zipfile.ZipFile(path) as archive:
        require(archive.testzip() is None, "Native archive ZIP CRC failed")
        manifest = json.loads(archive.read("manifest.json"))
        raw = archive.read(manifest["model"]).decode("utf-8")
    return data,raw,json.loads(raw)


def export_fixture(root, output, raw, expected_features, label, timeout):
    with NativeCadClient(DEFAULT_EXECUTABLE, timeout_seconds=timeout) as client:
        loaded = checked(client,"cad_load_project_model",{"model_json":raw})
        require(len(loaded["document"]["features"]) == expected_features
                and all(row["status"]["state"] == "ok" for row in loaded["document"]["features"]),
                "Fixture native replay metadata differs")
        metrics = checked(client,"cad_compare_solids")
        require(metrics["body_count"] == 76 and metrics["error_count"] == 0,
                "Fixture native scene body/error counts differ")
        step = find_base64(checked(client,"solid_export_step",{"body_ids":[373]}))[1]
        stl = find_base64(checked(client,"solid_export_stl",{"body_ids":[373],"scope":"definition",
                    "linear_deflection":0.05,"angular_deflection":0.15}))[1]
        closed = closed_step(step,373)
    step_path = output / (label+"-fixture373.step")
    stl_path = output / (label+"-fixture373.stl")
    step_path.write_bytes(step)
    stl_path.write_bytes(stl)
    mesh = payload(stl)
    record = {"path":step_path.relative_to(root).as_posix(),"sha256":digest(step),
              "semantic_body_id":373, **closed,
              "definition_mesh":{"path":stl_path.relative_to(root).as_posix(),"sha256":digest(stl),
                    "native_operation":"solid_export_stl",
                    "native_arguments":{"body_ids":[373],"scope":"definition",
                                        "linear_deflection":0.05,"angular_deflection":0.15},
                    "ordered_float32_vertex_payload_sha256":digest(mesh["vertex_bytes"]),
                    "triangles":mesh["triangle_count"]},
              "native_source_feature_count":expected_features,"native_source_feature_errors":0,
              "native_active_body_count":76,"native_active_body_errors":0}
    print(json.dumps({"native_fixture_export":label,"triangles":mesh["triangle_count"]}),flush=True)
    return record,step_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    parser.add_argument("--prior-archive",type=Path,required=True)
    parser.add_argument("--expected-current-sha256",required=True)
    parser.add_argument("--timeout-seconds",type=float,default=180)
    args = parser.parse_args()
    root = args.root.resolve()
    current_path = root/"Roller-300.nbcad"
    original,current_raw,current_model = archive_model(current_path,args.expected_current_sha256)
    _,prior_raw,prior_model = archive_model(args.prior_archive,SOURCE_SHA)
    require(semantic_digest(prior_model) == SOURCE_MODEL_SEMANTIC_SHA,
            "Frozen S29 model semantic identity differs")
    require(prior_metadata_model(current_model) == prior_model,
            "S30 is not only the reviewed fixture cut")
    output = root/"design/interior-refit-2026-10-10/native/fixture-source-transfer"
    output.mkdir(parents=True,exist_ok=True)
    prior,prior_step = export_fixture(root,output,prior_raw,SOURCE_FEATURES,"S29-donor",args.timeout_seconds)
    current,current_step = export_fixture(root,output,current_raw,CURRENT_FEATURES,"S30-current",args.timeout_seconds)
    with NativeCadClient(DEFAULT_EXECUTABLE,timeout_seconds=args.timeout_seconds) as client:
        current_id = import_one(client,current_step)
        prior_id = import_one(client,prior_step)
        reply = checked(client,"solid_combine",{"target_body_id":current_id,
            "tool_body_ids":[prior_id],"operation":"cut","keep_tools":True})
        counts = empty_native_counts(reply,current_id)
        require(checked(client,"cad_compare_solids")["error_count"] == 0,
                "Native current fixture subset cut has errors")
    donor_records = {}
    for path in DONOR_PATHS:
        data = (root/path).read_bytes()
        proof = json.loads(data)
        donor_records[path] = {"path":path,"sha256":digest(data),
                              "semantic_sha256":semantic_digest(proof),
                              "query_source_provenance":"Retained exactly; not relabeled as S30 queries"}
    result = {"schema_version":1,"record_kind":RECORD_KIND,"revision":"S30",
        "source":"Roller-300.nbcad","source_sha256":args.expected_current_sha256,
        "source_features":CURRENT_FEATURES,"source_feature_errors":0,"source_named_views":37,
        "checked_at_utc":datetime.now(timezone.utc).isoformat(),
        "native_executable_sha256":digest(DEFAULT_EXECUTABLE.read_bytes()),
        "prior_native_source":{"revision":"S29","source_sha256":SOURCE_SHA,
            "features":SOURCE_FEATURES,"model_semantic_sha256":SOURCE_MODEL_SEMANTIC_SHA},
        "current_model_semantic_sha256":semantic_digest(current_model),
        "assembly_metadata_sha256":semantic_digest(current_model["assembly"]),
        "named_views_metadata_sha256":semantic_digest(current_model["views"]),
        "native_fixture_subset":{"prior_fixture_STEP":prior,"current_fixture_STEP":current,
            "current_minus_prior":{"operation":"cut","target_STEP_sha256":current["sha256"],
                "tool_STEP_sha256":prior["sha256"],"native_target_body_id":current_id,
                "native_tool_body_id":prior_id,"native_result_counts":counts,
                "native_feature_error_count":0,"empty":True},
            "prior_ordered_float32_vertex_payload_sha256":prior["definition_mesh"]["ordered_float32_vertex_payload_sha256"],
            "current_ordered_float32_vertex_payload_sha256":current["definition_mesh"]["ordered_float32_vertex_payload_sha256"],
            "changed_definition_mesh":True},
        "retained_native_donors":donor_records,"changed_semantic_body_ids":[373],
        "changed_occurrence_ids":[179],"unchanged_other_body_geometry":True,
        "old_fixture_distances_are_current_lower_bounds":True,
        "raw_native_query_provenance_preserved":True,"shared_desktop_modified":False,
        "canonical_saved_file_unchanged_during_verification":True,"physical_fit":False,
        "complete_kit_release":False,
        "scope":"Only first-article fixture373 material is removed. Every retained S29 model record, other body geometry, assembly and saved view matches exactly. Native current373-minus-S29 is EMPTY and its definition mesh changed. Retained queries keep their original sources/counts. Distances to stationary fixture373/occurrence179 transfer as conservative lower bounds; exact minima are not claimed current. Scopes excluding the alternative fixture use unchanged geometry. Printed/received/complete handling and powered release remain false."}
    require(current_path.read_bytes() == original,"Canonical changed during fixture verification")
    validate_transfer(result,current_model,args.expected_current_sha256)
    path = root/TRANSFER_PATH
    path.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"fixture_transfer":TRANSFER_PATH,"sha256":digest(path.read_bytes()),
                      "native_fixture_subset":True,"raw_S29_donors_preserved":len(donor_records)}),flush=True)


if __name__ == "__main__":
    main()
