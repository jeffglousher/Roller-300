"""Validate complete NIW3 query coverage without replaying CAD.

Raw geometric findings may remain HOLD. Missing queries, stale rosters, false
policy summaries and unsupported continuous-travel claims are failures.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import zipfile

from check_battery_corridors import EXCLUSIONS
from check_indoor_wheel_integration import MARGIN, REPLACED_SUFFIXES, coverage


def need(condition, message):
    if not condition:
        raise ValueError("NIW3 matrix: " + message)


def number(value, label, *, minimum=None):
    need(isinstance(value, (int, float)) and not isinstance(value, bool)
         and math.isfinite(value), label + " is not finite numeric data")
    need(minimum is None or value >= minimum, label + " is below its minimum")
    return value


def integer(value, label, *, minimum=0):
    need(isinstance(value, int) and not isinstance(value, bool)
         and value >= minimum, label + " is not a valid integer")
    return value


def finite_tree(value, label):
    if isinstance(value, float):
        number(value, label)
    elif isinstance(value, dict):
        for key, item in value.items():
            finite_tree(item, label + "." + str(key))
    elif isinstance(value, list):
        for item in value:
            finite_tree(item, label)


def equivalent(actual, expected, label):
    """Exact schema/booleans, with a small float serialization allowance."""
    if isinstance(expected, bool):
        need(actual is expected, label + " differs")
    elif isinstance(expected, (int, float)):
        number(actual, label)
        need(abs(actual-expected) <= 1e-9, label + " differs")
    elif isinstance(expected, dict):
        need(isinstance(actual, dict) and set(actual) == set(expected), label + " keys differ")
        for key in expected:
            equivalent(actual[key], expected[key], label + "." + key)
    elif isinstance(expected, list):
        need(isinstance(actual, list) and len(actual) == len(expected), label + " count differs")
        for a, b in zip(actual, expected):
            equivalent(a, b, label)
    else:
        need(actual == expected, label + " differs")


def roster(rows, label):
    need(isinstance(rows, list) and rows, label + " is empty")
    result = {}
    occurrence_ids = set()
    for row in rows:
        body = integer(row["body_id"], label + " body", minimum=1)
        occurrence = integer(row["occurrence_id"], label + " occurrence", minimum=1)
        need(body not in result and occurrence not in occurrence_ids, label + " has duplicate bodies/occurrences")
        result[body] = row
        occurrence_ids.add(occurrence)
    return result


def body_metrics(rows, label):
    need(isinstance(rows, list) and rows, label + " is empty")
    result = {}
    for row in rows:
        identifier = integer(row["id"], label + " body", minimum=1)
        need(identifier not in result, label + " has a duplicate body")
        for key in ("bbox_min", "bbox_max"):
            need(isinstance(row[key], list) and len(row[key]) == 3, label + " bounding box differs")
            for value in row[key]:
                number(value, label + " bounding box")
        need(all(a <= b for a, b in zip(row["bbox_min"], row["bbox_max"])), label + " inverted bounding box")
        for key in ("triangle_count", "vertex_count"):
            integer(row[key], label + " " + key, minimum=1)
        result[identifier] = row
    return result


def native_pair(pair, first, second, occurrences, label):
    finite_tree(pair, label)
    a = integer(pair["body_a"], label + " body_a", minimum=1)
    b = integer(pair["body_b"], label + " body_b", minimum=1)
    need({a, b} == {first, second} and a != b, label + " bodies differ")
    for suffix, body in (("a", a), ("b", b)):
        integer(pair["occurrence_"+suffix], label + " occurrence", minimum=1)
        need(pair["occurrence_"+suffix] == occurrences[body]["occurrence_id"], label + " occurrence differs")
        point = pair["closest_point_"+suffix]
        need(isinstance(point, list) and len(point) == 3, label + " closest point differs")
        for value in point:
            number(value, label + " closest point")
    need(isinstance(pair["interfering"], bool), label + " interference flag is not Boolean")
    number(pair["minimum_clearance_mm"], label + " distance", minimum=0)
    number(pair["overlap_volume_mm3"], label + " overlap", minimum=0)
    if "below_clearance" in pair:
        need(isinstance(pair["below_clearance"], bool), label + " cutoff flag is not Boolean")


def spatial_pair(pair, metrics, label, translations=None):
    """Reject finite but geometrically impossible native distance witnesses."""
    need(abs(math.dist(pair["closest_point_a"], pair["closest_point_b"])
             - pair["minimum_clearance_mm"]) <= 0.0001,
         label + " closest points disagree with distance")
    for suffix in ("a", "b"):
        body = pair["body_"+suffix]
        bounds = metrics[body]
        shift = (translations or {}).get(body, [0, 0, 0])
        need(all(lo+delta-0.2 <= point <= hi+delta+0.2
                 for point, lo, hi, delta in zip(pair["closest_point_"+suffix],
                                                 bounds["bbox_min"], bounds["bbox_max"], shift)),
             label + " closest point is outside its native body bounds")


GEOMETRY_TABLES = ("sketches", "extrudes", "revolves", "sweeps", "lofts", "ribs", "fillets",
                   "chamfers", "holes", "datum_planes", "body_features")


def bound_model(root, binding):
    import io
    root = root.resolve()
    path = (root/binding["path"]).resolve()
    need(path.is_relative_to(root), "native evidence path escapes repository")
    data = path.read_bytes()
    need(hashlib.sha256(data).hexdigest() == binding["sha256"], "native evidence SHA differs: "+str(path))
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        need(archive.testzip() is None, "native evidence archive CRC differs")
        return json.loads(archive.read("model.json"))


def model_occurrences(model):
    structure = model["assembly"]["component_structure"]
    definitions = {d["id"]: d for d in structure["definitions"]}
    result = {}
    for occurrence in structure["occurrences"]:
        definition = definitions[occurrence["component_id"]]
        for body in definition["body_ids"]:
            result[body] = None if body in result else (definition, occurrence)
    return result


def saved_occurrence(saved, body, label):
    need(body in saved and saved[body] is not None, label+" body has no unique saved occurrence")
    definition, occurrence = saved[body]
    identity = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
    equivalent(definition["local_coordinate_system"], identity, label+" definition frame")
    equivalent(occurrence["local_pose"], identity, label+" occurrence pose")
    need(occurrence.get("parent_occurrence_id") is None, label+" nested occurrence needs composed-pose proof")
    return occurrence["id"]


def active_native_bodies(model):
    """Resolve saved creation/consumption IDs using actual suppression history."""
    history = model["document"]["history"]
    need(history["rollback_index"] == len(history["features"]), "source native history is rolled back")
    states = {f["id"]: f for f in history["features"]}
    need(len(states) == len(history["features"]), "source native feature IDs are duplicated")
    features = [(table, f) for table in GEOMETRY_TABLES if table not in ("sketches", "datum_planes")
                for f in model.get(table, [])]
    active = set()
    for table, feature in sorted(features, key=lambda item: item[1]["feature_id"]):
        state = states[feature["feature_id"]]
        need(isinstance(state["suppressed"], bool), "source native suppression is not Boolean")
        if state["suppressed"]:
            continue
        need(state["status"]["state"] == "ok", "source native history contains errors")
        if table == "body_features":
            kind = feature["type"]
            need(kind in ("import_step", "move_copy", "combine", "mirror", "rectangular_pattern"),
                 "unsupported source native body operation")
            active.update(feature.get("new_body_ids", []))
            if kind == "import_step":
                active.add(feature["body_id"])
            elif kind == "move_copy" and feature["copy"]:
                active.update(feature["result_body_ids"])
            elif kind == "combine" and not feature["keep_tools"]:
                active.difference_update(feature["tool_body_ids"])
        elif feature.get("operation") == "new_body":
            active.update(feature["new_body_ids"])
    for body in active:
        integer(body, "source native active body", minimum=1)
    return active


class CoverEvidence:
    """A native containing set gives a conservative distance to the real screw."""

    def __init__(self, root, record, occurrences, modules, metrics):
        self.root, self.record = root, record
        self.occurrences, self.modules, self.metrics = occurrences, modules, metrics
        self.ready, self.cache = False, {}

    @staticmethod
    def move(feature, source, target, translation, copy, label):
        need(feature["type"] == "move_copy" and feature["copy"] is copy, label+" copy mode differs")
        equivalent(feature["body_ids"], [source], label+" source")
        equivalent(feature["result_body_ids"], [target], label+" result")
        equivalent(feature["translation"], dict(zip(("x", "y", "z"), translation)), label+" translation")
        equivalent(feature["rotation"], [0, 0, 0, 1], label+" rotation")

    def prepare(self):
        if self.ready:
            return
        follow = self.record["native_followup"]
        primary_binding = self.record["native_chassis_candidate"]
        primary = bound_model(self.root, primary_binding)
        binding = follow["witness_setup_project"]
        need(binding["source_native_candidate_sha256"] == primary_binding["sha256"], "cover witness candidate binding differs")
        need(integer(binding["native_query_error_count"], "cover witness query errors") == 0, "cover witness query failed")
        setup = bound_model(self.root, binding)
        equivalent(setup["document"]["settings"], primary["document"]["settings"], "cover document geometry settings")
        extras = {}
        for table in GEOMETRY_TABLES:
            original, actual = primary.get(table, []), setup.get(table, [])
            need(actual[:len(original)] == original, "cover witness changed original native geometry: "+table)
            extras[table] = actual[len(original):]
            if table not in ("sketches", "extrudes", "body_features"):
                need(not extras[table], "undeclared cover geometry table: "+table)
        original_history = primary["document"]["history"]["features"]
        actual_history = setup["document"]["history"]
        need(actual_history["features"][:len(original_history)] == original_history,
             "cover witness changed original native suppression/history")
        need(actual_history["rollback_index"] == len(actual_history["features"]), "cover witness history is rolled back")
        for feature in actual_history["features"][len(original_history):]:
            need(feature["suppressed"] is False and feature["status"]["state"] == "ok", "cover witness replay failed/suppressed")
        equivalent(setup["views"], primary["views"], "cover witness preserved named views")
        saved = model_occurrences(setup)
        used = {table: set() for table in extras}
        claimed_bodies = set(self.metrics)
        for table in GEOMETRY_TABLES:
            for feature in primary.get(table, []):
                claimed_bodies.update(feature[key] for key in ("body_id", "target_body_id") if key in feature)
                for key in ("body_ids", "new_body_ids", "result_body_ids", "target_body_ids", "tool_body_ids"):
                    claimed_bodies.update(feature.get(key, []))
        certificates = follow["containing_cover_certificates"]
        need(isinstance(certificates, dict) and certificates, "cover certificates are empty")
        for identifier, cert in certificates.items():
            need(cert["status"] == "COMPLETE" and cert["method"] == "native_containing_obstacle_cover"
                 and cert["X_mm"] == 0, "cover certificate is incomplete/unsupported")
            side, module, obstacle = cert["module_side"], cert["module_body_id"], cert["source_obstacle_body_id"]
            need(side in self.modules and module in self.modules[side] and obstacle in self.occurrences,
                 "cover certificate source bodies differ")
            for body in (module, obstacle):
                need(saved_occurrence(saved, body, "cover source") == self.occurrences[body]["occurrence_id"],
                     "cover saved source occurrence differs")
            need(cert["source_obstacle_occurrence_id"] == self.occurrences[obstacle]["occurrence_id"], "cover obstacle occurrence differs")
            cover = integer(cert["cover_body_id"], "native cover", minimum=1)
            scratch = integer(cert["containment"]["target_copy_body_id"], "containment scratch", minimum=1)
            need(cover != scratch and {cover, scratch}.isdisjoint(claimed_bodies), "cover/scratch body IDs are reused")
            claimed_bodies.update((cover, scratch))
            need(saved_occurrence(saved, cover, "native cover") == cert["cover_occurrence_id"], "cover occurrence differs")
            origin, size = cert["cover_origin_xyz_mm"], cert["cover_size_xyz_mm"]
            need(len(origin) == len(size) == 3, "cover dimensions differ")
            for value in origin:
                number(value, "cover origin")
            for value in size:
                need(number(value, "cover size", minimum=0) > 0, "cover size is empty")
            cover_metrics = body_metrics([cert["cover_native_body_metrics"]], "native cover metrics")
            need(set(cover_metrics) == {cover}, "cover metric body differs")
            equivalent(cover_metrics[cover]["bbox_min"], origin, "cover lower bounds")
            equivalent(cover_metrics[cover]["bbox_max"], [a+b for a, b in zip(origin, size)], "cover upper bounds")
            equivalent(cert["source_obstacle_native_body_metrics"], self.metrics[obstacle], "cover original obstacle metrics")
            extrudes = [f for f in extras["extrudes"] if f.get("new_body_ids") == [cover]]
            need(len(extrudes) == 1, "cover native extrusion is missing/ambiguous")
            extrude = extrudes[0]
            need(extrude["operation"] == "new_body" and extrude["target_body_ids"] == []
                 and extrude["profile_indices"] == [0] and extrude["flip"] is False
                 and extrude["taper_angle_deg"] == 0, "cover is not an unmodified filled extrusion")
            equivalent(extrude["extent"], {"type": "distance", "distance": size[2]}, "cover extrusion depth")
            sketches = [f for f in extras["sketches"] if f["name"] == extrude["sketch_name"]]
            need(len(sketches) == 1, "cover native rectangle sketch is missing/ambiguous")
            sketch = sketches[0]
            equivalent(sketch["plane"], {"type": "origin_plane", "plane": "xy"}, "cover sketch plane")
            equivalent(sketch["basis"], {"origin": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "normal": [0, 0, 1]}, "cover sketch basis")
            expected = [[i+1, {"type": "point", "position": {"x": x, "y": y}}]
                        for i, (x, y) in enumerate(((0, 0), (size[0], 0), (size[0], size[1]), (0, size[1])))]
            expected += [[i+5, {"type": "line", "start": i+1, "end": (i+1)%4+1}] for i in range(4)]
            snapshot = sketch["snapshot"]
            equivalent(snapshot["entities"], expected, "cover rectangle topology")
            equivalent(snapshot["reference_edges"], [], "cover rectangle references")
            equivalent(snapshot["offset_sides"], {}, "cover rectangle offsets")
            equivalent(snapshot["generated_points"], [1, 2, 3, 4], "cover rectangle generated points")
            constraints = [[1, {"type": "horizontal", "entity": 5}], [2, {"type": "horizontal", "entity": 7}],
                           [3, {"type": "vertical", "entity": 6}], [4, {"type": "vertical", "entity": 8}],
                           [5, {"type": "distance", "from": 1, "to": 2, "value": size[0]}],
                           [6, {"type": "distance", "from": 1, "to": 4, "value": size[1]}], [7, {"type": "fix", "entity": 1}]]
            equivalent(snapshot["constraints"], constraints, "cover rectangle driving constraints")
            equivalent(snapshot["fix_targets"], {"7": [0, 0]}, "cover rectangle fixed origin")
            equivalent(snapshot["dim_params"], {"5": 1, "6": 2}, "cover rectangle parameter links")
            equivalent(snapshot["dim_modes"], {"5": "driving", "6": "driving"}, "cover rectangle dimension modes")
            equivalent(snapshot["params"]["params"], [
                {"id": 1, "name": "d1", "kind": "length", "expression": None, "value": size[0]},
                {"id": 2, "name": "d2", "kind": "length", "expression": None, "value": size[1]}], "cover rectangle parameters")
            profiles = sketch["profile_identities"]
            need(profiles["next"] == 1 and len(profiles["records"]) == 1, "cover rectangle profile count differs")
            equivalent(profiles["records"][0], {"id": 0, "key": [[[{"entity": i}], 1] for i in range(5, 9)],
                "shape": [[round(p[1]["position"][axis]*1e6) for axis in ("x", "y")] for p in expected[:4]]}, "cover rectangle profile")
            moves = [f for f in extras["body_features"] if f.get("result_body_ids") == [cover]]
            copies = [f for f in extras["body_features"] if f.get("result_body_ids") == [scratch]]
            need(len(moves) == len(copies) == 1, "cover placement/scratch copy is missing/ambiguous")
            self.move(moves[0], cover, cover, origin, False, "native cover placement")
            self.move(copies[0], obstacle, scratch, [0, 0, 0], True, "native containment copy")
            containment = cert["containment"]
            need(containment["target_original_body_id"] == obstacle and containment["operation"] == "cut"
                 and containment["keep_tools"] is True and containment["tool_body_ids"] == [cover], "native containment operation differs")
            cuts = [f for f in extras["body_features"] if f["feature_id"] in containment["cut_feature_ids"]]
            need(len(containment["cut_feature_ids"]) == len(cuts) == 1, "native containment cut coverage differs")
            cut = cuts[0]
            need(cut["type"] == "combine" and cut["target_body_id"] == scratch and cut["tool_body_ids"] == [cover]
                 and cut["operation"] == "cut" and cut["keep_tools"] is True, "saved native containment cut differs")
            need(sketch["feature_id"] < extrude["feature_id"] < moves[0]["feature_id"] < cut["feature_id"]
                 and copies[0]["feature_id"] < cut["feature_id"], "native containment feature order differs")
            raw = containment["raw_native_topology"]
            need(raw["body_id"] == scratch, "empty native topology belongs to another body")
            equivalent(raw["faces"], [], "native containment faces")
            equivalent(raw["edges"], [], "native containment edges")
            equivalent(containment["native_topology_counts"], {"faces": 0, "edges": 0}, "native containment counts")
            for key in ("native_query_error_count", "native_replay_error_count"):
                need(integer(containment[key], "containment "+key) == 0, "native containment errors")
            query = cert["module_cover_native_query"]
            need(query["exact"] is True, "module/cover query is not native exact")
            pair = query["pair"]
            native_pair(pair, module, cover, {module: self.occurrences[module], cover: {"occurrence_id": cert["cover_occurrence_id"]}}, "module/cover native pair")
            spatial_pair(pair, {module: self.metrics[module], cover: cover_metrics[cover]}, "module/cover native pair")
            need(pair["interfering"] is False and pair["overlap_volume_mm3"] == 0
                 and pair["minimum_clearance_mm"] >= MARGIN, "native cover does not prove positive clearance")
            equivalent(cert["conservative_minimum_clearance_mm"], pair["minimum_clearance_mm"], "conservative cover lower bound")
            self.cache[(identifier, side, module, obstacle, 0)] = pair["minimum_clearance_mm"]
            used["sketches"].add(sketch["feature_id"])
            used["extrudes"].add(extrude["feature_id"])
            used["body_features"].update(f["feature_id"] for f in (moves[0], copies[0], cut))
        for table, rows in extras.items():
            need(len(rows) == len(used[table]) and {f["feature_id"] for f in rows} == used[table],
                 "undeclared/reused native cover geometry: "+table)
        self.ready = True

    def distance(self, identifier, side, module, obstacle, x):
        self.prepare()
        key = (identifier, side, module, obstacle, x)
        need(key in self.cache, "cover certificate context differs or does not cover this position")
        return self.cache[key]


def policy(row, first, second, occurrences, *, frame=False, label, covers=None, metrics=None):
    need(row["stationary"]["body_id"] == second
         and row["stationary"]["occurrence_id"] == occurrences[second]["occurrence_id"],
         label + " stationary occurrence differs")
    if row.get("method") == "native_containing_cover":
        need("pair" not in row and "exact" not in row, "derived cover row falsely declares a direct native pair")
        distance = covers.distance(row["containing_cover_certificate_id"], row["module_side"], first, second, 0)
        equivalent(row["conservative_minimum_clearance_mm"], distance, "conservative nominal lower bound")
        pair = {"interfering": False, "overlap_volume_mm3": 0, "minimum_clearance_mm": distance}
    else:
        need(row.get("method", "native_direct") == "native_direct" and row["exact"] is True,
             label + " is not an exact direct query")
        native_pair(row["pair"], first, second, occurrences, label)
        spatial_pair(row["pair"], metrics, label)
        pair = row["pair"]
    clear = pair["interfering"] is False and pair["overlap_volume_mm3"] == 0
    contact = bool(frame and clear and pair["minimum_clearance_mm"] == 0)
    passed = bool(clear and (pair["minimum_clearance_mm"] >= MARGIN or contact))
    for key, expected in (("no_penetration", clear),
                          ("intentional_frame_seat_contact", contact),
                          ("nominal_contact_policy_pass", passed)):
        need(row[key] is expected, label + " derived " + key + " differs")
    return passed


def validate_matrix(root, integration):
    """Return checked counts; honest native blockers/unqualified travel may pass."""
    root = Path(root)
    params = json.loads((root/"parameters.json").read_text(encoding="utf-8"))
    assembly, native = params["assembly_parts"], params["native_model"]
    need(integration["run_complete"] is True, "native run is incomplete")
    need(integration["revision"] == "NIW3", "revision differs")
    for key in ("physical_fit_qualified", "silent_behavior_qualified",
                "complete_chassis_integration_qualified", "shared_desktop_modified"):
        need(integration[key] is False, "unsupported " + key)
    need(integration["canonical_saved_file_unchanged"] is True, "canonical source changed")
    for key in ("source_error_count", "native_final_error_count"):
        need(integer(integration[key], key) == 0, "native replay errors")
    for key, expected in (("source_features", native["features"]),
                          ("source_named_views", native["native_named_views"]),
                          ("source_active_body_count", native["native_active_body_count"])):
        integer(integration[key], key)
        need(integration[key] == expected, key + " differs from parameters")
    source = roster(integration["source_occurrences"], "source roster")
    source_metrics = body_metrics(integration["source_body_metrics"], "source metrics")
    source_binding = integration["inputs"]["source"]
    need(source_binding["path"] == native["source"] and source_binding["sha256"] == native["source_sha256"],
         "canonical native source binding differs from parameters")
    source_model = bound_model(root, source_binding)
    need(len(source_model["document"]["history"]["features"]) == native["features"]
         and len(source_model["views"]) == native["native_named_views"], "saved source feature/view counts differ")
    need(set(source) == active_native_bodies(source_model), "source body identities differ from saved native history")
    saved_source = model_occurrences(source_model)
    for body, occurrence in source.items():
        need(saved_occurrence(saved_source, body, "canonical source") == occurrence["occurrence_id"],
             "source occurrence identity differs from saved native model")
    need(len(source) == native["native_active_body_count"] and set(source) == set(source_metrics),
         "source active-body coverage differs")
    excluded = set(EXCLUSIONS)
    for side in ("L", "R"):
        for suffix in REPLACED_SUFFIXES:
            excluded.add(integer(assembly[side+" "+suffix], "replaced source body", minimum=1))
    excluded.add(integer(assembly["stationary frame"], "old frame", minimum=1))
    need(excluded <= set(source), "declared exclusions are absent from source roster")
    declared = integration["replaced_or_uninstalled_bodies"]
    need(isinstance(declared, dict) and all(isinstance(k, str) and k == str(int(k)) for k in declared),
         "exclusion keys are not canonical body identifiers")
    need({int(key) for key in declared} == excluded, "exclusions differ from parameters and declared scope")
    expected_retained = set(source)-excluded
    retained = roster(integration["retained_source_occurrences"], "retained roster")
    need(set(retained) == expected_retained, "retained obstacle roster omits/adds a source body")
    for identifier, row in retained.items():
        need(row["occurrence_id"] == source[identifier]["occurrence_id"], "retained occurrence differs from source")
    need(integer(integration["retained_source_body_count"], "retained body count") == len(retained),
         "retained body count differs")
    moving_lists = [assembly["input moving bodies "+side] for side in ("L", "R")]
    moving = []
    for values in moving_lists:
        need(isinstance(values, list) and values, "input roster is empty")
        moving.extend(integer(value, "input body", minimum=1) for value in values)
    need(len(moving) == len(set(moving)) and set(moving) <= expected_retained,
         "moving input bodies are duplicated/excluded/missing")
    need(integration["retained_input_body_ids"] == sorted(moving), "retained input IDs differ from parameters")
    interval = assembly["input adjustment travel mm"]
    need(isinstance(interval, list) and len(interval) == 2, "travel domain differs")
    for x in interval:
        number(x, "travel endpoint")
    need(interval[0] < 0 < interval[1], "travel domain must include nominal position")
    equivalent(integration["input_translation_domain_X_mm"], interval, "travel domain")
    equivalent(integration["input_translation_numeric_margin_mm"], MARGIN, "travel margin")
    imports = integration["actual_imports"]
    modules = {side: body_metrics(imports[side+"_module_body_metrics"], side+" module metrics")
               for side in ("left", "right")}
    for side, count_key in (("left", "left_module_added_body_count"), ("right", "right_module_copy_body_count")):
        integer(imports[count_key], count_key, minimum=1)
        need(imports[count_key] == len(modules[side]), side+" module count differs")
    need(len(modules["left"]) == len(modules["right"]), "opposite module body counts differ")
    frame = integer(imports["candidate_frame_body_id"], "candidate frame", minimum=1)
    imported_ids = set(modules["left"])|set(modules["right"])|{frame}
    need(len(imported_ids) == len(modules["left"])+len(modules["right"])+1
         and imported_ids.isdisjoint(source), "imported body identities overlap")
    imported = roster(imports["imported_occurrences"], "imported roster")
    need(set(imported) == imported_ids, "imported occurrence coverage differs")
    need({r["occurrence_id"] for r in imported.values()}.isdisjoint(r["occurrence_id"] for r in source.values()),
         "imported occurrence identities overlap source")
    need(set(body_metrics([integration["candidate_frame_metrics"]], "frame metrics")) == {frame},
         "candidate frame metrics differ")
    need(integer(integration["native_final_active_body_count"], "final active-body count") == len(source)+len(imported_ids),
         "final active-body count differs")
    occurrences = {identifier: {**row, **source_metrics.get(identifier, {})} for identifier, row in {**source, **imported}.items()}
    metrics = {**source_metrics, **modules["left"], **modules["right"], frame: integration["candidate_frame_metrics"]}
    covers = CoverEvidence(root, integration, occurrences, modules, metrics)
    expected_nominal = {(side, body, obstacle) for side, bodies in modules.items()
                        for body in bodies for obstacle in expected_retained|{frame}}
    nominal = {}
    for row in integration["nominal_pairs"]:
        key = (row["module_side"], row["module_body_id"], row["stationary"]["body_id"])
        need(key in expected_nominal and key not in nominal, "duplicate/unexpected nominal query")
        need(row.get("candidate_frame_pair", False) is (key[2] == frame), "nominal frame classification differs")
        policy(row, key[1], key[2], occurrences, frame=key[2] == frame, label="nominal "+str(key), covers=covers, metrics=metrics)
        nominal[key] = row
    need(set(nominal) == expected_nominal, "nominal query matrix is incomplete")
    expected_opposite = {(left, right) for left in modules["left"] for right in modules["right"]}
    opposite = {}
    for row in integration["opposite_module_pairs"]:
        need(row.get("method", "native_direct") == "native_direct", "opposite modules require their direct native query")
        bodies = {row["pair"]["body_a"], row["pair"]["body_b"]}
        keys = [key for key in expected_opposite if set(key) == bodies]
        need(len(keys) == 1 and keys[0] not in opposite, "duplicate/unexpected opposite-module query")
        key = keys[0]
        stationary = row["stationary"]["body_id"]
        need(stationary in key, "opposite stationary body differs")
        opposite_moving = key[1] if stationary == key[0] else key[0]
        policy(row, opposite_moving, stationary, occurrences, label="opposite "+str(key), metrics=metrics)
        opposite[key] = row
    need(set(opposite) == expected_opposite, "opposite-module query matrix is incomplete")
    expected_travel = {(side, body, obstacle) for side, bodies in modules.items()
                       for body in bodies for obstacle in moving}
    travel = {}
    unqualified = []
    for row in integration["input_travel_pairs"]:
        key = (row["module_side"], row["module_body_id"], row["input_body_id"])
        need(key in expected_travel and key not in travel, "duplicate/unexpected input-travel query")
        need(row["input_occurrence_id"] == source[key[2]]["occurrence_id"], "travel occurrence differs")
        need(row["poses_restored"] is True, "input travel pose was not restored")
        samples = row["samples"]
        need(isinstance(samples, list) and samples, "input-travel witnesses are empty")
        positions, mathematical_samples, witness_sources = [], [], []
        has_cover_witness = False
        for sample in samples:
            x = number(sample["X_mm"], "travel witness X")
            need(interval[0] <= x <= interval[1] and x not in positions, "travel witness is duplicated/outside domain")
            positions.append(x)
            if sample.get("method") == "native_containing_cover":
                need("native_pair" not in sample and "exact" not in sample,
                     "cover travel sample falsely declares a direct native pair")
                distance = covers.distance(sample["containing_cover_certificate_id"], key[0], key[1], key[2], x)
                equivalent(sample["conservative_minimum_clearance_mm"], distance, "conservative travel lower bound")
                if x == 0:
                    need(nominal[key].get("method") == "native_containing_cover"
                         and sample["containing_cover_certificate_id"] == nominal[key]["containing_cover_certificate_id"],
                         "nominal cover travel witness differs")
                # coverage() consumes these three scalar fields. This temporary
                # adapter is Lipschitz arithmetic, not a stored/native query.
                mathematical_samples.append({"X_mm": x, "native_pair": {
                    "interfering": False, "overlap_volume_mm3": 0, "minimum_clearance_mm": distance}})
                witness_sources.append({"X_mm": x, "method": "native_containing_cover",
                                        "containing_cover_certificate_id": sample["containing_cover_certificate_id"]})
                has_cover_witness = True
            else:
                need(sample.get("method", "native_direct") == "native_direct", "unknown travel witness method")
                native_pair(sample["native_pair"], key[1], key[2], occurrences, "travel witness "+str(key))
                spatial_pair(sample["native_pair"], metrics, "travel witness "+str(key), {key[2]: [x, 0, 0]})
                if x == 0:
                    need(nominal[key].get("method", "native_direct") == "native_direct", "nominal travel method differs")
                    equivalent(sample["native_pair"], nominal[key]["pair"], "nominal travel witness")
                mathematical_samples.append(sample)
                witness_sources.append({"X_mm": x, "method": "native_direct"})
        need(0 in positions, "input travel lacks its nominal witness")
        certificate = coverage(mathematical_samples, interval)
        if certificate["qualified"]:
            need(all(s["native_pair"]["interfering"] is False and s["native_pair"]["overlap_volume_mm3"] == 0
                     and s["native_pair"]["minimum_clearance_mm"] >= MARGIN for s in mathematical_samples),
                 "continuous qualification contradicts an explicit native failing witness")
        if has_cover_witness:
            certificate["witness_sources"] = witness_sources
        equivalent(row["continuous_translation_certificate"], certificate, "continuous travel certificate")
        if not certificate["qualified"]:
            unqualified.append({"module_side": key[0], "module_body_id": key[1], "input_body_id": key[2]})
        travel[key] = row
    need(set(travel) == expected_travel, "input-travel query matrix is incomplete")
    all_rows = list(nominal.values())+list(opposite.values())
    blockers = [row for row in all_rows if not row["nominal_contact_policy_pass"]]
    equivalent(integration["nominal_blockers"], blockers, "nominal blocker summary")
    need(integration["nominal_no_interference_and_contact_policy_pass"] is (not blockers),
         "nominal pass summary differs")
    cover_count = sum(row.get("method") == "native_containing_cover" for row in all_rows)
    need(integer(integration["nominal_exact_pair_count"], "nominal exact-pair total") == len(all_rows)-cover_count,
         "nominal exact-pair total differs")
    need(integer(integration["nominal_screen_count"], "nominal screen total") == len(all_rows), "nominal screen total differs")
    need(integer(integration["nominal_containing_cover_count"], "nominal cover total") == cover_count, "nominal cover total differs")
    equivalent(integration["input_travel_unqualified_pairs"], unqualified, "unqualified input summary")
    need(integration["all_module_vs_input_translation_pairs_continuously_qualified"] is (not unqualified),
         "continuous input pass summary differs")
    return {"retained_obstacles": len(retained), "nominal_pairs": len(nominal),
            "opposite_module_pairs": len(opposite), "input_travel_pairs": len(travel),
            "direct_native_pairs": len(all_rows)-cover_count, "conservative_cover_certificates": cover_count,
            "nominal_blockers": len(blockers), "unqualified_input_pairs": len(unqualified),
            "physical_release": "HOLD"}


def validate_r1_transfer(root, record):
    """Validate R1 subtraction and transfer, preserving the honest donor screen."""
    # Imported at call time because the artifact validator imports this module.
    from validate_indoor_wheel import native_subtractions
    root = Path(root).resolve()
    need(record["revision"] == "NIW3-R1" and record["run_complete"] is True, "R1 transfer is incomplete")
    for key in ("physical_fit_qualified", "silent_behavior_qualified", "shared_desktop_modified"):
        need(record[key] is False, "R1 unsupported "+key)
    need(record["canonical_saved_file_unchanged"] is True, "R1 canonical source changed")
    inputs = record["inputs"]
    binding = inputs["donor_integration"]
    donor_path = (root/binding["path"]).resolve()
    need(donor_path.is_relative_to(root), "R1 donor path escapes repository")
    donor_bytes = donor_path.read_bytes()
    need(hashlib.sha256(donor_bytes).hexdigest() == binding["sha256"], "R1 donor integration SHA differs")
    donor = json.loads(donor_bytes)
    donor_summary = validate_matrix(root, donor)
    for key, expected in (("donor_candidate", donor["native_chassis_candidate"]), ("canonical", donor["inputs"]["source"])):
        for field in ("path", "sha256"):
            need(inputs[key][field] == expected[field], "R1 "+key+" binding differs")
    original = bound_model(root, inputs["donor_candidate"])
    updated = bound_model(root, record["native_chassis_candidate"])
    cuts = record["native_root_flat_cuts"]
    need(isinstance(cuts, list) and len(cuts) == 4, "R1 needs the four symmetric root-flat cuts")
    modules = {side: next(iter(body_metrics(donor["actual_imports"][side+"_module_body_metrics"], side+" donor module")))
               for side in ("left", "right")}
    expected_cuts = {(side, modules[side], x, y, 98, 3, 9.2, 50)
                     for side, y in (("left", 51.9), ("right", -61.1)) for x in (21, -24)}
    actual_cuts = {(c["module_side"], c["module_body_id"], *c["origin_xyz_mm"], *c["size_xyz_mm"]) for c in cuts}
    need(actual_cuts == expected_cuts, "R1 cutter geometry differs from the symmetric root-flat scope")
    translated = [{"target_body_id": c["module_body_id"], "tool_body_id": c["cutter_body_id"],
                   "origin_mm": c["origin_xyz_mm"], "size_mm": c["size_xyz_mm"]} for c in cuts]
    native_subtractions(original, updated, translated, label="R1 full-chassis root relief", added_views=2)
    extra_bodies = updated["body_features"][len(original["body_features"]):]
    extra_history = updated["document"]["history"]["features"][len(original["document"]["history"]["features"]):]
    for index, cut in enumerate(cuts):
        need(cut["operation"] == "cut" and cut["keep_tools"] is False, "R1 reported operation is not subtractive")
        equivalent(cut["cut_feature_ids"], [extra_bodies[2*index+1]["feature_id"]], "R1 recorded cut feature")
        equivalent(cut["native_body_features"], extra_bodies[2*index:2*index+2], "R1 recorded body operations")
        equivalent(cut["native_history_features"], extra_history[4*index:4*index+4], "R1 recorded native history")
    history = updated["document"]["history"]["features"]
    need(integer(record["native_feature_count"], "R1 feature count") == len(history), "R1 native feature total differs")
    need(integer(record["native_final_error_count"], "R1 native errors") == 0, "R1 native errors")
    need(record["native_assembly_restored_to_saved_candidate"] is True, "R1 native assembly was not restored")
    occurrences = roster(donor["source_occurrences"]+donor["actual_imports"]["imported_occurrences"], "R1 donor occurrences")
    need(active_native_bodies(updated) == set(occurrences), "R1 active native body coverage differs")
    metrics = {**body_metrics(donor["source_body_metrics"], "R1 source metrics"),
               **body_metrics(donor["actual_imports"]["left_module_body_metrics"], "R1 left metrics"),
               **body_metrics(donor["actual_imports"]["right_module_body_metrics"], "R1 right metrics")}
    saved = model_occurrences(updated)
    for body, occurrence in occurrences.items():
        need(saved_occurrence(saved, body, "R1 saved source") == occurrence["occurrence_id"], "R1 saved occurrence identity differs")
    expected_fresh = {(r["module_side"], r["module_body_id"], r["input_body_id"]) for r in donor["input_travel_unqualified_pairs"]}
    fresh, query_count = {}, 0
    for row in record["fresh_retainer_travel_pairs"]:
        key = (row["module_side"], row["module_body_id"], row["input_body_id"])
        need(key in expected_fresh and key not in fresh, "duplicate/unexpected R1 fresh travel query")
        need(row["input_occurrence_id"] == occurrences[key[2]]["occurrence_id"] and row["poses_restored"] is True,
             "R1 input occurrence/pose differs")
        samples = row["samples"]
        need(len(samples) == 3 and {s["X_mm"] for s in samples} == {-2, 0, 1}, "R1 fresh endpoint coverage differs")
        for sample in samples:
            x = number(sample["X_mm"], "R1 travel position")
            need(sample.get("method", "native_direct") == "native_direct", "R1 endpoint is not a direct native witness")
            native_pair(sample["native_pair"], key[1], key[2], occurrences, "R1 fresh travel")
            # Removal guarantees the donor module box remains a containing box.
            spatial_pair(sample["native_pair"], metrics, "R1 fresh travel", {key[2]: [x, 0, 0]})
            query_count += 1
        certificate = coverage(samples, donor["input_translation_domain_X_mm"])
        if certificate["qualified"]:
            need(all(s["native_pair"]["interfering"] is False and s["native_pair"]["overlap_volume_mm3"] == 0
                     and s["native_pair"]["minimum_clearance_mm"] >= MARGIN for s in samples),
                 "R1 continuous qualification contradicts an explicit failing witness")
        equivalent(row["continuous_translation_certificate"], certificate, "R1 continuous travel certificate")
        fresh[key] = certificate
    need(set(fresh) == expected_fresh and len(expected_fresh) == 2, "R1 fresh travel matrix is incomplete")
    qualified = donor_summary["input_travel_pairs"]-len(expected_fresh)+sum(c["qualified"] for c in fresh.values())
    total = donor_summary["input_travel_pairs"]
    passed = qualified == total
    need(record["all_module_vs_input_translation_pairs_continuously_qualified"] is passed, "R1 full-travel summary differs")
    transfer = record["monotonic_transfer"]
    counts = {"donor_nominal_direct_native_pair_count": donor_summary["direct_native_pairs"],
              "donor_nominal_containing_cover_count": donor_summary["conservative_cover_certificates"],
              "donor_nominal_screen_count": donor_summary["nominal_pairs"]+donor_summary["opposite_module_pairs"],
              "donor_input_travel_pair_count": total, "donor_input_travel_qualified_count": total-len(expected_fresh),
              "fresh_retainer_travel_pair_count": len(fresh), "transferred_nominal_screen_count": donor_summary["nominal_pairs"]+donor_summary["opposite_module_pairs"],
              "r1_input_travel_qualified_count": qualified, "new_direct_native_query_count": query_count}
    for key, expected in counts.items():
        need(integer(transfer[key], "R1 "+key) == expected, "R1 transfer count differs: "+key)
    need(transfer["complete_81_pair_matrix_rerun"] is False and transfer["qualified"] is passed,
         "R1 transfer method/qualification differs")
    symmetry = record["symmetry"]
    equivalent(symmetry["module_body_ids"], [modules["left"], modules["right"]], "R1 symmetry bodies")
    equivalent(symmetry["rotation_quaternion_xyzw"], [0, 0, 1, 0], "R1 symmetry rotation")
    equivalent(symmetry["pivot_xyz_mm"], [0, 0, 123], "R1 symmetry pivot")
    equivalent(symmetry["translation_xyz_mm"], [0, 0, 0], "R1 symmetry translation")
    copies = [(index, f) for index, f in enumerate(original["body_features"])
              if f.get("type") == "move_copy" and f.get("result_body_ids") == [modules["right"]]]
    need(len(copies) == 1, "R1 donor symmetry native copy is missing/ambiguous")
    copy_index, native_copy = copies[0]
    need(native_copy["copy"] is True and native_copy["body_ids"] == [modules["left"]], "R1 donor symmetry native source differs")
    equivalent(native_copy["rotation"], symmetry["rotation_quaternion_xyzw"], "R1 actual donor symmetry rotation")
    equivalent(native_copy["pivot"], {"x": 0, "y": 0, "z": 123}, "R1 actual donor symmetry pivot")
    equivalent(native_copy["translation"], {"x": 0, "y": 0, "z": 0}, "R1 actual donor symmetry translation")
    for feature in original["body_features"][copy_index+1:]:
        need(not (feature.get("type") == "combine" and feature["target_body_id"] in modules.values())
             and not (feature.get("type") == "move_copy" and feature["copy"] is False
                      and set(feature["body_ids"]).intersection(modules.values())), "R1 donor symmetry geometry changed after copying")
    bijection = symmetry["cutter_index_bijection_left_to_right"]
    need(len(bijection) == 2 and {i for i, _ in bijection} == {i for i, c in enumerate(cuts) if c["module_side"] == "left"}
         and {j for _, j in bijection} == {j for j, c in enumerate(cuts) if c["module_side"] == "right"}, "R1 cutter symmetry coverage differs")
    for left, right in bijection:
        a, b = cuts[left], cuts[right]
        equivalent(b["origin_xyz_mm"], [-a["origin_xyz_mm"][0]-a["size_xyz_mm"][0], -a["origin_xyz_mm"][1]-a["size_xyz_mm"][1], a["origin_xyz_mm"][2]], "R1 mirrored cutter")
        equivalent(b["size_xyz_mm"], a["size_xyz_mm"], "R1 mirrored cutter size")
    need(symmetry["qualified"] is True, "R1 symmetry summary differs")
    belt = record["belt_preservation"]
    params = json.loads((root/"parameters.json").read_text(encoding="utf-8"))["assembly_parts"]
    belt_ids = {params[side+" belt"] for side in ("L", "R")}
    bounds = belt["native_belt_bounds"]
    need(len(bounds) == 2 and {b["source_belt_body_id"] for b in bounds} == belt_ids, "R1 belt coverage differs")
    for row in bounds:
        box = metrics[row["source_belt_body_id"]]
        equivalent(row["source_native_bbox_min_mm"], box["bbox_min"], "R1 belt lower bounds")
        equivalent(row["source_native_bbox_max_mm"], box["bbox_max"], "R1 belt upper bounds")
        need(all(c["origin_xyz_mm"][1]+c["size_xyz_mm"][1] < box["bbox_min"][1]
                 or c["origin_xyz_mm"][1] > box["bbox_max"][1] for c in cuts), "R1 cutters enter a belt axial envelope")
        need(row["all_four_cutters_axially_disjoint"] is True, "R1 belt-disjoint summary differs")
    for flag in ("donor_findings_preserved", "raw_reference_overlaps_remain_findings"):
        need(belt[flag] is True, "R1 belt finding summary differs")
    need(transfer["donor_positive_belt_intersections_retained"] is True, "R1 donor belt findings were hidden")
    return {"transferred_nominal_screens": counts["transferred_nominal_screen_count"],
            "fresh_retainer_native_queries": query_count, "input_travel_pairs": total,
            "qualified_input_travel_pairs": qualified, "donor_unqualified_input_pairs": len(expected_fresh),
            "donor_nominal_blockers": donor_summary["nominal_blockers"], "physical_release": "HOLD"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--integration", type=Path, default=Path("design/indoor-wheel-2026-10-17/chassis-integration.json"))
    args = parser.parse_args()
    try:
        record = json.loads((args.root/args.integration).read_text(encoding="utf-8"))
        result = (validate_r1_transfer if record.get("revision") == "NIW3-R1" else validate_matrix)(args.root, record)
    except (ValueError, KeyError, TypeError, IndexError, OSError, zipfile.BadZipFile) as error:
        print("FAIL " + str(error))
        return 1
    print("PASS "+record["revision"]+" matrix: " + json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
