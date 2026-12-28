"""Validate purchased-wheel body-band evidence without CAD calls or file writes.

The screen covers a temporary annulus and its declared axial sweep on each
side. Failed native trials remain valid findings. This does not qualify a
vendor bore, a mounted wheel/adapter, practical running clearance or strength.
"""

from __future__ import annotations

import json
import math
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import zipfile

from validate_battery_corridors import (
    ACTIVE, EXCLUDED, NEUTRAL, SOURCE_SHA, _check, _digest, _id, _need,
    _number, _unique, _vector,
)


DRAWING = "design/vendor/purchased-wheel/ampflow-10w-drawing.gif"
GENERATOR = "tools/check_purchased_wheel_envelope.py"
QUERY_TOOL = "tools/check_battery_corridors.py"
BASELINE = "design/battery-corridor-review.json"
DIAMETER = 254.508
BODY_WIDTH = 38.608
TRAVEL = .2
SWEEP_WIDTH = BODY_WIDTH + 2 * TRAVEL
PLANNING_BORE = 19.05
SHAFT_CLEARANCE = (PLANNING_BORE - 8) / 2
CENTERS = [130, 132, 134, -130, -132, -134]
SIDES = {
    "left": {"replaced": [13, 14], "hub": 4, "shaft": 1},
    "right": {"replaced": [30, 31], "hub": 21, "shaft": 18},
}


def _near(actual, expected, label, tolerance=1e-8):
    _need(_number(actual) and math.isclose(actual, expected, rel_tol=0, abs_tol=tolerance),
          f"Purchased-wheel {label} differs")


def _bounds(actual, expected, label):
    _need(_vector(actual), f"Purchased-wheel {label} is not a finite XYZ vector")
    for axis, (value, target) in enumerate(zip(actual, expected)):
        _near(value, target, f"{label} axis{axis}", 1e-3)


