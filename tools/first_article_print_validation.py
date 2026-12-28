"""Read-only geometry checks for the selected S30 four-part remaining plate."""

import hashlib
import json
import math
from pathlib import Path
import struct

from fixture_source_transfer import need
from native_stl_payload import payload
from prepare_holder_projects import placed_normal_meshes, verify_sliced_geometry


BASELINE_PATH = "first-prints/corrected-full-fit-2026-10-06/Roller-300-full-fit-corrected.3mf"
BASELINE_SHA = "6626a9cc81481118260c532ed7a4b05731502549de653b899054fbff14f2dcd6"
DIRECTORY = "first-prints/one-drive-fit-current-2026-10-12"
PROJECT_PATH = DIRECTORY + "/Roller-300-one-drive-remaining-PETG.3mf"
PLACEMENT_PATH = DIRECTORY + "/remaining-four-placement.3mf"
PLACEMENT_AUDIT_PATH = DIRECTORY + "/placement-source-validation.json"
PROJECT_AUDIT_PATH = DIRECTORY + "/project-validation.json"
BODY_IDS = {373, 9, 383, 378}
FIXTURE_LOCAL_OFFSET = [-29.995666506176757, 94.0013618, -52.49999999892578]
RETAINED_PARTS = {
    383:(0,3376,[1,0,0,0,1,0,0,0,1,104,50,2.25]),
    378:(1,4724,[1,0,0,0,1,0,0,0,1,222,50,2.34999847]),
    9:(3,9232,[1,0,0,0,1,0,0,0,1,65,224,7.25]),
}


def file_digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def maximum_error(left, right):
    if len(left) != len(right):
        return float("inf")
    if any(not math.isfinite(value) for triangles in (left,right)
           for triangle in triangles for point in triangle for value in point):
        return float("inf")
    return max(abs(a-b) for x,y in zip(left,right)
               for p,q in zip(x,y) for a,b in zip(p,q))


def apply_matrix(point, matrix):
    need(len(matrix) == 12, "First-article build matrix is malformed")
    return [sum(point[j]*matrix[j*3+i] for j in range(3))+matrix[9+i] for i in range(3)]


def validate_first_article_print_dependencies(stages):
    """The outboard input cap and output pulley are supplied by PRINT03."""
    for identifier in ("PRINT01","PRINT02","PRINT03","DRIVE03","DRIVE05"):
        need(identifier in stages, "First-article printed-part dependency stage is missing")
    need(stages["PRINT03"]["profile"] == "first_article"
         and all(stages[key]["profile"] in ("first_article","both") for key in ("DRIVE03","DRIVE05")),
         "First-article printed-part dependency profile differs")
    def ancestors(identifier, seen=None):
        seen = set() if seen is None else set(seen)
        need(identifier not in seen, "First-article print dependency is cyclic")
        seen.add(identifier)
        values = stages[identifier]["requires_stage_ids"]
        result = set(values)
        for value in values:
            need(value in stages, "First-article print dependency refers to an unknown stage")
            result.update(ancestors(value,seen))
        return result
    need({"PRINT01","PRINT02"} <= ancestors("PRINT03"),
         "Remaining fixture print omits earlier receiving/carrier gates")
    for identifier,body in (("DRIVE03",378),("DRIVE05",9)):
        need("PRINT03" in ancestors(identifier),
             f"{identifier} can start before PRINT03 supplies native body{body}")
    return True


