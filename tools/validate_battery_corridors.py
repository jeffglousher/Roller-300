"""Validate current battery-corridor evidence without CAD calls or file writes.

Failed native trials are valid findings. Pass flags, obstacle coverage and
contact exceptions must faithfully describe every retained exact query.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import zipfile


SOURCE_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
EXCLUDED = {373, 374, 825, 826, 827, 828, 829}
PLANNING = {825, 826, 827, 828, 829}
ACTIVE = {
    1, 2, 3, 4, 5, 9, 10, 11, 12, 13, 14, 18, 19, 20, 21, 22, 26, 27,
    28, 29, 30, 31, 32, 224, 227, 301, 309, 357, 358, 367, 368, 373, 374,
    376, 377, 378, 380, 381, 382, 383, 384, 387, 412, 437, 440, 445, 446,
    447, 448, 449, 450, 451, 452, 453, 454, 455, 456, 457, 458, 459, 460,
    461, 505, 540, 541, 558, 575, 663, 664, 689, 825, 826, 827, 828, 829,
}
NEUTRAL = {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]}
CURRENT = "CURRENT_850_ALLOCATION"
SMALL = "TATTU_1300_3S_75C_XT60"
LARGE = "GENS_ACE_2200_3S_ADVENTURE_XT60_GT"
OFFSET = "GENS_2200_Y_OFFSET_NEG1P5MM"


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _number(value):
    return type(value) in (int, float) and math.isfinite(value)


def _vector(value, length=3):
    return isinstance(value, list) and len(value) == length and all(map(_number, value))


def _id(value):
    return type(value) is int and value > 0


def _digest(path):
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def _unique(rows, key, label):
    _need(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
          f"{label}: expected record list")
    ids = [row.get(key) for row in rows]
    _need(all(map(_id, ids)) and len(set(ids)) == len(ids), f"{label}: duplicate/invalid IDs")
    return dict(zip(ids, rows))


def _pair(row, stationary, moving, support):
    _need(row.get("exact") is True and row.get("stationary") == stationary,
          "Native row is inexact or its stationary identity differs")
    pair = row["pair"]
    sides = [(pair.get(f"body_{s}"), pair.get(f"occurrence_{s}")) for s in ("a", "b")]
    _need(all(_id(value) for side in sides for value in side), "Invalid native pair identity")
    fixed = (stationary["body_id"], stationary["occurrence_id"])
    _need(sides.count(fixed) == 1, "Native pair does not contain its declared stationary body/occurrence")
    other = sides[1 - sides.index(fixed)]
    _need(other != fixed and (moving is None or other == moving), "Native moving identity differs")
    for key in ("minimum_clearance_mm", "overlap_volume_mm3"):
        _need(_number(pair.get(key)) and pair[key] >= 0, f"Invalid native {key}")
    _need(type(pair.get("interfering")) is bool and type(pair.get("below_clearance")) is bool,
          "Native intersection/clearance flags must be Boolean")
    _need(all(_vector(pair.get(f"closest_point_{s}")) for s in ("a", "b")),
          "Invalid native closest-point coordinates")
    distance, overlap = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
    clear = not pair["interfering"] and overlap == 0
    contact = clear and stationary["body_id"] in support and distance == 0
    if contact:
        _need(all(abs(pair[f"closest_point_{s}"][2] - 102) <= 1e-7 for s in ("a", "b")),
              "Supported contact is not on the declared cradle floor plane")
    passed = clear and (distance >= .01 or contact)
    return other, passed, contact, distance


def _check(section, obstacles, moving=None, support=frozenset()):
    _need(support <= {664}, "Only retained cradle664 can permit supported zero clearance")
    rows = section["pairs"]
    by_body = _unique([row["stationary"] for row in rows], "body_id", "Query obstacle roster")
    _need(set(by_body) == set(obstacles), "Native check omits/adds a declared obstacle")
    _need(type(section.get("query_count")) is int and section["query_count"] == len(rows),
          "Native query count differs from complete coverage")
    blockers, distances = [], []
    for row in rows:
        stationary = obstacles[row["stationary"]["body_id"]]
        actual, passed, contact, distance = _pair(row, stationary, moving, support)
        if moving is None:
            moving = actual
        _need(row.get("no_penetration_and_contact_policy_pass") is passed,
              "Native row pass flag differs from exact overlap/distance policy")
        _need(row.get("intentional_zero_clearance_support_contact") is contact,
              "Native row support-contact flag differs from policy")
        if not passed:
            blockers.append(stationary["body_id"])
        distances.append(distance)
    _need(distances and section.get("pass") is (not blockers), "Native aggregate pass flag differs")
    _need(section.get("blocking_body_ids") == blockers, "Native blockers differ from failed rows")
    _need(_number(section.get("minimum_clearance_mm"))
          and section["minimum_clearance_mm"] == min(distances), "Native aggregate minimum differs")
    return moving


def _sweep(record, origin, size, translation):
    sweep = record["swept_volume_mm"]
    _need(_vector(origin) and _vector(size) and all(v > 0 for v in size), "Invalid body box")
    _need(_vector(sweep.get("origin")) and _vector(sweep.get("size"))
          and _vector(sweep.get("Z_translation_range"), 2), "Invalid swept-prism dimensions")
    _need(sweep["origin"] == origin and sweep["size"] == [*size[:2], size[2] + translation]
          and sweep["Z_translation_range"] == [0, translation], "Swept prism does not cover the full declared lift")


def _validate(root, model, proof, candidates):
    source = root / "Roller-300.nbcad"
    _need(proof.get("source") == "Roller-300.nbcad" and _digest(source) == SOURCE_SHA
          and proof.get("source_sha256") == SOURCE_SHA and proof.get("revision") == "S31",
          "Battery proof canonical/source binding differs")
    with zipfile.ZipFile(source) as archive:
        _need(model == json.loads(archive.read("model.json")), "Supplied model differs from canonical archive")
    for path_key, hash_key, expected in (
        ("verification_tool", "verification_tool_sha256", "tools/check_battery_corridors.py"),
        ("candidate_definitions", "candidate_definitions_sha256", "design/battery-body-candidates.json"),
    ):
        _need(proof.get(path_key) == expected and proof.get(hash_key) == _digest(root / expected),
              f"Battery proof {path_key} SHA binding differs")
    _need(candidates == json.loads((root / proof["candidate_definitions"]).read_text(encoding="utf-8")),
          "Supplied candidate definitions differ from their bound file")
    params = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    _need(params["revision"] == "S31" and params["native_model"]["source_sha256"] == SOURCE_SHA,
          "Current parameter/source binding differs")
    features = model["document"]["history"]["features"]
    _need(len(features) == 2818 and all(f["status"]["state"] == "ok" for f in features)
          and len(model["views"]) == 40, "Saved feature/view replay metadata differs")
    for key, expected in (("source_features", 2818), ("source_errors", 0),
                          ("source_named_views", 40), ("source_active_bodies", 75)):
        _need(type(proof.get(key)) is int and proof[key] == expected, f"Battery proof {key} differs")
    _need(type(proof.get("schema_version")) is int and proof["schema_version"] == 1
          and proof.get("hood_removed_for_lift") is True
          and proof.get("canonical_saved_file_unchanged") is True
          and proof.get("inactive_consumed_front_body591") is True, "Battery proof state differs")
    for key in ("cradle_removal_initial_contact_qualified", "complete_equipment_or_physical_service_qualified", "battery_selected"):
        _need(proof.get(key) is False, f"Battery proof promotes unqualified {key}")
    _need(set(proof["exclusions"]) == {str(b) for b in EXCLUDED}, "Baseline exclusions differ")
    boxes = _unique(proof["source_body_bboxes"], "id", "Source bounding-box roster")
    roster = _unique(proof["source_occurrences"], "body_id", "Source occurrence roster")
    _need(set(boxes) == set(roster) == ACTIVE and len(ACTIVE) == 75,
          "Source bbox/occurrence roster differs from current75 active bodies")
    structure = model["assembly"]["component_structure"]
    definitions = _unique(structure["definitions"], "id", "Saved definitions")
    occurrences = _unique(structure["occurrences"], "id", "Saved occurrences")
    _need(len({row["occurrence_id"] for row in roster.values()}) == 75,
          "Source occurrence identities are duplicated")
    for body, row in roster.items():
        _need(_id(row.get("occurrence_id")), "Invalid source occurrence identity")
        occ = occurrences[row["occurrence_id"]]
        definition = definitions[occ["component_id"]]
        _need(body in definition["body_ids"] and row["name"] == occ["name"]
              and occ["local_pose"] == NEUTRAL and definition["local_coordinate_system"] == NEUTRAL
              and occ.get("parent_occurrence_id") is None, "Source roster/body or world identity pose differs")
        bounds = boxes[body]
        _need(_vector(bounds.get("bbox_min")) and _vector(bounds.get("bbox_max"))
              and all(a <= b for a, b in zip(bounds["bbox_min"], bounds["bbox_max"])),
              "Source native bounding box is invalid")
    _need(proof["source_pack_bbox"] == boxes[689]
          and boxes[689]["bbox_min"] == [-60, -32.5, 102]
          and boxes[689]["bbox_max"] == [-28, 32.5, 127], "Source pack bounding box differs")
    _need([b-a for a, b in zip(boxes[827]["bbox_min"], boxes[827]["bbox_max"])] == [21, 26, 5],
          "Source distributor planning box dimensions differ")
    candidate_rows = candidates["candidates"]
    _need(candidates.get("selected_pack") is None and candidates.get("purchase_made") is False
          and candidates.get("received_measurements") is None and candidates.get("physical_fit_results") is None
          and candidates.get("native_fit_qualified") is False
          and candidates.get("electrical_or_runtime_selection_qualified") is False,
          "Candidate definitions promote selection, measurement or qualification")
    _need(len(candidate_rows) == 2 and {r["id"] for r in candidate_rows} == {SMALL, LARGE},
          "Battery candidate identities differ")
    candidate_by_id = {r["id"]: r for r in candidate_rows}
    _need(all(row.get(key) is False for row in candidate_rows
              for key in ("selected", "purchased", "measured_fit", "native_body_or_mount_authored")),
          "A body candidate promotes selection or fit")
    _need(candidate_by_id[SMALL]["planning_world_XYZ_mm"] == [38, 77, 24]
          and candidate_by_id[LARGE]["planning_world_XYZ_mm"] == [36, 112, 25], "Candidate body dimensions differ")
    trials = proof["trials"]
    _need([t["id"] for t in trials] == [CURRENT, SMALL, LARGE, OFFSET], "Battery trial roster differs")
    planning = {b: roster[b] for b in PLANNING}
    moving_ids = []
    offset_body = None
    for trial in trials:
        current = trial["id"] == CURRENT
        candidate = None if current else candidate_by_id[LARGE if trial["id"] == OFFSET else trial["id"]]
        size = [32, 65, 25] if current else candidate["planning_world_XYZ_mm"]
        origin = [-60, -32.5, 102] if current else [-44-size[0]/2, -size[1]/2, 102]
        if trial["id"] == OFFSET:
            origin = [-62, -57.5, 102]
        _need(trial["origin_mm"] == origin and trial["size_mm"] == size
              and trial.get("cradle_redesign_required") is (not current), "Battery trial origin/size/holder scope differs")
        _need(_number(trial.get("candidate_body_volume_mL"))
              and trial["candidate_body_volume_mL"] == math.prod(size)/1000, "Trial body volume differs")
        if candidate is not None:
            _need(trial.get("candidate") == candidate, "Embedded battery candidate differs")
        omitted = EXCLUDED | {689} | (set() if current else {664})
        static = {b: r for b, r in roster.items() if b not in omitted}
        lift = {b: r for b, r in static.items() if b != 461}
        support = {664} if current else set()
        body = _check(trial["static_with_hood"], static, (689, roster[689]["occurrence_id"]) if current else None, support)
        _sweep(trial, origin, size, 140)
        swept = _check(trial["continuous_lift_hood_removed"], lift, support=support)
        _check(trial["secondary_unselected_planning_static"], planning, body)
        _check(trial["secondary_unselected_planning_lift"], planning, swept)
        _need(all(map(_id, trial["retained_source_body_ids"]))
              and len(trial["retained_source_body_ids"]) == len(lift)
              and set(trial["retained_source_body_ids"]) == set(lift), "Declared retained lift bodies differ")
        if not current:
            _pair(trial["present_cradle_pair"], roster[664], body, set())
            moving_ids.append(body)
        moving_ids.append(swept)
        if trial["id"] == OFFSET:
            offset_body = body
    front = proof["front_distributor_rearrangement"]
    _need(front["source_planning_body_id"] == 827 and front["body_origin_mm"] == [25, -13, 171]
          and front["body_size_mm"] == [21, 26, 5]
          and front.get("complete_connected_interface_or_mount_qualified") is False,
          "Front distributor scope/origin/dimensions/qualification differs")
    _sweep(front, front["body_origin_mm"], front["body_size_mm"], 80)
    pack_rows = [r["stationary"] for r in front["static_with_hood"]["pairs"]
                 if (r["stationary"]["body_id"], r["stationary"]["occurrence_id"]) == offset_body]
    _need(len(pack_rows) == 1 and isinstance(pack_rows[0].get("name"), str),
          "Front distributor does not retain the offset2200 body")
    static = {b: r for b, r in roster.items() if b not in EXCLUDED | {689, 664}}
    static[offset_body[0]] = pack_rows[0]
    body = _check(front["static_with_hood"], static)
    swept = _check(front["continuous_lift_hood_removed"], {b: r for b, r in static.items() if b != 461})
    _check(front["secondary_unselected_planning_static"], planning, body)
    _check(front["secondary_unselected_planning_lift"], planning, swept)
    moving_ids.extend((body, swept))
    _need(len({b for b, _ in moving_ids}) == len(moving_ids)
          and len({o for _, o in moving_ids}) == len(moving_ids)
          and all(b not in ACTIVE and o not in occurrences for b, o in moving_ids),
          "Temporary native trial bodies/occurrences reuse a source or another trial identity")


def validate(root: Path, model: dict, proof: dict, candidates: dict) -> None:
    """Raise ValueError if source bindings or current native proof accounting differ."""
    try:
        _validate(Path(root), model, proof, candidates)
    except ValueError:
        raise
    except (KeyError, TypeError, IndexError, AttributeError, OSError, zipfile.BadZipFile) as error:
        raise ValueError(f"Malformed battery corridor evidence: {error}") from error