def _validate(root, model, proof):
    source = root / "Roller-300.nbcad"
    _need(proof.get("source") == "Roller-300.nbcad" and _digest(source) == SOURCE_SHA
          and proof.get("source_sha256") == SOURCE_SHA and proof.get("revision") == "S31",
          "Purchased-wheel canonical/source binding differs")
    with zipfile.ZipFile(source) as archive:
        _need(model == json.loads(archive.read("model.json")),
              "Supplied model differs from the canonical archive")
    for path_key, hash_key, expected in (
        ("drawing", "drawing_sha256", DRAWING),
        ("verification_tool", "verification_tool_sha256", GENERATOR),
    ):
        _need(proof.get(path_key) == expected and proof.get(hash_key) == _digest(root / expected),
              f"Purchased-wheel {path_key} SHA binding differs")
    _need(proof.get("source_parameters_sha256") == _digest(root / "parameters.json")
          and proof.get("shared_query_tool_sha256") == _digest(root / QUERY_TOOL),
          "Purchased-wheel parameter/query-tool SHA binding differs")
    executable = proof.get("native_executable")
    # Historical execution provenance survives parallel application updates.
    # It is not a claim that today's installed executable still has this hash.
    _need(isinstance(executable, str)
          and (PurePosixPath(executable).is_absolute() or PureWindowsPath(executable).is_absolute())
          and isinstance(proof.get("native_executable_sha256"), str)
          and re.fullmatch(r"[0-9a-fA-F]{64}", proof["native_executable_sha256"]) is not None,
          "Purchased-wheel historical native executable provenance is malformed")
    params = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
    _need(params["revision"] == "S31" and params["native_model"]["source_sha256"] == SOURCE_SHA
          and params["native_model"]["features"] == 2818
          and params["native_model"]["native_named_views"] == 40
          and params["native_model"]["native_active_body_count"] == 75,
          "Purchased-wheel current parameter/model metadata differs")
    expected_parts = {
        "L wheel": 13, "R wheel": 30,
        "L wheel metal hub": 4, "R wheel metal hub": 21,
        "L wheel shaft": 1, "R wheel shaft": 18,
    }
    _need(all(params["assembly_parts"].get(name) == body for name, body in expected_parts.items()),
          "Purchased-wheel retained/replaced component identities differ")
    features = model["document"]["history"]["features"]
    _need(len(features) == 2818 and all(f["status"]["state"] == "ok" for f in features)
          and len(model["views"]) == 40, "Purchased-wheel saved replay/view metadata differs")
    for key, expected in (("source_features", 2818), ("source_errors", 0), ("source_named_views", 40)):
        _need(type(proof.get(key)) is int and proof[key] == expected,
              f"Purchased-wheel {key} differs")
    _need(type(proof.get("schema_version")) is int and proof["schema_version"] == 1
          and proof.get("record_kind") == "Native conservative purchased-wheel body-band screening"
          and proof.get("canonical_saved_file_unchanged") is True,
          "Purchased-wheel schema/replay state differs")
    for key in ("physical_fit_qualified", "complete_vendor_wheel_fit_qualified",
                "adapter_authored", "wheel_selected", "strength_qualified"):
        _need(proof.get(key) is False, f"Purchased-wheel proof promotes unqualified {key}")
    _need(proof.get("owner") == "Roller-300"
          and type(proof.get("output_budget_bytes")) is int
          and proof["output_budget_bytes"] == 768 * 1024
          and isinstance(proof.get("output_release_condition"), str)
          and proof["output_release_condition"].strip(),
          "Purchased-wheel output ownership/budget differs")
    exclusions = proof["excluded_body_ids"]
    _need(isinstance(exclusions, dict) and set(exclusions) == {str(b) for b in EXCLUDED}
          and all(isinstance(reason, str) and reason.strip() for reason in exclusions.values()),
          "Purchased-wheel shared exclusions differ")
    omitted = proof["not_included"]
    _need(isinstance(omitted, list) and {
        "Undimensioned hub projections", "Retaining discs/spacer/end screw",
        "New positive-drive adapter", "Tyre deformation and loaded rolling radius",
        "Hands and actual driver handles",
    } <= set(omitted), "Purchased-wheel unqualified scope is incomplete")

    prior = json.loads((root / BASELINE).read_text(encoding="utf-8"))
    _need(prior.get("source_sha256") == SOURCE_SHA and prior.get("revision") == "S31"
          and prior.get("source_active_bodies") == 75,
          "Purchased-wheel reference battery proof source differs")
    _need(proof["source_occurrences"] == prior["source_occurrences"]
          and proof["source_body_bboxes"] == prior["source_body_bboxes"],
          "Purchased-wheel source roster/bboxes differ from the native baseline")
    roster = _unique(proof["source_occurrences"], "body_id", "Purchased-wheel source occurrences")
    boxes = _unique(proof["source_body_bboxes"], "id", "Purchased-wheel source bboxes")
    _need(set(roster) == set(boxes) == ACTIVE and len(ACTIVE) == 75,
          "Purchased-wheel source omits/adds a current active body")
    structure = model["assembly"]["component_structure"]
    definitions = _unique(structure["definitions"], "id", "Saved definitions")
    occurrences = _unique(structure["occurrences"], "id", "Saved occurrences")
    _need(len({r["occurrence_id"] for r in roster.values()}) == 75,
          "Purchased-wheel source occurrence identities are duplicated")
    for body, row in roster.items():
        _need(_id(row.get("occurrence_id")), "Invalid source occurrence identity")
        occ = occurrences[row["occurrence_id"]]
        definition = definitions[occ["component_id"]]
        _need(body in definition["body_ids"] and row["name"] == occ["name"]
              and occ["local_pose"] == NEUTRAL and definition["local_coordinate_system"] == NEUTRAL
              and occ.get("parent_occurrence_id") is None,
              "Purchased-wheel source body/world identity pose differs")
        box = boxes[body]
        _need(_vector(box.get("bbox_min")) and _vector(box.get("bbox_max"))
              and all(a <= b for a, b in zip(box["bbox_min"], box["bbox_max"])),
              "Purchased-wheel source bounding box is invalid")

    gauge = proof["gauge"]
    for key, expected in (("outer_diameter_mm", DIAMETER),
                          ("dimensioned_body_width_max_mm", BODY_WIDTH),
                          ("filled_axial_sweep_width_mm", SWEEP_WIDTH),
                          ("planning_bore_mm", PLANNING_BORE)):
        _near(gauge.get(key), expected, f"gauge {key}")
    _need(gauge.get("axis") == "Y" and _vector(gauge.get("center_xz_mm"), 2)
          and gauge["center_xz_mm"] == [0, 123]
          and _vector(gauge.get("axial_translation_interval_mm"), 2)
          and gauge["axial_translation_interval_mm"] == [-TRAVEL, TRAVEL],
          "Purchased-wheel gauge axis/centre/full endplay interval differs")
    tolerance_basis = gauge.get("drawing_tolerance_basis")
    _need(isinstance(tolerance_basis, str) and ".XX +/-.020" in tolerance_basis
          and ".XXX +.001" in tolerance_basis and "no minus bound" in tolerance_basis,
          "Purchased-wheel drawing tolerance uncertainty was changed")
    _need(isinstance(gauge.get("bore_basis"), str)
          and "not an accepted manufacturer fit interval" in gauge["bore_basis"],
          "Purchased-wheel planning bore was promoted to a manufacturer fit limit")
    _need(isinstance(gauge.get("shape_basis"), str)
          and "Hub projections beyond the band are not included" in gauge["shape_basis"],
          "Purchased-wheel band screen was promoted to complete mounted geometry")
    trials = proof["trials"]
    _need(isinstance(trials, list) and len(trials) == 6
          and [trial["center_y_mm"] for trial in trials] == CENTERS,
          "Purchased-wheel six side/centre trials differ")
    moving = None
    for trial, center in zip(trials, CENTERS):
        _need(_number(trial.get("center_y_mm")), "Invalid purchased-wheel trial centre")
        side = "left" if center > 0 else "right"
        ids = SIDES[side]
        _need(trial.get("side") == side
              and trial.get("excluded_replaced_body_ids") == ids["replaced"]
              and type(trial.get("retained_current_hub_body_id")) is int
              and trial["retained_current_hub_body_id"] == ids["hub"],
              "Purchased-wheel trial side/replacement/retained hub scope differs")
        limits = [center - SWEEP_WIDTH / 2, center + SWEEP_WIDTH / 2]
        _need(_vector(trial.get("axial_sweep_limits_mm"), 2), "Invalid wheel sweep limits")
        for actual, expected in zip(trial["axial_sweep_limits_mm"], limits):
            _near(actual, expected, "full axial sweep limit")
        _near(trial.get("mirrored_body_band_width_envelope_mm"),
              2 * (abs(center) + SWEEP_WIDTH / 2), "mirrored body-band width arithmetic")
        bbox = trial["native_gauge_bbox"]
        _need(_id(bbox.get("id")) and bbox["id"] not in ACTIVE,
              "Purchased-wheel gauge reuses a current source body identity")
        _bounds(bbox.get("bbox_min"), [-DIAMETER / 2, limits[0], 123 - DIAMETER / 2],
                "native gauge minimum")
        _bounds(bbox.get("bbox_max"), [DIAMETER / 2, limits[1], 123 + DIAMETER / 2],
                "native gauge maximum")
        for key in ("triangle_count", "vertex_count"):
            _need(type(bbox.get(key)) is int and bbox[key] > 0,
                  f"Purchased-wheel gauge {key} is invalid")
        obstacles = {b: row for b, row in roster.items()
                     if b not in EXCLUDED | set(ids["replaced"])}
        scope = trial["all_retained_scope"]
        moving = _check(scope, obstacles, moving)
        _need(moving[0] == bbox["id"] and moving[1] not in occurrences,
              "Purchased-wheel gauge bbox/query/temporary occurrence identity differs")
        shaft = next(row for row in scope["pairs"] if row["stationary"]["body_id"] == ids["shaft"])
        _need(shaft["no_penetration_and_contact_policy_pass"] is True
              and shaft["pair"]["interfering"] is False
              and shaft["pair"]["overlap_volume_mm3"] == 0,
              "Purchased-wheel planning annulus intersects its retained D8 shaft")
        _near(shaft["pair"]["minimum_clearance_mm"], SHAFT_CLEARANCE,
              "planning bore/retained shaft clearance", 1e-6)
        summary = trial["current_hub_excluded_summary"]
        _need(summary.get("excluded_body_ids") == [ids["hub"]]
              and isinstance(summary.get("basis"), str) and summary["basis"].strip(),
              "Purchased-wheel derived summary omits more than its current hub")
        nonhub = [row for row in scope["pairs"] if row["stationary"]["body_id"] != ids["hub"]]
        derived = {
            "pairs": nonhub, "query_count": summary["pair_count"], "pass": summary["pass"],
            "blocking_body_ids": summary["blocking_body_ids"],
            "minimum_clearance_mm": summary["minimum_clearance_mm"],
        }
        _check(derived, {b: row for b, row in obstacles.items() if b != ids["hub"]}, moving)


