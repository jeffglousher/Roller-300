"""Strict source transfer for the two S30 first-article fixture reliefs.

Retained S29 queries keep their original source and exact-query flags. This
wrapper proves the current fixture is a subset, so donor clearances involving
that stationary fixture are conservative lower bounds. Other source geometry,
all assembly datums and all 37 views must be identical. No generic old-source
or appended-operation escape hatch is provided.
"""

from copy import deepcopy
import hashlib
import json


RECORD_KIND = "Native S30 fixture-only subtraction and retained S29 evidence transfer"
SOURCE_SHA = "6d5f23d2cdf6bca129a64fd365f4c606f9b20ed3f1b906123fca6e27ebf2c0fc"
SOURCE_MODEL_SEMANTIC_SHA = "78e0d61a54813fff1e8b4ccccef1e190ae3a6260477d23cfa8027f505e986d39"
CURRENT_MODEL_SEMANTIC_SHA = "d0cd3f9f724003ed31e07189d839fe810ccb2426fd4b35e43444b3b91ec6d01a"
SOURCE_FEATURES = 2688
CURRENT_FEATURES = 2690
NATIVE_EXE_SHA = "75204bb41aa2ce1ad97cfd16c99495c74d4c9e3fdcfe8e46ba7e23eef0f461a2"
SOURCE_COUNTS = {"sketches": 883, "extrudes": 876}
SOURCE_COUNTERS = {"sketch": 883, "extrude": 882, "revolve": 1, "sweep": 0,
                   "loft": 0, "rib": 0, "fillet": 0, "chamfer": 0, "hole": 0}
REFIT = "design/interior-refit-2026-10-10"
TRANSFER_PATH = f"{REFIT}/fixture-source-transfer-validation.json"
DONOR_PATHS = tuple(f"{REFIT}/{name}.json" for name in (
    "cradle-service-clearance", "pack-service-validation", "service-access-validation",
    "cassette-service-validation", "board-retention-validation", "output-clamp-access-validation",
    "frame-adjustment-validation", "drive-board-service-validation", "connected-packing-validation",
    "mux-service-validation", "cassette-geometry-equivalence", "end-anchor-service-validation",
    "cassette-guard-relief-validation", "drive-full-chassis-collision-scout",
    "tie-anchor-drive-transfer-validation", "frame-drive-final-source-transfer",
    "native-static-layout-S29-donor",
))
TOPOLOGY_KEYS = {"faces", "edges", "mesh_positions", "mesh_indices"}
# Reviewed final trial: minimum X/Y footprints, extending high enough to clear
# both fixture caps throughout the full X-2..+1 stroke.
RECTANGLES_XY = (((75, 60.5), (77.5, 63)), ((75, 87.5), (77.5, 90)))


def need(condition, message):
    if not condition:
        raise ValueError(message)


def semantic_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=True, allow_nan=False).encode("utf-8")).hexdigest()


def prior_metadata_model(model):
    """Recover only the exact retained source metadata, never new native queries."""
    features = model["document"]["history"]["features"]
    need(len(features) == CURRENT_FEATURES, "Fixture transfer current feature count differs")
    need(all(row.get("status", {}).get("state") == "ok" for row in features),
         "Fixture transfer contains non-ok feature status")
    appended = features[SOURCE_FEATURES:]
    need(len(appended) == 2 and [row["kind"] for row in appended] == ["sketch", "extrude"]
         and all(row["suppressed"] is False for row in appended),
         "Fixture transfer permits only one sketch and one cut")
    sketches, extrudes = model["sketches"], model["extrudes"]
    need(len(sketches) == SOURCE_COUNTS["sketches"] + 1
         and len(extrudes) == SOURCE_COUNTS["extrudes"] + 1,
         "Fixture transfer appended geometry count differs")
    sketch, operation = sketches[-1], extrudes[-1]
    need(sketch["feature_id"] == appended[0]["id"]
         and operation["feature_id"] == appended[1]["id"]
         and sketch["name"] == appended[0]["name"]
         and operation["name"] == appended[1]["name"],
         "Fixture transfer operation identity differs")
    need(sketch["plane"] == {"type": "datum_plane", "datum_id": 777}
         and sketch["basis"] == {"origin": [0,0,113.5], "u": [1,0,0],
                                 "v": [0,1,0], "normal": [0,0,1]},
         "Fixture relief sketch datum differs")
    expected_points = {(x,y) for low,high in RECTANGLES_XY
                       for x in (low[0],high[0]) for y in (low[1],high[1])}
    entities = sketch["snapshot"]["entities"]
    points = {row[0]: (row[1]["position"]["x"],row[1]["position"]["y"])
              for row in entities if row[1]["type"] == "point"}
    need(len(points) == 8 and set(points.values()) == expected_points
         and len(entities) == 16
         and sum(row[1]["type"] == "line" for row in entities) == 8,
         "Fixture relief footprints differ")
    expected_edges = {frozenset((a,b)) for low,high in RECTANGLES_XY
                      for a,b in zip(((low[0],low[1]),(high[0],low[1]),
                                      (high[0],high[1]),(low[0],high[1])),
                                     ((high[0],low[1]),(high[0],high[1]),
                                      (low[0],high[1]),(low[0],low[1])))}
    actual_edges = [frozenset((points[row[1]["start"]],points[row[1]["end"]]))
                    for row in entities if row[1]["type"] == "line"]
    need(len(actual_edges) == 8 and set(actual_edges) == expected_edges,
         "Fixture relief profile edges differ")
    need(operation["sketch_name"] == sketch["name"] and operation["profile_indices"] == [0,1]
         and operation["operation"] == "cut" and operation["target_body_ids"] == [373]
         and operation["extent"] == {"type":"distance","distance":20.5}
         and operation["taper_angle_deg"] == 0 and operation["flip"] is False
         and all(operation[key] is None for key in ("source_face","source_face_key",
             "source_face_signature","source_face_basis","to_face_basis")),
         "Fixture transfer operation is not the reviewed 373-only subtraction")
    need(model["document"]["history"]["rollback_index"] == CURRENT_FEATURES,
         "Fixture current rollback index differs")
    expected_counters = dict(SOURCE_COUNTERS, sketch=884, extrude=883)
    need(model["counters"] == expected_counters, "Fixture native counters differ")
    prior = deepcopy(model)
    prior["document"]["history"]["features"] = features[:SOURCE_FEATURES]
    prior["document"]["history"]["rollback_index"] = SOURCE_FEATURES
    for key,count in SOURCE_COUNTS.items():
        prior[key] = prior[key][:count]
    prior["counters"] = deepcopy(SOURCE_COUNTERS)
    hidden = prior["visibility"]["hidden_sketch_names"]
    prior["visibility"]["hidden_sketch_names"] = [name for name in hidden if name != sketch["name"]]
    need(semantic_digest(prior) == SOURCE_MODEL_SEMANTIC_SHA,
         "Fixture transfer changed retained S29 geometry, assembly, views or metadata")
    return prior


