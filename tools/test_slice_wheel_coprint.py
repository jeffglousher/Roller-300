"""Regression guards for the actual X2D configuration failures from this study."""
import unittest

from slice_wheel_coprint import validate_multimaterial_config


class TwoNozzleSerialization(unittest.TestCase):
    def setUp(self):
        self.config = {"filament_settings_id": ["PETG", "TPU-AMS"],
            "nozzle_diameter": [.4, .4],
            "filament_self_index": [1]*6+[2]*6,
            "filament_extruder_variant": list(range(6))*2,
            "flush_volumes_matrix": [0, 280, 280, 0]*2,
            "flush_multiplier": [1, 1], "flush_multiplier_fast": [1.2, 1.2]}

    def test_complete_two_material_main_configuration(self):
        validate_multimaterial_config(self.config)

    def test_original_six_indices_triggered_startup_oom(self):
        self.config["filament_self_index"] = [1]*6
        with self.assertRaisesRegex(ValueError, "variant"):
            validate_multimaterial_config(self.config)

    def test_one_material_square_was_split_between_nozzles(self):
        self.config["flush_volumes_matrix"] = [0, 280, 280, 0]
        with self.assertRaisesRegex(ValueError, "per physical nozzle"):
            validate_multimaterial_config(self.config)

    def test_same_length_indices_cannot_all_point_to_petg(self):
        self.config["filament_self_index"] = [1]*12
        with self.assertRaisesRegex(ValueError, "own material"):
            validate_multimaterial_config(self.config)

    def test_correct_matrix_but_single_multiplier_failed_gcode_export(self):
        self.config["flush_multiplier"] = [1]
        with self.assertRaisesRegex(ValueError, "multiplier"):
            validate_multimaterial_config(self.config)

    def test_zero_purge_is_never_an_optimistic_cost_scenario(self):
        self.config["flush_volumes_matrix"][1] = 0
        with self.assertRaisesRegex(ValueError, "Positive"):
            validate_multimaterial_config(self.config)


if __name__ == "__main__":
    unittest.main()