def validate_selected_stage3(root, stage, transfer, meshes):
    """Verify exact native fixture payload, retained other parts and sliced placement."""
    root = Path(root)
    need(stage["project"] == PROJECT_PATH and stage["project"] != BASELINE_PATH,
         "Selected stage3 must be the current remaining four-part project")
    need(file_digest(root/PROJECT_PATH) == stage["sha256"], "Selected stage3 project hash differs")
    need(stage.get("physical_print") is False, "Stage3 physical gate changed")
    audit = json.loads((root/PLACEMENT_AUDIT_PATH).read_text())
    need(audit["source_baseline_project"] == BASELINE_PATH
         and audit["source_baseline_sha256"] == BASELINE_SHA
         and file_digest(root/BASELINE_PATH) == BASELINE_SHA,
         "First-article immutable baseline binding differs")
    need(audit["project"] == PLACEMENT_PATH and file_digest(root/PLACEMENT_PATH) == audit["project_sha256"],
         "First-article native placement binding differs")
    current = transfer["native_fixture_subset"]["current_fixture_STEP"]["definition_mesh"]
    fixture_mesh = next(item for item in meshes if item["native_body_id"] == 373)
    need(fixture_mesh["sha256"] == current["sha256"]
         and fixture_mesh["ordered_float32_vertex_payload_sha256"] == current["ordered_float32_vertex_payload_sha256"]
         and fixture_mesh["triangles"] == current["triangles"]
         and file_digest(root/fixture_mesh["file"]) == current["sha256"],
         "First-article current fixture definition differs from the fine native export")
    native_path = root/audit["native_fixture_STL"]
    need(native_path.resolve().is_relative_to(root.resolve())
         and audit["native_fixture_STL_sha256"] == current["sha256"]
         and file_digest(native_path) == current["sha256"],
         "First-article placement fixture source is not the verified current native mesh")
    decoded = payload(native_path.read_bytes())
    need(hashlib.sha256(decoded["vertex_bytes"]).hexdigest() == current["ordered_float32_vertex_payload_sha256"]
         == audit["native_fixture_ordered_float32_payload_sha256"],
         "First-article ordered fixture vertex payload differs")
    normal = audit["normal_parts"]
    need(len(normal) == 4 and {row["native_body_id"] for row in normal} == BODY_IDS
         and sorted(row["part_index"] for row in normal) == list(range(4))
         and set(audit["reused_gate_body_ids"]) == {376,377,367,10,301,437},
         "First-article part set duplicates gates or omits required pieces")
    before = placed_normal_meshes(root/BASELINE_PATH)
    after = placed_normal_meshes(root/PLACEMENT_PATH)
    need(len(after) == 4, "First-article placement contains extra normal parts")
    transform = audit["native_to_original_fixture_local"]
    need(transform["output_axis_source_axis"] == [0,2,1]
         and transform["output_axis_sign"] == [1,-1,1]
         and len(transform["offset_mm"]) == 3
         and all(abs(a-b) <= 1e-5 for a,b in zip(transform["offset_mm"],FIXTURE_LOCAL_OFFSET)),
         "First-article fixture centering/orientation changed from the reviewed baseline")
    source_points = list(struct.iter_unpack("<3f",decoded["vertex_bytes"]))
    fixture_index = next(row["part_index"] for row in normal if row["native_body_id"] == 373)
    row = next(row for row in normal if row["native_body_id"] == 373)
    build = [float(value) for value in row["original_build_transform"].split()]
    need(build == [1,0,0,0,1,0,0,0,1,75,139,52.5],
         "First-article original fixture print placement changed")
    points = [apply_matrix([point[axis]*sign+offset for axis,sign,offset in
               zip(transform["output_axis_source_axis"],transform["output_axis_sign"],transform["offset_mm"])],build)
              for point in source_points]
    expected_fixture = [points[index:index+3] for index in range(0,len(points),3)]
    error = maximum_error(expected_fixture,after[fixture_index])
    need(error <= 1e-4, "First-article normal fixture triangles/placement differ from current native STL")
    used = set()
    for item in normal:
        index = item["part_index"]
        need(item["triangles"] == len(after[index]), "First-article triangle count differs")
        if item["native_body_id"] == 373:
            need(item["unchanged_original_geometry_and_placement"] is False,
                 "First-article changed fixture falsely claims unchanged geometry")
            continue
        expected_index,expected_count,expected_build = RETAINED_PARTS[item["native_body_id"]]
        need(index == expected_index and item["triangles"] == expected_count
             and [float(value) for value in item["original_build_transform"].split()] == expected_build,
             "First-article retained body identity or original placement differs")
        matches = [i for i,triangles in enumerate(before) if maximum_error(triangles,after[index]) <= 1e-4]
        need(len(matches) == 1 and matches[0] not in used
             and item["unchanged_original_geometry_and_placement"] is True,
             "First-article retained part geometry/placement changed or was duplicated")
        used.add(matches[0])
    sliced = verify_sliced_geometry(root/PLACEMENT_PATH,root/PROJECT_PATH)
    sliced_triangles = placed_normal_meshes(root/PROJECT_PATH)
    need(len(sliced_triangles) == len(after) and
         all(maximum_error(a,b) <= 1e-4 for a,b in zip(after,sliced_triangles)),
         "First-article sliced normal triangles are nonfinite or differ from placement")
    need(sliced["passed"] is True and len(sliced["normal_parts"]) == 4,
         "First-article sliced normal geometry differs")
    return {"normal_body_ids":sorted(BODY_IDS),"native_fixture_triangles":len(expected_fixture),
            "maximum_native_to_placement_difference_mm":error,
            "sliced_geometry":sliced,"old_stage3_is_baseline_only":True}
