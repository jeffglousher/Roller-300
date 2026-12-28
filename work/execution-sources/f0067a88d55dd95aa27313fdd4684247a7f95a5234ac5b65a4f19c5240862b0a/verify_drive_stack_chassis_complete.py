"""Complete DS4/S31 recovery screen in one exclusively owned native helper.

No desktop, saved CAD, historical proof or canonical source is changed. Native
body-minus-filled-box emptiness certifies conservative enclosures before broad
phase culling; display bounds alone never establish separation. Remaining pairs
receive a boundary query AND unconditional Common. Positive boundary-distance
coverage closes continuous input travel only from proven nominal disjointness.
Invalid boundary witnesses retain raw diagnostics and never qualify a distance.
The frozen historical verifier and failed report remain unchanged.
"""
from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import zipfile

sys.dont_write_bytecode = True
from native_cad_client import NativeCadClient, DEFAULT_EXECUTABLE
from check_battery_corridors import EXCLUSIONS, occurrences, query
from check_indoor_wheel_integration import REPLACED_SUFFIXES, coverage, set_pose
from check_wheel_mount_chassis import (
    DONOR, DONOR_SHA, SOURCE_SHA, ROSTER, GEOMETRY,
)
from check_wheel_mount_common import topology_receipt

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "design/drive-stack-redesign-2026-10-18"
BUDGET = 2 * 1024 * 1024
STUDY_BUDGET = 64 * 1024 * 1024
MARGIN = .01
PADDING = .5
ROUNDING_GUARD = .000001
FROZEN_VERIFIER_SHA = "553aa8570663e1d66446a70220f74653fdf8f9a62c6a300cb23720b789665a88"
FAILED_REPORT_SHA = "41496168dda9180b6292905490f123af0de69a3b6250a6c24fded891117a552f"
HANDOFF_SHA = "a6d675863536f999ac9a69656a4597676cf9052c902ca9439191a0aefd09b801"
CANDIDATE_SHA = "639af14bcee15500b58e0b0ef2686f576925ee32ee4dfbb42cfef71ba8b29ed9"
FROZEN_ROSTER_CHECKER_SHA = "114024b9aed2cbea598451d4cdc25616897f9b9e91f45c9b91e90f5088db47ae"
ROLES = (
    "wheel-pulley", "wheel-core", "rotating-hub", "tread", "tread-ring",
    "inner-spacer", "bearing-housing", "inboard-housing-cap",
    "outboard-housing-cap", "bearing-reference-1", "bearing-reference-2",
)
INTENDED_MODULE_CONTACTS = {
    frozenset(pair) for pair in (
        ("rotating-hub", "wheel-core"),
        ("bearing-reference-1", "rotating-hub"),
        ("bearing-reference-2", "rotating-hub"),
        ("bearing-reference-1", "wheel-pulley"),
        ("bearing-reference-1", "inner-spacer"),
        ("bearing-reference-2", "inner-spacer"),
        ("bearing-housing", "inboard-housing-cap"),
        ("bearing-housing", "outboard-housing-cap"),
        ("wheel-core", "tread"),
        ("wheel-core", "tread-ring"),
    )
}
IDENTITY = {"translation": {"x": 0, "y": 0, "z": 0},
            "rotation": [0, 0, 0, 1], "pivot": {"x": 0, "y": 0, "z": 123},
            "copy": True}


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(Path(path).read_bytes())


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def diagnostic_json(value):
    """Retain a nonfinite native scalar explicitly without emitting invalid JSON."""
    if isinstance(value, float) and not math.isfinite(value):
        return {"invalid_native_nonfinite_scalar": repr(value)}
    if isinstance(value, dict):
        return {k: diagnostic_json(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [diagnostic_json(v) for v in value]
    return value


def bind(path):
    path = Path(path).resolve()
    return {"path": path.relative_to(ROOT).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size}


def bound_path(ref):
    need(isinstance(ref, dict) and isinstance(ref.get("path"), str)
         and isinstance(ref.get("sha256"), str) and len(ref["sha256"]) == 64,
         "Malformed file binding")
    path = (ROOT / ref["path"]).resolve()
    need(path.is_relative_to(ROOT) and path.is_file(), "Bound file outside workspace or missing")
    need(sha(path) == ref["sha256"], "Bound file hash changed: " + ref["path"])
    if "bytes" in ref:
        need(path.stat().st_size == ref["bytes"], "Bound file size changed")
    return path


def project(path):
    with zipfile.ZipFile(path) as archive:
        need(archive.testzip() is None, "Native project ZIP CRC failure")
        raw = archive.read("model.json").decode("utf-8")
    return json.loads(raw), raw


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def valid_box(box):
    need(set(box) == {"min", "max"}, "Malformed conservative box")
    need(all(isinstance(box[k], list) and len(box[k]) == 3 and all(finite(v) for v in box[k])
             for k in ("min", "max")), "Nonfinite conservative box")
    need(all(a <= b for a, b in zip(box["min"], box["max"])), "Inverted conservative box")
    return box


def translated_box(box, interval):
    valid_box(box)
    low, high = interval
    need(finite(low) and finite(high) and low <= high, "Invalid box translation interval")
    return {"min": [box["min"][0]+low, *box["min"][1:]],
            "max": [box["max"][0]+high, *box["max"][1:]]}


def box_certificate(first, second):
    valid_box(first)
    valid_box(second)
    gaps = [max(second["min"][i]-first["max"][i], first["min"][i]-second["max"][i], 0)
            for i in range(3)]
    # Subtract a small arithmetic guard before squaring or declaring a gap.
    guarded = [max(0, v-ROUNDING_GUARD) for v in gaps]
    lower = math.sqrt(sum(v*v for v in guarded))
    return {"axis_gaps_mm": gaps, "arithmetic_guard_mm": ROUNDING_GUARD,
            "distance_lower_bound_mm": lower,
            "strict_material_separation": any(v > 0 for v in guarded),
            "margin_qualified": lower >= MARGIN}


def checked_boundary(client, first, second, scene_boxes, certified_boxes, offset=0):
    """Validate a raw exact query without losing recoverable witness failures.

    Native/transport/identity contract errors propagate. A containing box is
    established independently by exact empty body-minus-filled-box topology;
    unlike mesh bounds it is a conservative enclosure of the actual BRep.
    This validates witness plausibility, not membership on a native surface.
    """
    result = query(client, first, second)
    pair = result["pair"]
    # query() already checks exactness, count and unordered body identities.
    errors, checks = [], []
    distance, overlap = pair.get("minimum_clearance_mm"), pair.get("overlap_volume_mm3")
    numeric = finite(distance) and distance >= 0 and finite(overlap) and overlap >= 0
    if not numeric:
        errors.append("Nonfinite/negative native distance or overlap")
    if not isinstance(pair.get("interfering"), bool):
        errors.append("Malformed native interfering flag")
    points = [pair.get("closest_point_a"), pair.get("closest_point_b")]
    points_valid = all(isinstance(p, list) and len(p) == 3 and all(finite(v) for v in p) for p in points)
    residual = abs(math.dist(*points)-distance) if points_valid and numeric else None
    if not points_valid:
        errors.append("Malformed native closest point")
    elif residual is not None and residual > .0001:
        errors.append("Closest-point distance mismatch")
    for suffix, point in zip(("a", "b"), points):
        body = pair["body_"+suffix]
        shift = offset if body == second["body_id"] else 0
        scene = scene_boxes[body]
        mesh_box = translated_box({"min": scene["bbox_min"], "max": scene["bbox_max"]}, [shift, shift])
        certified = body in certified_boxes
        bounds = translated_box(certified_boxes[body], [shift, shift]) if certified else mesh_box
        tolerance = ROUNDING_GUARD if certified else .2
        excess = ([max(bounds["min"][i]-point[i], point[i]-bounds["max"][i], 0)
                   for i in range(3)] if points_valid else None)
        mesh_excess = ([max(mesh_box["min"][i]-point[i], point[i]-mesh_box["max"][i], 0)
                        for i in range(3)] if points_valid else None)
        inside = excess is not None and all(v <= tolerance for v in excess)
        checks.append({"body_id": body, "native_point_suffix": suffix, "point_mm": point,
                       "translation_X_mm": shift, "validation_bounds_mm": bounds,
                       "method": "EXACT_DIFFERENCE_CERTIFIED_CONTAINING_BOX" if certified else "ACTUAL_SCENE_MESH_BOUNDS_SANITY_CHECK",
                       "allowance_mm": tolerance, "excess_mm": excess,
                       "translated_scene_mesh_bounds_mm": mesh_box, "scene_mesh_excess_mm": mesh_excess,
                       "inside_validation_bounds": inside})
        if not inside:
            errors.append("Native closest point outside translated validation bounds:body"+str(body))
    valid = not errors
    result.update(boundary_query_valid=valid,
                  no_penetration_and_margin_pass=bool(valid and pair["interfering"] is False and overlap == 0 and distance >= MARGIN),
                  spatial_witness_check={"valid": valid, "point_distance_tolerance_mm": .0001,
                      "point_distance_residual_mm": residual, "requested_first": first,
                      "requested_second": second, "second_translation_X_mm": offset,
                      "body_point_checks": checks, "diagnostics": errors,
                      "surface_membership_proved": False})
    return result


def valid_coverage(samples, interval):
    """Invalid native distances cannot contribute a Lipschitz interval."""
    return coverage([s for s in samples if s["boundary_query_valid"] is True], interval)


class BoundedNativeClient(NativeCadClient):
    """Bound total recovery wall time as well as each native response."""
    def __init__(self, *, max_duration_seconds, **kwargs):
        self.deadline = time.monotonic()+max_duration_seconds
        super().__init__(**kwargs)

    def call(self, tool, arguments=None):
        remaining = self.deadline-time.monotonic()
        restoring = (tool == "assembly_set_occurrence_pose" and arguments is not None
                     and arguments.get("local_pose") == {"translation": [0, 0, 0], "rotation": [0, 0, 0, 1]})
        need(remaining > 0 or restoring,
             "Bounded recovery wall-time exhausted; partial evidence retained")
        timeout = self.timeout_seconds
        # Reserve one ordinary response window for finally-block restoration.
        self.timeout_seconds = timeout if restoring else min(timeout, remaining)
        try:
            return super().call(tool, arguments)
        finally:
            self.timeout_seconds = timeout


def active_feature(model, identifier, kind):
    history = model["document"]["history"]
    need(history["rollback_index"] == len(history["features"]), "Native history is rolled back")
    rows = [f for f in history["features"] if f["id"] == identifier]
    need(len(rows) == 1 and rows[0]["kind"] == kind and rows[0]["suppressed"] is False
         and rows[0]["status"]["state"] == "ok", "Native construction is inactive, unbound or errored")


def box_receipt(model, body, origin, size):
    """Derive a filled world-axis prism from actual native rectangle/extrude."""
    ext = [e for e in model["extrudes"] if body in e.get("new_body_ids", [])]
    need(len(ext) == 1, "Mask is not one native extrusion")
    ext = ext[0]
    need(ext["operation"] == "new_body" and ext["profile_indices"] == [0]
         and ext["extent"] == {"type": "distance", "distance": size[2]}
         and ext["taper_angle_deg"] == 0 and ext["flip"] is False
         and ext["target_body_ids"] == [] and ext.get("source_face") is None,
         "Mask extrusion is not a filled untapered forward prism")
    sketches = [s for s in model["sketches"] if s["name"] == ext["sketch_name"]]
    need(len(sketches) == 1, "Ambiguous native mask sketch")
    sketch = sketches[0]
    active_feature(model, ext["feature_id"], "extrude")
    active_feature(model, sketch["feature_id"], "sketch")
    basis = {"origin": [0, 0, origin[2]], "u": [1, 0, 0],
             "v": [0, 1, 0], "normal": [0, 0, 1]}
    need(sketch["basis"] == basis, "Mask sketch world basis changed")
    plane = sketch["plane"]
    datum = None
    if plane == {"type": "origin_plane", "plane": "xy"}:
        need(origin[2] == 0, "Mask origin plane has nonzero elevation")
    else:
        need(plane.get("type") == "datum_plane", "Unknown mask plane")
        datums = [d for d in model["datum_planes"] if d["datum_id"] == plane["datum_id"]]
        need(len(datums) == 1, "Missing/ambiguous native mask datum")
        datum = datums[0]
        active_feature(model, datum["feature_id"], "construction_plane")
        need(datum["basis"] == basis and datum["source"] == {
            "type": "offset", "reference": {"type": "origin_plane", "plane": "xy"}, "distance": origin[2]},
            "Mask datum no longer derives exact world elevation")
    entities = dict(sketch["snapshot"]["entities"])
    points = {i: (e["position"]["x"], e["position"]["y"])
              for i, e in entities.items() if e["type"] == "point"}
    x, y = origin[:2]
    dx, dy = size[:2]
    corners = [(x, y), (x+dx, y), (x+dx, y+dy), (x, y+dy)]
    need(len(entities) == 8 and len(points) == 4 and set(points.values()) == set(corners),
         "Mask rectangle points differ or include extra geometry")
    curves = [e for e in entities.values() if e["type"] != "point"]
    need(len(curves) == 4 and all(e["type"] == "line" for e in curves), "Mask has nonrectangular curves")
    actual_edges = {frozenset((points[e["start"]], points[e["end"]])) for e in curves}
    expected_edges = {frozenset((corners[i], corners[(i+1) % 4])) for i in range(4)}
    need(actual_edges == expected_edges, "Mask boundary is not the exact closed rectangle")
    for feature in model["body_features"]:
        need(feature.get("target_body_id") != body, "Bounding mask was modified")
        if body in feature.get("body_ids", []):
            need(feature["type"] == "move_copy" and feature["copy"] is True
                 and all(feature.get(k) == v for k, v in IDENTITY.items()), "Bounding mask moved")
    return {"body_id": body, "actual_sketch_feature_id": sketch["feature_id"],
            "world_basis": basis, "rectangle_corners_XY_mm": corners, "actual_extrude": ext,
            "actual_datum": datum,
            "filled_rectangular_prism_proved": True}


class Audit:
    def __init__(self, client, record):
        self.client, self.record = client, record
        self.boxes = {}
        self.ids = set()
        self.mask_calls = []
        self.imports = []
        self.mirrors = []

    def metrics(self):
        result = self.client.call("cad_compare_solids", {})
        need(result["error_count"] == 0, "Native replay/body error")
        rows = result["bodies"]
        need(len({r["id"] for r in rows}) == len(rows), "Duplicate native body metrics")
        self.ids = {r["id"] for r in rows}
        return {r["id"]: r for r in rows}

    def added(self, before):
        rows = self.metrics()
        added = set(rows)-before
        need(len(added) == 1, "Native operation did not create exactly one expected body")
        return added.pop(), rows

    def copy(self, body, *, mirror=False):
        before = set(self.ids)
        args = {"body_ids": [body], **IDENTITY}
        if mirror:
            args["rotation"] = [0, 0, 1, 0]
        self.client.call("solid_move_copy", args)
        new, _ = self.added(before)
        return new

    def primitive(self, label, origin, size):
        need(all(finite(v) for v in origin+size) and all(v > 0 for v in size), "Invalid filled box dimensions")
        before = set(self.ids)
        result = self.client.call("cad_interface", {"action": "execute", "group": "solid/primitives",
            "operation": "solid_box", "arguments": {"name": label, "origin": origin, "size": size}})
        new, rows = self.added(before)
        need(result["body_ids"] == [new], "Primitive return/body mismatch")
        need(all(abs(rows[new]["bbox_min"][i]-origin[i]) < .000001
                 and abs(rows[new]["bbox_max"][i]-(origin[i]+size[i])) < .000001 for i in range(3)),
             "Native primitive display bounds differ from exact requested box")
        self.mask_calls.append({"label": label, "body_id": new, "origin_mm": origin, "size_mm": size})
        return new

    def boolean(self, source, tool, operation, label):
        scratch = self.copy(source)
        result = self.client.call("solid_combine", {"target_body_id": scratch, "tool_body_ids": [tool],
            "operation": operation, "keep_tools": True})
        row = {"id": len(self.record["native_boolean_ledger"]), "label": label,
               "source_body_id": source, "scratch_body_id": scratch, "tool_body_id": tool,
               "operation": operation, **topology_receipt(result, scratch)}
        metrics = self.metrics()[scratch]
        row["result_metrics"] = {k: metrics[k] for k in ("id", "triangle_count", "vertex_count", "bbox_min", "bbox_max")}
        if row["empty_native_topology"]:
            need(metrics["triangle_count"] == 0 and metrics["vertex_count"] == 0,
                 "Literal empty native topology has a stale nonempty display mesh")
        self.record["native_boolean_ledger"].append(row)
        return row

    def certify_box(self, body, scene):
        low = [math.floor(v-PADDING) for v in scene["bbox_min"]]
        high = [math.ceil(v+PADDING) for v in scene["bbox_max"]]
        valid_box({"min": low, "max": high})
        mask = self.primitive(f"DS4 enclosure mask body{body}", low, [high[i]-low[i] for i in range(3)])
        cut = self.boolean(body, mask, "cut", f"enclosure:{body}")
        certified = cut["empty_native_topology"] is True
        row = {"body_id": body, "scene_bbox_min": scene["bbox_min"], "scene_bbox_max": scene["bbox_max"],
               "minimum_scene_padding_mm": PADDING, "bounds_rounding": "outward to integer mm",
               "box": {"min": low, "max": high}, "mask_body_id": mask,
               "native_difference_ledger_id": cut["id"], "enclosure_certified": certified}
        self.record["native_enclosures"].append(row)
        if certified:
            self.boxes[body] = row["box"]
        # Failed enclosure is a finding, never a reason to fall back to mesh-only culling.
        return certified

    def import_step(self, role, payload, ref):
        before = set(self.ids)
        self.client.call("solid_import_step", {"file_name": Path(ref["path"]).name,
            "data_base64": base64.b64encode(payload).decode("ascii")})
        body, _ = self.added(before)
        self.imports.append({"role": role, "body_id": body, "payload_sha256": digest(payload), "file": ref})
        return body

    def boundary(self, first, second, scene_boxes, offset=0):
        return checked_boundary(self.client, first, second, scene_boxes, self.boxes, offset)

    def pair(self, first, second, label, scene_boxes, *, allow_contact=False):
        a, b = first["body_id"], second["body_id"]
        row = {"label": label, "first_body_id": a, "second_body_id": b,
               "zero_contact_allowed": allow_contact, "nominal_containment_closed": False,
               "nominal_margin_or_allowed_contact_pass": False}
        if a in self.boxes and b in self.boxes:
            certificate = box_certificate(self.boxes[a], self.boxes[b])
            row["certified_box_separation"] = certificate
            if certificate["margin_qualified"]:
                row.update(method="CERTIFIED_ENCLOSURE_GAP", nominal_containment_closed=True,
                           nominal_margin_or_allowed_contact_pass=True)
                return row
        # Execute Common independently before any recoverable boundary validity
        # decision. Only exact certified enclosure gaps may skip this operation.
        common = self.boolean(a, b, "intersect", "pair:"+label)
        boundary = self.boundary(first, second, scene_boxes)
        q = boundary["pair"]
        disjoint = common["empty_native_topology"] is True
        margin = boundary["no_penetration_and_margin_pass"] is True
        permitted = (allow_contact and disjoint and boundary["boundary_query_valid"]
                     and q["interfering"] is False
                     and q["minimum_clearance_mm"] == 0 and q["overlap_volume_mm3"] == 0)
        row.update(method="UNCONDITIONAL_COMMON_PLUS_VALIDATED_BOUNDARY", boundary=boundary,
                   native_Common_ledger_id=common["id"], nominal_containment_closed=disjoint,
                   intentional_zero_distance_interface_contact=bool(permitted),
                   nominal_margin_or_allowed_contact_pass=bool(disjoint and (margin or permitted)))
        return row

    def travel(self, first, moving, nominal, scene_boxes, interval):
        a, b = first["body_id"], moving["body_id"]
        result = {"first_body_id": a, "input_body_id": b, "input_occurrence_id": moving["occurrence_id"],
                  "domain_X_mm": interval, "nominal_pair_label": nominal["label"], "poses_restored": True}
        if a in self.boxes and b in self.boxes:
            swept = translated_box(self.boxes[b], interval)
            cert = box_certificate(self.boxes[a], swept)
            result.update(swept_input_box=swept, certified_swept_box_separation=cert)
            if cert["margin_qualified"]:
                result.update(method="CERTIFIED_SWEPT_ENCLOSURE_GAP", qualified=True, samples=[])
                return result
        boundary = nominal.get("boundary") or self.boundary(first, moving, scene_boxes)
        samples = [{"X_mm": 0, "native_pair": boundary["pair"],
                    "boundary_query_valid": boundary["boundary_query_valid"],
                    "spatial_witness_check": boundary["spatial_witness_check"]}]
        cert = valid_coverage(samples, interval)
        if not cert["qualified"]:
            result["poses_restored"] = False
            try:
                for x in interval:
                    if x == 0:
                        continue
                    set_pose(self.client, moving["occurrence_id"], x)
                    q = self.boundary(first, moving, scene_boxes, x)
                    samples.append({"X_mm": x, "native_pair": q["pair"],
                                    "boundary_query_valid": q["boundary_query_valid"],
                                    "spatial_witness_check": q["spatial_witness_check"]})
            finally:
                set_pose(self.client, moving["occurrence_id"], 0)
                result["poses_restored"] = True
            cert = valid_coverage(samples, interval)
        clean = all(s["boundary_query_valid"] is True and s["native_pair"]["interfering"] is False
                    and s["native_pair"]["overlap_volume_mm3"] == 0
                    and s["native_pair"]["minimum_clearance_mm"] >= MARGIN for s in samples)
        good = bool(cert["qualified"] and clean and nominal["nominal_containment_closed"])
        cert["qualified"] = good
        result.update(method="NOMINAL_DISJOINTNESS_PLUS_POSITIVE_BOUNDARY_LIPSCHITZ_COVER",
                      samples=samples, continuous_translation_certificate=cert,
                      all_explicit_samples_clear=clean, qualified=good,
                      proof="Nominal disjointness plus a connected positive boundary-distance cover prevents crossing into containment.")
        return result

    def attach_actual_history(self, final):
        body_features = final["body_features"]
        known_features = set()
        for imported in self.imports:
            found = [f for f in body_features if f["type"] == "import_step" and f["body_id"] == imported["body_id"]]
            need(len(found) == 1, "Import receipt is not unique")
            actual = dict(found[0])
            fields = [k for k, v in actual.items() if isinstance(v, str) and len(v) > 1024]
            need(len(fields) == 1, "Expected one native import payload")
            raw = base64.b64decode(actual.pop(fields[0]), validate=True)
            need(digest(raw) == imported["payload_sha256"], "Actual imported STEP payload differs")
            imported.update(actual_native_import=actual, payload_field=fields[0])
            active_feature(final, actual["feature_id"], "import_step")
            known_features.add(actual["feature_id"])
        for mirror in self.mirrors:
            found = [f for f in body_features if f["type"] == "move_copy" and f.get("result_body_ids") == [mirror["right_body_id"]]]
            need(len(found) == 1, "Mirror receipt is not unique")
            actual = found[0]
            need(actual["body_ids"] == [mirror["left_body_id"]]
                 and all(actual.get(k) == v for k, v in {**IDENTITY, "rotation": [0, 0, 1, 0]}.items()),
                 "Actual mirror differs from180Z about wheel origin")
            mirror["actual_native_mirror"] = actual
            active_feature(final, actual["feature_id"], "move_copy")
            known_features.add(actual["feature_id"])
        for row in self.record["native_boolean_ledger"]:
            copies = [f for f in body_features if f["type"] == "move_copy" and f.get("result_body_ids") == [row["scratch_body_id"]]]
            combines = [f for f in body_features if f["type"] == "combine" and f["target_body_id"] == row["scratch_body_id"]]
            need(len(copies) == len(combines) == 1, "Boolean scratch copy/combine is not unique")
            move, combine = copies[0], combines[0]
            need(move["body_ids"] == [row["source_body_id"]]
                 and all(move.get(k) == v for k, v in IDENTITY.items()), "Nonidentity native scratch copy")
            need(combine["operation"] == row["operation"] and combine["tool_body_ids"] == [row["tool_body_id"]]
                 and combine["keep_tools"] is True, "Native Boolean target/tool/operation differs")
            row.update(actual_native_copy=move, actual_native_boolean=combine)
            active_feature(final, move["feature_id"], "move_copy")
            active_feature(final, combine["feature_id"], "combine")
            known_features.update((move["feature_id"], combine["feature_id"]))
        self.record["actual_filled_box_receipts"] = [
            {**row, **box_receipt(final, row["body_id"], row["origin_mm"], row["size_mm"])} for row in self.mask_calls]
        return known_features


def exact_suffix_accounting(original, final, known, masks):
    """Every appended native table/history row must belong to a recorded operation."""
    expected = {"body_features": set(known), "extrudes": set(), "sketches": set(), "datum_planes": set()}
    for mask in masks:
        expected["extrudes"].add(mask["actual_extrude"]["feature_id"])
        expected["sketches"].add(mask["actual_sketch_feature_id"])
        if mask["actual_datum"] is not None:
            expected["datum_planes"].add(mask["actual_datum"]["feature_id"])
    all_ids = set()
    for key, ids in expected.items():
        need(final[key][:len(original[key])] == original[key], "Source prefix changed:"+key)
        rows = final[key][len(original[key]):]
        actual = [r["feature_id"] for r in rows]
        need(len(actual) == len(ids) and set(actual) == ids, "Unaccounted native suffix:"+key)
        need(not all_ids.intersection(ids), "Duplicate construction history identity")
        all_ids.update(ids)
    before = original["document"]["history"]["features"]
    history = final["document"]["history"]
    rows = history["features"][len(before):]
    need(history["features"][:len(before)] == before and history["rollback_index"] == len(history["features"]),
         "History prefix/rollback differs")
    need(len(rows) == len(all_ids) and {r["id"] for r in rows} == all_ids
         and all(r["status"]["state"] == "ok" and r["suppressed"] is False for r in rows),
         "Unaccounted/inactive native history suffix")


class ReportBudgetError(RuntimeError):
    """A save cannot fit its declared report/study allocation."""


def save_report(record, output, study=STUDY):
    data = json.dumps(diagnostic_json(record), separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode()+b"\n"
    if len(data) > BUDGET:
        raise ReportBudgetError("Verifier report exceeds2MiB")
    total = sum(p.stat().st_size for p in study.rglob("*") if p.is_file() and p != output)
    if total+len(data) > STUDY_BUDGET:
        raise ReportBudgetError("Shared64MiB study ceiling")
    output.write_bytes(data)


def terminal_diagnostic(record, output, error, directory=None):
    # Separate bounded receipt: never retry the oversized record or destroy the last valid report.
    directory = directory or ROOT/"work/native-recovery-terminal"
    directory.mkdir(parents=True, exist_ok=True)
    receipt = {"status": "FAILED/INCOMPLETE; report save rejected", "run_complete": False,
               "report": str(output), "last_saved_report_sha256": sha(output) if output.exists() else None,
               "failure": record.get("failure"), "save_failure": str(error)[:1600]}
    data = json.dumps(diagnostic_json(receipt), allow_nan=False, separators=(",", ":")).encode()
    need(len(data) <= 8192, "Terminal diagnostic exceeds bounded reserve")
    path = directory/(output.stem+"-"+str(time.time_ns())+".json")
    with path.open("xb") as stream:
        stream.write(data)
    print(data.decode(), file=sys.stderr, flush=True)
    return path


def save_or_diagnose(record, output, study=STUDY, terminal_directory=None):
    try:
        save_report(record, output, study)
    except Exception as error:
        terminal_diagnostic(record, output, error, terminal_directory)
        raise


def replay(client, model, raw, label):
    history = model["document"]["history"]
    need(history["rollback_index"] == len(history["features"]), label+" source rolled back")
    loaded = client.call("cad_load_project_model", {"model_json": raw})
    features = loaded["document"]["features"]
    need(not loaded["scene"]["errors"] and len(features) == len(history["features"])
         and all(f["status"]["state"] == "ok" for f in features), label+" independent replay failed")
    returned = json.loads(client.call("cad_project_model", {})["value"])
    need(returned["views"] == model["views"], label+" saved named views changed during replay")
    return {"features": len(features), "native_error_count": 0, "named_view_count": len(model["views"]),
            "serialized_named_views_sha256": digest(canonical_json(model["views"])), "named_views_preserved_exactly": True}


def self_test():
    """Pure arithmetic/topology-guard tests; never starts native CAD."""
    first = {"min": [0, 0, 0], "max": [1, 1, 1]}
    need(box_certificate(first, {"min": [2, 0, 0], "max": [3, 1, 1]})["margin_qualified"], "Disjoint box")
    need(not box_certificate(first, {"min": [1, 0, 0], "max": [2, 1, 1]})["strict_material_separation"], "Touching boxes")
    need(not box_certificate(first, {"min": [.2, .2, .2], "max": [.8, .8, .8]})["margin_qualified"], "Contained box")
    need(not box_certificate(first, {"min": [.5, 0, 0], "max": [2, 1, 1]})["margin_qualified"], "Overlapping boxes")
    moving = {"min": [3, 0, 0], "max": [4, 1, 1]}
    need(not box_certificate(first, translated_box(moving, [-2, 1]))["margin_qualified"], "Swept touch was culled")
    need(translated_box(moving, [-2, 1]) == {"min": [1, 0, 0], "max": [5, 1, 1]}, "Sweep endpoints")
    for bad in ({"min": [2, 0, 0], "max": [1, 1, 1]}, {"min": [0, 0, float("nan")], "max": [1, 1, 1]}):
        try:
            valid_box(bad)
        except RuntimeError:
            pass
        else:
            raise AssertionError("Accepted malformed bound")
    import copy
    points = [[i+1, {"type": "point", "position": {"x": p[0], "y": p[1]}}]
              for i, p in enumerate(((0, 0), (2, 0), (2, 3), (0, 3))) ]
    lines = [[i+5, {"type": "line", "start": i+1, "end": (i+1) % 4+1}] for i in range(4)]
    basis = {"origin": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "normal": [0, 0, 1]}
    fixture = {"document": {"history": {"rollback_index": 2, "features": [
        {"id": 1, "kind": "sketch", "suppressed": False, "status": {"state": "ok"}},
        {"id": 2, "kind": "extrude", "suppressed": False, "status": {"state": "ok"}}]}},
        "sketches": [{"feature_id": 1, "name": "box", "basis": basis,
            "plane": {"type": "origin_plane", "plane": "xy"}, "snapshot": {"entities": points+lines}}],
        "extrudes": [{"feature_id": 2, "sketch_name": "box", "new_body_ids": [70],
            "operation": "new_body", "profile_indices": [0], "extent": {"type": "distance", "distance": 4},
            "taper_angle_deg": 0, "flip": False, "target_body_ids": [], "source_face": None}],
        "body_features": [], "datum_planes": []}
    box_receipt(fixture, 70, [0, 0, 0], [2, 3, 4])
    mutations = [
        lambda m: m["extrudes"][0].update(flip=True),
        lambda m: m["extrudes"][0].update(profile_indices=[0, 1]),
        lambda m: m["sketches"][0]["snapshot"]["entities"][0][1]["position"].update(x=.1),
        lambda m: m["sketches"][0]["snapshot"]["entities"][4][1].update(end=3),
        lambda m: m["body_features"].append({"target_body_id": 70}),
        lambda m: m["document"]["history"]["features"][1].update(suppressed=True),
        lambda m: m["document"]["history"].update(rollback_index=1),
        lambda m: m["document"]["history"]["features"][1].update(kind="cut"),
    ]
    for mutate in mutations:
        bad = copy.deepcopy(fixture)
        mutate(bad)
        try:
            box_receipt(bad, 70, [0, 0, 0], [2, 3, 4])
        except RuntimeError:
            pass
        else:
            raise AssertionError("Accepted malformed/suppressed bounding-mask construction")
    print(json.dumps({"pure_self_tests": 16, "pass": True, "native_CAD_started": False}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proof", type=Path)
    parser.add_argument("--expected-proof-sha256")
    parser.add_argument("--revision", default="DS4")
    parser.add_argument("--output", type=Path, default=STUDY/"native-DS4-chassis-complete.json")
    parser.add_argument("--travel", nargs=2, type=float, default=[-2, 1])
    parser.add_argument("--timeout-seconds", type=float, default=300)
    parser.add_argument("--max-duration-seconds", type=float, default=10800)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    need(finite(args.max_duration_seconds) and 0 < args.max_duration_seconds <= 10800,
         "Recovery wall-time budget must be positive and at most three hours")
    need(args.proof and args.expected_proof_sha256, "Explicit completed DS4 handoff pin required")
    frozen_verifier = ROOT/"tools/verify_drive_stack_chassis.py"
    failed_report = STUDY/"native-DS4-chassis.json"
    need(sha(frozen_verifier) == FROZEN_VERIFIER_SHA and sha(failed_report) == FAILED_REPORT_SHA,
         "Frozen verifier/failed evidence changed")
    need(args.revision == "DS4" and args.expected_proof_sha256 == HANDOFF_SHA,
         "Recovery is restricted to the reviewed DS4 handoff")
    need(args.travel in ([-2, 1], [-2, 2]), "Only reviewed input-travel domains are accepted")
    proof_path = args.proof.resolve()
    need(proof_path.is_relative_to(STUDY) and sha(proof_path) == args.expected_proof_sha256, "DS4 proof binding differs")
    output = args.output.resolve()
    need(output == STUDY/"native-DS4-chassis-complete.json" and not output.exists(), "Unsafe/existing output")
    proof = json.loads(proof_path.read_text(encoding="utf-8"))
    need(proof.get("run_complete") is True and proof.get("revision") == args.revision
         and not proof.get("status", "").startswith(("REJECTED", "INCOMPLETE", "FAILED")), "No completed requested revision")
    need(set(proof["parts"]) == set(ROLES) | {"candidate-frame"}, "Incomplete/unreviewed DS4 role roster")
    need(len(set(proof["parts"].values())) == len(ROLES)+1, "Duplicate selected DS4 bodies")
    source, params_path = ROOT/"Roller-300.nbcad", ROOT/"parameters.json"
    need(sha(source) == SOURCE_SHA and sha(DONOR) == DONOR_SHA, "Immutable canonical/donor changed")
    need(sha(ROOT/"tools/check_wheel_mount_chassis.py") == FROZEN_ROSTER_CHECKER_SHA, "Reviewed roster/checker changed")
    donor = json.loads(DONOR.read_text(encoding="utf-8"))
    need(sha(params_path) == donor["inputs"]["parameters"]["sha256"], "Canonical parameters changed")
    params = json.loads(params_path.read_text(encoding="utf-8"))["assembly_parts"]
    original, raw = project(source)
    selected_path = bound_path(proof["native_project"])
    need(sha(selected_path) == CANDIDATE_SHA, "Reviewed DS4 source changed")
    selected, selected_raw = project(selected_path)
    exports, stl_exports = {}, {}
    for role in (*ROLES, "candidate-frame"):
        row = proof["exports"][role]
        need(row["body_id"] == proof["parts"][role], "Wrong selected role export")
        review = row["mesh_review"]
        need(review["connected_components"] == 1 and review["boundary_edge_count"] == 0
             and review["nonmanifold_edge_count"] == 0, "Source export is not one closed manifold component:"+role)
        bound_path(row["STL"])
        stl_exports[role] = row["STL"]
        path = bound_path(row["STEP"])
        exports[role] = (path.read_bytes(), row["STEP"])
    replaced = {params[f"{side} {suffix}"] for side in ("L", "R") for suffix in REPLACED_SUFFIXES}
    exclusions = set(EXCLUSIONS) | replaced | {params["stationary frame"]}
    moving = set(params["input moving bodies L"] + params["input moving bodies R"])
    need(len(moving) == 28 and not moving.intersection(exclusions) and 32 not in ROSTER,
         "Input/frame exclusion scope changed")
    need(sorted(r["body_id"] for r in donor["retained_source_occurrences"]) == ROSTER, "Frozen39 roster changed")
    record = {"schema_version": 1, "revision": args.revision, "run_complete": False,
        "status": "IN PROGRESS; no completed fit claim", "owner": "Roller-300 DS4 bounded recovery implementation delegate",
        "created_at_utc": datetime.now(timezone.utc).isoformat(), "output_budget_bytes": BUDGET,
        "max_native_duration_seconds": args.max_duration_seconds,
        "pose_restoration_response_reserve_seconds": args.timeout_seconds,
        "inputs": {"canonical": bind(source), "parameters": bind(params_path), "donor39": bind(DONOR),
            "candidate_proof": bind(proof_path), "candidate_native": bind(selected_path),
            "verifier": bind(Path(__file__)), "native_client": bind(ROOT/"tools/native_cad_client.py"),
            "frozen_verifier": bind(frozen_verifier), "preserved_failed_report": bind(failed_report),
            "roster_checker": bind(ROOT/"tools/check_wheel_mount_chassis.py"),
            "query_helper": bind(ROOT/"tools/check_battery_corridors.py"),
            "travel_helper": bind(ROOT/"tools/check_indoor_wheel_integration.py"),
            "Common_helper": bind(ROOT/"tools/check_wheel_mount_common.py"),
            "topology_helper": bind(ROOT/"tools/validate_frame_adjustment.py")},
        "native_exports": {role: ref for role, (_, ref) in exports.items()},
        "native_STL_exports": stl_exports,
        "roles": list(ROLES), "expected_retained_body_ids": ROSTER, "retained_input_body_ids": sorted(moving),
        "canonical_frame_excluded_body_id": 32, "screened_input_X_mm": args.travel,
        "canonical_input_X_mm": params["input adjustment travel mm"], "clearance_margin_mm": MARGIN,
        "method": "Full fresh replay of DS4 then immutable S31; no reuse of process-local IDs or failed-run pair suffix. Exact empty body-minus-filled-box certifies containing boxes. Cull only positive certified enclosure gaps. Otherwise Common runs independently of boundary validity. Witness plausibility uses certified containing boxes where available, else actual scene mesh bounds with unchanged0.2mm allowance; this does not prove surface membership. Invalid boundary queries remain unqualified and never enter Lipschitz. Empty Common proves disjointness only. Travel uses independent swept boxes or positive validated-distance cover from proven nominal disjointness.",
        "native_enclosures": [], "native_boolean_ledger": [], "nominal_pairs": [], "input_travel_pairs": [],
        "oracle_controls": [], "shared_GUI_touched": False, "native_project_written": False,
        "strength_qualified": False, "physical_fit_qualified": False, "physical_release": "HOLD",
        "not_qualified": ["Continuous wheel rotation", "Flexible-belt installation/mesh and cable routing", "Receiving fits and actual hardware", "PETG strength, creep, fatigue, impact or child-use release"],
        "intended_module_contact_role_pairs": sorted(sorted(pair) for pair in INTENDED_MODULE_CONTACTS),
        "scope_counts": {"module_vs_retained39": 858, "module_vs_candidate_frame": 22,
            "candidate_frame_vs_retained39": 39, "within_left_module": 55, "opposite_modules": 121},
        "right_within_module_transfer": "The55 left-side module relationships transfer under the same actual native180Z isometry applied separately to every right-side part; all11 mirror histories are checked. Both frame interfaces and every opposite-side pair are separately screened.",
        "zero_contact_policy": "Reviewed role interfaces and bearing-housing/frame feet may use zero boundary distance only with literal-empty native Common. Nonempty face-only topology remains a finding; zero volume alone never passes."}

    def save():
        save_or_diagnose(record, output)

    try:
        save()
        manifest_path = DEFAULT_EXECUTABLE.parent/"runtime-manifest.json"
        manifest = json.loads(manifest_path.read_text())
        for payload in manifest["payload"]:
            path = (DEFAULT_EXECUTABLE.parent/payload["path"]).resolve()
            need(path.is_relative_to(DEFAULT_EXECUTABLE.parent.resolve()) and sha(path) == payload["sha256"],
                 "Installed runtime payload differs")
        runtime = {"path": str(DEFAULT_EXECUTABLE), "sha256": sha(DEFAULT_EXECUTABLE),
                   "manifest_path": str(manifest_path), "manifest_sha256": sha(manifest_path), "all_payloads_verified": True}
        need(proof["native_runtime"]["sha256"] == runtime["sha256"]
             and proof["native_runtime"]["manifest_sha256"] == runtime["manifest_sha256"], "Author/verifier native runtime differs")
        record["native_runtime"] = runtime
        with BoundedNativeClient(timeout_seconds=args.timeout_seconds,
                                 max_duration_seconds=args.max_duration_seconds) as client:
            record["candidate_independent_replay"] = replay(client, selected, selected_raw, "DS4")
            selected_metrics = Audit(client, record).metrics()
            need(set(proof["parts"].values()).issubset(selected_metrics), "Selected source role body missing")
            record["canonical_independent_replay"] = replay(client, original, raw, "S31")
            audit = Audit(client, record)
            scene_boxes = audit.metrics()
            need(len(scene_boxes) == 75 and len(original["views"]) == 40, "Canonical active/view count changed")
            baseline = occurrences(client, set(scene_boxes))
            retained = [r for r in baseline if r["body_id"] not in exclusions]
            need(retained == donor["retained_source_occurrences"] and sorted(r["body_id"] for r in retained) == ROSTER,
                 "Independent live39 roster or poses differ")
            record["retained_source_occurrences"] = retained
            role_ids = {"left": {}, "right": {}}
            for role in (*ROLES, "candidate-frame"):
                payload, ref = exports[role]
                left = audit.import_step(role, payload, ref)
                if role == "candidate-frame":
                    frame_id = left
                else:
                    right = audit.copy(left, mirror=True)
                    role_ids["left"][role], role_ids["right"][role] = left, right
                    audit.mirrors.append({"role": role, "left_body_id": left, "right_body_id": right})
            all_new = {frame_id} | {v for side in role_ids.values() for v in side.values()}
            new_occ = {r["body_id"]: r for r in occurrences(client, all_new)}
            scene_boxes.update(audit.metrics())
            record.update(actual_imports=audit.imports, actual_mirrors=audit.mirrors,
                          actual_role_body_ids=role_ids, actual_candidate_frame_body_id=frame_id,
                          fresh_scene_bounds=[scene_boxes[i] for i in sorted(set(ROSTER)|all_new)])
            for index, body in enumerate(sorted(set(ROSTER)|all_new)):
                audit.certify_box(body, scene_boxes[body])
                if index % 8 == 0:
                    print(f"Certified enclosure attempts:{index+1}/62", flush=True)
                    save()
            # Same-process controls exercise both Boolean operations, including
            # containment that the boundary-only API historically missed.
            outer = audit.primitive("DS4 oracle outer10", [2000, 2000, 2000], [10, 10, 10])
            inner = audit.primitive("DS4 oracle inner1", [2004, 2004, 2004], [1, 1, 1])
            far = audit.primitive("DS4 oracle far1", [2020, 2004, 2004], [1, 1, 1])
            for source_id, operation, empty in ((inner, "intersect", False), (far, "intersect", True),
                                                 (inner, "cut", True), (far, "cut", False)):
                receipt = audit.boolean(source_id, outer, operation, f"control:{operation}:{source_id}")
                need(receipt["empty_native_topology"] is empty, "Native Boolean control failed")
                if not empty:
                    expected_origin = [2004, 2004, 2004] if source_id == inner else [2020, 2004, 2004]
                    need(receipt["native_topology_counts"] == {"faces": 6, "edges": 12}
                         and receipt["result_metrics"]["bbox_min"] == expected_origin
                         and receipt["result_metrics"]["bbox_max"] == [v+1 for v in expected_origin],
                         "Nonempty contained/disjoint control is not the expected cube")
                record["oracle_controls"].append({"native_boolean_ledger_id": receipt["id"], "expected_empty": empty})
            pairs = []
            for side in ("left", "right"):
                for role in ROLES:
                    first = new_occ[role_ids[side][role]]
                    pairs.extend((f"{side}:{role}:retained:{r['body_id']}", first, r, False) for r in retained)
                    pairs.append((f"{side}:{role}:candidate-frame", first, new_occ[frame_id], role == "bearing-housing"))
            pairs.extend((f"candidate-frame:retained:{r['body_id']}", new_occ[frame_id], r, False) for r in retained)
            pairs.extend((f"module:left:{role}:{other}", new_occ[role_ids["left"][role]],
                          new_occ[role_ids["left"][other]], frozenset((role, other)) in INTENDED_MODULE_CONTACTS)
                         for index, role in enumerate(ROLES) for other in ROLES[index+1:])
            pairs.extend((f"opposite:{left}:{right}", new_occ[role_ids["left"][left]], new_occ[role_ids["right"][right]], False)
                         for left in ROLES for right in ROLES)
            for index, (label, first, second, contact) in enumerate(pairs):
                row = audit.pair(first, second, label, scene_boxes, allow_contact=contact)
                record["nominal_pairs"].append(row)
                if second["body_id"] in moving:
                    record["input_travel_pairs"].append(audit.travel(first, second, row, scene_boxes, args.travel))
                if index % 32 == 0:
                    print(f"DS4 nominal pairs:{index+1}/{len(pairs)}; native Boolean receipts:{len(record['native_boolean_ledger'])}", flush=True)
                    save()
            payload = client.call("cad_project_model", {})["value"]
            final = json.loads(payload)
            for key in GEOMETRY:
                need(final[key][:len(original[key])] == original[key], "Original canonical native table changed:"+key)
            need(final["views"] == original["views"], "Canonical named views changed")
            source_history = original["document"]["history"]["features"]
            history = final["document"]["history"]
            need(history["features"][:len(source_history)] == source_history
                 and history["rollback_index"] == len(history["features"])
                 and all(f["status"]["state"] == "ok" for f in history["features"])
                 and all(f["suppressed"] is False for f in history["features"][len(source_history):]),
                 "Native history prefix/error/rollback/suppression failure")
            need(occurrences(client, {r["body_id"] for r in baseline}) == baseline, "Canonical input poses not restored")
            known = audit.attach_actual_history(final)
            exact_suffix_accounting(original, final, known, record["actual_filled_box_receipts"])
            suffix = final["body_features"][len(original["body_features"]):]
            need(len(suffix) == len(known) and {f["feature_id"] for f in suffix} == known,
                 "Unbound native body mutation outside exact import/mirror/Boolean ledger")
            for key in GEOMETRY:
                if key not in ("sketches", "extrudes", "datum_planes", "body_features"):
                    need(final[key] == original[key], "Unreviewed native geometry operation:"+key)
            mask_ids = {r["body_id"] for r in audit.mask_calls}
            added_extrudes = final["extrudes"][len(original["extrudes"]):]
            need(len(added_extrudes) == len(mask_ids)
                 and {tuple(e["new_body_ids"]) for e in added_extrudes} == {(i,) for i in mask_ids},
                 "Unbound extrusion outside actual filled masks")
            record["native_history_receipt"] = {"source_tables_prefix_exact": True, "source_history_prefix_exact": True,
                "source_named_views_exact": True, "original_occurrences_restored_exactly": True,
                "suffix_feature_count": len(history["features"])-len(source_history),
                "suffix_history_sha256": digest(canonical_json(history["features"][len(source_history):])),
                "returned_model_payload_sha256": digest(payload.encode()), "native_error_count": 0,
                "full_scene_or_native_witness_saved": False}
        need(len(record["nominal_pairs"]) == 1095 and len(record["input_travel_pairs"]) == 644,
             "Incomplete independent nominal/travel coverage")
        need(all(sha(ROOT/ref["path"]) == ref["sha256"] for ref in record["inputs"].values())
             and all(sha(ROOT/ref["path"]) == ref["sha256"] for ref in record["native_exports"].values())
             and all(sha(ROOT/ref["path"]) == ref["sha256"] for ref in record["native_STL_exports"].values()),
             "Bound source/export changed during verification")
        need(sha(DEFAULT_EXECUTABLE) == runtime["sha256"] and sha(manifest_path) == runtime["manifest_sha256"],
             "Installed native runtime changed during verification")
        need(all(sha(DEFAULT_EXECUTABLE.parent/p["path"]) == p["sha256"] for p in manifest["payload"]),
             "Installed native payload changed during verification")
        blockers = [r["label"] for r in record["nominal_pairs"] if not r["nominal_margin_or_allowed_contact_pass"]]
        blocked_travel = [r["nominal_pair_label"] for r in record["input_travel_pairs"] if not r["qualified"]]
        record.update(run_complete=True,
            status="SCREEN COMPLETE; geometric findings retained; physical/strength HOLD" if blockers or blocked_travel else "SCREEN COMPLETE; scoped nominal/travel geometry clear; physical/strength HOLD",
            nominal_pair_count=1095, input_travel_pair_count=644, nominal_blockers=blockers,
            unqualified_input_travel_pairs=blocked_travel,
            certified_enclosure_count=len(audit.boxes), expected_enclosure_count=62,
            enclosure_failures=[r["body_id"] for r in record["native_enclosures"] if not r["enclosure_certified"]],
            nominal_certified_box_culls=sum(r["method"] == "CERTIFIED_ENCLOSURE_GAP" for r in record["nominal_pairs"]),
            continuously_qualified_input_travel_pairs=sum(r["qualified"] for r in record["input_travel_pairs"]),
            scoped_geometry_clear=not blockers and not blocked_travel,
            invalid_nominal_boundary_labels=[r["label"] for r in record["nominal_pairs"]
                if "boundary" in r and not r["boundary"]["boundary_query_valid"]],
            invalid_travel_sample_count=sum(not s["boundary_query_valid"]
                for r in record["input_travel_pairs"] for s in r.get("samples", [])),
            all_bound_source_hashes_unchanged=True, canonical_saved_file_unchanged=sha(source) == SOURCE_SHA,
            owned_native_helper_closed=True)
        save()
        print(json.dumps({k: record[k] for k in ("status", "nominal_pair_count", "nominal_blockers", "continuously_qualified_input_travel_pairs", "certified_enclosure_count")}), flush=True)
    except BaseException as error:
        if isinstance(error, ReportBudgetError):
            raise  # The bounded receipt already records failure; preserve the last saved report.
        record.update(run_complete=False, status="FAILED/INCOMPLETE; no completed clearance certificate",
                      failure={"type": type(error).__name__, "message": str(error)[:1600]})
        try:
            save()
        except Exception:
            pass  # save_or_diagnose already emitted the bounded terminal receipt.
        raise


if __name__ == "__main__":
    main()