def validate_transfer(evidence, model, expected_current_sha):
    need(evidence.get("record_kind") == RECORD_KIND and evidence.get("schema_version") == 1,
         "Unsupported fixture transfer")
    need(evidence.get("revision") == "S30" and evidence.get("source_sha256") == expected_current_sha
         and evidence.get("source_features") == CURRENT_FEATURES
         and evidence.get("source_feature_errors") == 0 and evidence.get("source_named_views") == 37,
         "Fixture transfer current saved-source binding differs")
    need(evidence.get("native_executable_sha256") == NATIVE_EXE_SHA,
         "Fixture transfer native runtime differs from the qualified source")
    need(evidence.get("prior_native_source") == {"revision":"S29", "source_sha256":SOURCE_SHA,
        "features":SOURCE_FEATURES,"model_semantic_sha256":SOURCE_MODEL_SEMANTIC_SHA},
        "Fixture transfer donor source differs")
    prior = prior_metadata_model(model)
    need(evidence.get("current_model_semantic_sha256") == semantic_digest(model) == CURRENT_MODEL_SEMANTIC_SHA
         and evidence.get("assembly_metadata_sha256") == semantic_digest(model["assembly"])
         and evidence.get("named_views_metadata_sha256") == semantic_digest(model["views"]),
         "Fixture transfer saved metadata fingerprints differ")
    proof = evidence["native_fixture_subset"]
    current,source = proof["current_fixture_STEP"],proof["prior_fixture_STEP"]
    need(current["sha256"] != source["sha256"] and current["semantic_body_id"] == source["semantic_body_id"] == 373,
         "Fixture subset source STEP identities differ")
    check = proof["current_minus_prior"]
    need(check["operation"] == "cut" and check["target_STEP_sha256"] == current["sha256"]
         and check["tool_STEP_sha256"] == source["sha256"]
         and check["native_target_body_id"] != check["native_tool_body_id"]
         and all(type(check[key]) is int and check[key] > 0
                 for key in ("native_target_body_id","native_tool_body_id"))
         and type(check["native_feature_error_count"]) is int and check["native_feature_error_count"] == 0
         and check.get("empty") is True and set(check["native_result_counts"]) == TOPOLOGY_KEYS
         and all(type(value) is int and value == 0 for value in check["native_result_counts"].values()),
         "Fixture native subset difference is not complete, empty and error-free")
    need(proof["changed_definition_mesh"] is True
         and proof["prior_ordered_float32_vertex_payload_sha256"] != proof["current_ordered_float32_vertex_payload_sha256"]
         and all(type(item["closed_shell_count"]) is int and type(item["manifold_solid_brep_count"]) is int
                 and item["closed_shell_count"] == item["manifold_solid_brep_count"] == 1
                 for item in (current,source)),
         "Fixture native mesh/closed-solid change is missing")
    for item in (current,source):
        need(item["definition_mesh"].get("native_operation") == "solid_export_stl"
             and item["definition_mesh"].get("native_arguments") == {"body_ids":[373],
                "scope":"definition","linear_deflection":0.05,"angular_deflection":0.15},
             "Fixture mesh native tessellation arguments differ")
    need(set(evidence["retained_native_donors"]) == set(DONOR_PATHS),
         "Fixture retained native donor allowlist differs")
    for path,row in evidence["retained_native_donors"].items():
        need(row["path"] == path and isinstance(row["sha256"],str) and len(row["sha256"]) == 64
             and isinstance(row["semantic_sha256"],str) and len(row["semantic_sha256"]) == 64,
             "Fixture retained donor binding is malformed")
    need(evidence.get("changed_semantic_body_ids") == [373]
         and evidence.get("changed_occurrence_ids") == [179]
         and evidence.get("unchanged_other_body_geometry") is True
         and evidence.get("old_fixture_distances_are_current_lower_bounds") is True
         and evidence.get("raw_native_query_provenance_preserved") is True
         and evidence.get("shared_desktop_modified") is False
         and evidence.get("canonical_saved_file_unchanged_during_verification") is True
         and evidence.get("physical_fit") is False and evidence.get("complete_kit_release") is False,
         "Fixture transfer scope or physical gate differs")
    return prior


def validate_donor(evidence, proof, path):
    need(path in DONOR_PATHS, "Fixture donor path is not allowed")
    row = evidence["retained_native_donors"][path]
    need(semantic_digest(proof) == row["semantic_sha256"],
         "Fixture retained donor content differs")
    return True
