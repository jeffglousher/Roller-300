"""Summarize source-bound, locally sliced wheel manufacturing experiments."""
import json
from pathlib import Path

import slice_wheel_coprint as experiment


def bound(path):
    return {"path": str(path.relative_to(experiment.ROOT)), "sha256": experiment.donor.sha(path)}


def load_job(name):
    folder = experiment.OUTPUT/name
    project = folder/"assembled-sliced.3mf"
    proof = json.loads((folder/"slice-report.json").read_text())
    if proof["cli_exit_code"] != 0 or proof.get("sliced_project_sha256") != experiment.donor.sha(project):
        raise ValueError("Unsuccessful or modified slice: "+name)
    source_rows = proof.get("native_sources", {"single": {"path": proof.get("source"), "sha256": proof.get("source_sha256")}})
    for source in source_rows.values():
        if experiment.donor.sha(experiment.ROOT/source["path"]) != source["sha256"]:
            raise ValueError("Native source changed after slicing: "+name)
    geometry = experiment.verify_sliced_geometry(folder/"assembled-placement.3mf", project)
    audit = experiment.audit_slice(folder)
    if not audit["slice_consumption_valid"] or audit["warning_message"]:
        raise ValueError("Unqualified slice consumption: "+name)
    return {"job": name, "sliced_project": bound(project), "slice_proof": bound(folder/"slice-report.json"),
        "waste_audit": bound(folder/"waste-audit.json"),
        "native_to_slice_geometry_validation": geometry,
        "grams_consumed": audit["total_filament_g"], "predicted_seconds": audit["predicted_seconds"],
        "filament_cost_USD": audit["filament_cost_USD"],
        "object_g": sum(m["object_g"] for m in audit["filaments"]),
        "support_g": sum(m["support_g"] for m in audit["filaments"]),
        "brim_g": sum(m["brim_g"] for m in audit["filaments"]),
        "prime_tower_g": sum(m["prime_tower_g"] for m in audit["filaments"]),
        "derived_chute_remainder_g": sum(m["slicer_total_minus_main_and_deposited_tower_g"] for m in audit["filaments"]),
        "material_changes": audit["material_changes"], "total_layers": audit["total_layer_count"],
        "mixed_material_layer_ranges": audit["mixed_material_layer_ranges"],
        "declared_purge_mm3_per_transition": 280 if audit["material_changes"] else None,
        "saved_accessory_configuration": audit["saved_accessory_configuration"],
        "physical_print": False}


def sum_jobs(jobs):
    fields = ("grams_consumed", "predicted_seconds", "filament_cost_USD", "object_g", "support_g", "brim_g", "prime_tower_g", "derived_chute_remainder_g", "material_changes")
    return {k: sum(j[k] for j in jobs) for k in fields}


def main():
    jobs = {name: load_job(name) for name in ("donor-core-uniform", "donor-tread-uniform", "donor-coprint-clean-valid",
        "organic-light-r2-core-uniform", "organic-light-r2-coprint-clean")}
    comparison = {}
    for label, core, combined in (("NIW3_R1_donor", "donor-core-uniform", "donor-coprint-clean-valid"),
                                 ("NIW4_light_R2", "organic-light-r2-core-uniform", "organic-light-r2-coprint-clean")):
        separate = sum_jobs([jobs[core], jobs["donor-tread-uniform"]])
        together = sum_jobs([jobs[combined]])
        comparison[label] = {"scope": "rotor core and unchanged keyed TPU sleeve only; ring and all other parts separate",
            "separate": separate, "coprint": together,
            "coprint_minus_separate": {k: together[k]-separate[k] for k in separate}}
    module_path = experiment.OUTPUT/"object-mass-audits/module-object-mass.json"
    module = json.loads(module_path.read_text())
    old_object, new_object = module["parts"]["wheel-core"]["object_g"], jobs["organic-light-r2-core-uniform"]["object_g"]
    new_module = module["one_module_printed_object_g"]-old_object+new_object
    record = {"owner": "Roller-300", "study": "2026-10-18", "jobs": jobs, "comparison": comparison,
        "object_mass_scope": "Seven printed parts per full unpowered wheel module; metal hardware, belts, electronics, chassis, battery and tread attachment extras excluded",
        "original_R1_object_mass_audit": bound(module_path),
        "original_R1_one_module_printed_object_g": module["one_module_printed_object_g"],
        "organic_light_R2_one_module_printed_object_g": new_module,
        "organic_light_R2_two_modules_printed_object_g": 2*new_module,
        "organic_light_R2_core_object_increase_g": new_object-old_object,
        "new_source_selection": bound(experiment.STUDY/"selected-organic-rotor.json"),
        "material_price_USD_per_kg": {"PETG_HF": 22.99, "TPU_for_AMS": 38.99},
        "process": "Installed Bambu Studio02.08.02.61, exact X2D0.4 MAIN profiles,0.20mm Standard,5walls,15%gyroid,normal supports,independent support layers disabled for matched comparison. Source meshes unchanged; shared rigid manufacturing pose preserves core/sleeve relative position.",
        "purge_assumption": "Explicit inherited seed scenario:280mm3 in each material direction, multiplier1.0, two physical-nozzle matrix blocks and multipliers; both materials MAIN. This is not GUI color auto-calculation or material-purity calibration. Purge into objects/supports disabled.",
        "limitations": ["All numbers are native slicer estimates and derived Gcode accounting, never physical measurements.",
            "Installed GUI showed nozzle types and AMS quantities unsynced and 'Not installed'. Saved extruder_ams_count is empty/default_ams_type-1, with generic29s load+29s unload machine timing. Prediction is profile-based, not an accessory-synced AMS simulation; grouping and actual generated176changes both route throughMAIN.",
            "AUX/dual flat layout is too narrow at235.5mm for this244/246mm assembly; TPU MAIN only; PETG HF AUX is not recommended.",
            "Generated combined bed70C conflicts with TPUforAMS35C profile. No physical bed/adhesion/bond/support qualification.",
            "Existing sleeve has loose-fit interface clearance. Assembled co-print is only a process experiment, not a bonded or functional print-in-place design.",
            "Root inspected the donor job in an owned installed Bambu Studio window: GUI warns 'Prime Tower is too close to others, and collisions may be caused.' The R2 uses the same corner layout; both remain layoutHOLD despite CLI acceptance. Tower reaches approximatelyY255.84 on256mm bed.",
            "Chute mass is derived from native total minus reconciled main deposition minus deposited tower; firmware startup/calibration extras are not weighed.",
            "Earlier four-entry purge matrix scenarios are rejected; their cost estimates are withdrawn and their member-complete archives retained.",
            "Organic geometry does not establish impact, fatigue, child-handling, or powered-drive strength."],
        "physical_print": False, "printer_submission": False, "release_status": "HOLD",
        "ownership_budget": {"slicing_bytes_ceiling": experiment.OWNER_BUDGET, "whole_study_bytes_ceiling": experiment.STUDY_BUDGET,
            "owner": "Roller-300", "release_condition": "Retain source-bound valid jobs and rejected diagnostic archives through design and physical qualification review"},
        "helper": bound(Path(experiment.__file__)), "summarizer": bound(Path(__file__))}
    experiment.save(experiment.OUTPUT/"manufacturing-comparison.json", record)
    experiment.budget()
    print(json.dumps({"comparison": comparison, "new_module_object_g": new_module}, indent=2))


if __name__ == "__main__":
    main()
