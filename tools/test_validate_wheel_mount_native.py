"""Tamper regressions for native containment evidence and subtractive lineage."""
import copy
import unittest

from validate_wheel_mount_native import load_bundle,validate_bundle,ProofError


class NativeMountProofTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.loaded=load_bundle()

    def bundle(self):
        result=dict(self.loaded)
        result["common"]=copy.deepcopy(self.loaded["common"])
        result["final"]=copy.deepcopy(self.loaded["final"])
        return result

    def rejected(self,mutation):
        b=self.bundle();mutation(b)
        with self.assertRaises(ProofError):validate_bundle(b)

    def change_model_row(self,b,name,table,index,mutation):
        m=dict(b[name]);items=list(m[table]);row=copy.deepcopy(items[index]);mutation(row)
        items[index]=row;m[table]=items;b[name]=m

    def test_retained_actual_artifacts_pass(self):
        result=validate_bundle(self.bundle())
        self.assertEqual((result["hardware_Common_count"],result["module_Common_count"]),(27,30))
        self.assertFalse(result["strength_qualified"])

    def test_pair_zero_volume_cannot_replace_positive_common(self):
        def change(b):
            p=b["common"]["positive_control"]
            p["native_topology_counts"]={"faces":0,"edges":0}
            p["raw_native_topology"].update(faces=[],edges=[])
            p["boundary_only_native_query"]["pair"].update(interfering=False,overlap_volume_mm3=0)
        self.rejected(change)

    def test_positive_control_must_be_inside_known_floor(self):
        self.rejected(lambda b:b["common"]["positive_control"]["expected_bbox_mm"][0].__setitem__(2,100))

    def test_positive_common_cannot_disappear(self):
        self.rejected(lambda b:b["common"]["positive_control"]["nonempty_common_native_metrics"].update(triangle_count=0))

    def test_hardware_volume_only_is_not_empty_common(self):
        def change(b):
            r=b["common"]["hardware_voids"][0];r.pop("raw_native_topology")
            r["overlap_volume_mm3"]=0;r["accepted"]=True
        self.rejected(change)

    def test_nonempty_face_cannot_be_labeled_empty(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0]["raw_native_topology"].update(faces=[{"id":1}]))

    def test_nonzero_edge_count_cannot_be_labeled_empty(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0]["native_topology_counts"].update(edges=1))

    def test_hardware_topology_must_belong_to_actual_scratch_body(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0]["raw_native_topology"].update(body_id=999))

    def test_all_27_hardware_relationships_required(self):
        self.rejected(lambda b:b["common"]["hardware_voids"].pop())

    def test_duplicate_hardware_relationship_is_not_coverage(self):
        self.rejected(lambda b:b["common"]["hardware_voids"].__setitem__(1,copy.deepcopy(b["common"]["hardware_voids"][0])))

    def test_actual_hardware_bbox_must_match_intended_envelope(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0]["actual_native_bbox_mm"][0].__setitem__(0,-50))

    def test_self_consistent_wrong_hardware_placement_is_rejected(self):
        def change(b):
            r=b["common"]["hardware_voids"][0]
            for key in ["actual_native_bbox_mm","expected_bbox_mm"]:
                for point in r[key]:point[0]+=1
        self.rejected(change)

    def test_wrong_printed_hardware_target_rejected(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0].update(target_body_id=96))

    def test_missing_native_common_operation_rejected(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0].update(common_feature_ids=[]))

    def test_native_common_errors_are_not_empty_geometry(self):
        self.rejected(lambda b:b["common"]["hardware_voids"][0].update(native_query_errors=[{"error":"failed Boolean"}]))

    def test_wrong_immutable_donor_rejected(self):
        self.rejected(lambda b:b["final"]["inputs"]["native_donor"].update(sha256="0"*64))

    def test_wrong_final_geometry_source_rejected(self):
        self.rejected(lambda b:b["final"]["native_project"].update(sha256="0"*64))

    def test_wrong_hardware_native_witness_source_rejected(self):
        self.rejected(lambda b:b["common"]["native_witness_project"].update(sha256="0"*64))

    def test_physical_part_roster_cannot_reuse_obsolete_stator(self):
        self.rejected(lambda b:b["final"]["parts"].update({"fixed-spindle":61}))

    def test_strength_rating_cannot_be_inferred_from_native_proof(self):
        self.rejected(lambda b:b["final"].update(strength_qualified=True))

    def test_physical_fit_cannot_be_inferred_from_native_proof(self):
        self.rejected(lambda b:b["common"].update(physical_fit_qualified=True))

    def test_changed_source_occurrence_pose_rejected(self):
        def change(b):
            m=dict(b["final_model"]);m["assembly"]=copy.deepcopy(m["assembly"])
            m["assembly"]["component_structure"]["occurrences"][0]["local_pose"]["translation"][0]=1
            b["final_model"]=m
        self.rejected(change)

    def test_source_view_object_not_just_name_preserved(self):
        self.rejected(lambda b:self.change_model_row(b,"final_model","views",0,lambda r:r.update(name="altered original view")))

    def test_source_history_suppression_change_rejected(self):
        def change(b):
            m=dict(b["final_model"]);doc=dict(m["document"]);h=dict(doc["history"])
            f=list(h["features"]);f[0]=dict(f[0],suppressed=True);h["features"]=f;doc["history"]=h;m["document"]=doc;b["final_model"]=m
        self.rejected(change)

    def test_only_four_approved_reliefs_permitted(self):
        self.rejected(lambda b:b["final"]["native_cuts"].pop())

    def test_relief_metadata_bound_to_fixed_approved_dimensions(self):
        self.rejected(lambda b:b["final"]["native_cuts"][0]["size_mm"].__setitem__(0,4))

    def test_actual_relief_native_extrusion_dimensions_checked(self):
        self.rejected(lambda b:self.change_model_row(b,"final_model","extrudes",-1,lambda r:r["extent"].update(distance=10.3)))

    def test_actual_relief_native_profile_checked(self):
        def change(row):
            p=next(v for _,v in row["snapshot"]["entities"]if v["type"]=="point"and v["position"]["x"]>0)
            p["position"]["x"]+=.1
        self.rejected(lambda b:self.change_model_row(b,"final_model","sketches",-1,change))

    def test_actual_relief_cannot_be_join_instead_of_cut(self):
        def change(b):
            self.change_model_row(b,"final_model","body_features",-1,lambda r:r.update(operation="join"))
            b["final"]["native_operation_suffix"][-1]["operation"]="join"
        self.rejected(change)

    def test_module_all_30_unique_relationships_required(self):
        self.rejected(lambda b:b["final"]["module_common_pairs"].pop())

    def test_duplicate_module_pair_is_not_coverage(self):
        self.rejected(lambda b:b["final"]["module_common_pairs"].__setitem__(1,copy.deepcopy(b["final"]["module_common_pairs"][0])))

    def test_module_nonempty_topology_not_promoted_to_clear(self):
        self.rejected(lambda b:b["final"]["module_common_pairs"][0]["raw_native_topology"].update(edges=[{"id":1}]))

    def test_module_volume_zero_does_not_replace_common(self):
        def change(b):
            r=b["final"]["module_common_pairs"][0];r.pop("raw_native_topology");r["overlap_volume_mm3"]=0
        self.rejected(change)

    def test_module_scratch_pose_must_be_identity(self):
        self.rejected(lambda b:b["final"]["module_common_native_operation_suffix"][0]["translation"].update(x=.1))

    def test_boolean_is_not_native_numeric_pose_evidence(self):
        self.rejected(lambda b:b["final"]["module_common_native_operation_suffix"][0]["translation"].update(x=False))

    def test_module_native_common_cannot_be_a_cut(self):
        self.rejected(lambda b:b["final"]["module_common_native_operation_suffix"][1].update(operation="cut"))

    def test_extra_unbound_module_geometry_rejected(self):
        self.rejected(lambda b:b["final"]["module_common_native_operation_suffix"].append(copy.deepcopy(b["final"]["module_common_native_operation_suffix"][0])))


if __name__=="__main__":unittest.main()