def validate(root: Path, model: dict, proof: dict) -> None:
    """Raise ValueError if bindings, native coverage, gauge or qualifications differ."""
    try:
        _validate(Path(root), model, proof)
    except ValueError:
        raise
    except (KeyError, TypeError, IndexError, AttributeError, OSError, StopIteration,
            zipfile.BadZipFile) as error:
        raise ValueError(f"Malformed purchased-wheel envelope evidence: {error}") from error


def validate_candidates(root: Path, proof: dict, candidates: dict) -> None:
    """Check that the decision register faithfully summarizes the validated proof.

    Call after validate(). This derives summaries from native rows, without
    reclassifying the missing hub/adapter as a qualified purchased assembly.
    """
    try:
        _need(type(candidates.get("schema_version")) is int and candidates["schema_version"] == 1
              and candidates.get("record_kind") == "Purchased wheel opportunity and candidate screening"
              and candidates.get("status") == "open_candidates_not_selected",
              "Purchased-wheel candidate register schema/status differs")
        for key in ("candidate_selected", "physical_fit_qualified", "wear_or_traction_test_performed",
                    "purchase_made", "canonical_geometry_changed"):
            _need(candidates.get(key) is False,
                  f"Purchased-wheel candidate register promotes unqualified {key}")
        baseline = candidates["baseline"]
        _need(baseline.get("revision") == "S31"
              and baseline.get("canonical_model") == "Roller-300.nbcad"
              and baseline.get("canonical_sha256") == SOURCE_SHA
              and baseline.get("shaft_cutting_permitted") is False,
              "Purchased-wheel candidate baseline/source differs")
        params = json.loads((root / "parameters.json").read_text(encoding="utf-8"))
        shaft_width = params["shafts"]["conservative_width_at_0p2mm_each_outward_mm"]
        _near(baseline.get("nominal_shaft_envelope_with_assumed_endplay_mm"),
              shaft_width, "candidate shaft envelope")
        review = candidates["native_body_band_review"]
        _need(review.get("path") == "design/purchased-wheel-envelope-review.json"
              and review.get("sha256") == _digest(root / review["path"]),
              "Purchased-wheel candidate native proof binding differs")
        _need(review.get("complete_vendor_wheel_fit_qualified") is False
              and review.get("canonical_saved_file_unchanged") is True,
              "Purchased-wheel candidate summary promotes complete fit or model changes")
        _need(type(review.get("exact_pair_queries")) is int
              and review["exact_pair_queries"] == sum(t["all_retained_scope"]["query_count"]
                                                       for t in proof["trials"]),
              "Purchased-wheel candidate query count differs")
        rows = review["trial_summaries"]
        _need(isinstance(rows, list) and len(rows) == len(proof["trials"]),
              "Purchased-wheel candidate trial summary coverage differs")
        for row, trial in zip(rows, proof["trials"]):
            retained, nonhub = trial["all_retained_scope"], trial["current_hub_excluded_summary"]
            _need(row.get("side") == trial["side"]
                  and _number(row.get("center_y_mm"))
                  and row["center_y_mm"] == trial["center_y_mm"]
                  and row.get("all_retained_scope_pass") is retained["pass"]
                  and row.get("blocking_current_hub_body_ids") == retained["blocking_body_ids"]
                  and row.get("excluding_only_current_hub_pass") is nonhub["pass"],
                  "Purchased-wheel candidate trial identity/pass/blockers differ")
            band_width = trial["mirrored_body_band_width_envelope_mm"]
            for key, expected in (
                ("minimum_excluding_hub_clearance_mm", nonhub["minimum_clearance_mm"]),
                ("mirrored_body_band_width_mm", band_width),
                ("known_band_and_uncut_shaft_envelope_lower_bound_mm", max(band_width, shaft_width)),
            ):
                _near(row.get(key), expected, f"candidate {key}")
        preferred = review["preferred_next_interface_trial_center_y_mm"]
        _need(_vector(preferred, 2) and preferred[0] > 0 and preferred[1] == -preferred[0]
              and all(center in CENTERS for center in preferred),
              "Purchased-wheel preferred study position is not a screened mirrored pair")
    except ValueError:
        raise
    except (KeyError, TypeError, IndexError, AttributeError, OSError) as error:
        raise ValueError(f"Malformed purchased-wheel candidate register: {error}") from error
