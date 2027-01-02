"""Portable checks for the build guide, editable projects and archived S31 pages."""
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import re
import runpy
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from check_current_state import Check, REFIT, S31_PAGES

ROOT = Path(__file__).resolve().parents[1]
K26 = "design/roller-k26"
K39 = "design/roller-k39"
FLEX = "design/roller-k24/flex"


def load(name):
    return json.loads((ROOT / name).read_bytes())


class BuildGuideTests(unittest.TestCase):
    def verified(self, ref):
        path = ROOT / ref["path"]
        self.assertEqual(path.stat().st_size, ref["bytes"], path)
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), ref["sha256"], path)
        return path

    def test_local_links(self):
        check = Check(ROOT)
        for page in ("README.md", "design/README.md", "design/roller-k28/README.md",
                     "design/roller-k29/README.md", "design/roller-k30/README.md", f"{K39}/README.md",
                     "design/roller-k30/rejected/README.md", "first-prints/README.md", "CURRENT.md",
                     "K10-REVIEW.md", *(f"design/roller-k{k}/README.md" for k in range(23, 27))):
            check.document_links(page, [])
        self.assertEqual(check.errors, [])

    def test_parts_match_both_materials(self):
        petg = load(f"{K26}/slicing.json")["geometry"]
        tpu = load(f"{FLEX}/verified.json")["job"]["paths"]["order"]
        refs = [part["source"] for part in petg] + [part["stl"] for part in tpu]
        self.assertEqual((len(petg), len(tpu)), (16, 4))
        expected = Counter(self.verified(ref) for ref in refs)
        guide = ROOT / "design/README.md"
        listed = Counter()
        for row in guide.read_text(encoding="utf8").splitlines():
            mesh = re.search(r"\]\(([^)]+\.stl)\)", row)
            if mesh:
                listed[(guide.parent / mesh[1]).resolve()] += int(row.split("|")[2])
        self.assertEqual(listed, expected)

    def test_readme_opens_editable_projects(self):
        projects = {
            f"{K26}/plates/Roller-K26-Prepare.3mf": [14, 2],
            f"{FLEX}/K24-flex.3mf": [4],
            f"{K39}/seat/K39-Seat.3mf": [2],
            f"{K39}/plate/K39-Drive.3mf": [5],
        }
        guide = (ROOT / "README.md").read_text(encoding="utf8")
        self.assertCountEqual(re.findall(r"\]\(([^)]+\.3mf)\)", guide), projects.keys())
        files = load(f"{K26}/slicing.json")["files"] + load(f"{FLEX}/verified.json")["job"]["files"]
        files.extend(load(f"{K39}/{folder}/audit.json")["project"] for folder in ("seat", "plate"))
        for name, counts in projects.items():
            ref, = [f for f in files if f["path"] == name]
            with ZipFile(self.verified(ref)) as project:
                self.assertFalse(any(p.endswith(".gcode") for p in project.namelist()))
                settings = ET.fromstring(project.read("Metadata/model_settings.config"))
                self.assertEqual([len(p.findall("model_instance")) for p in settings.findall("plate")], counts)

    def test_k39_bearing_check_and_drive_transfer(self):
        short, full = (load(f"{K39}/{folder}/audit.json") for folder in ("seat", "plate"))
        for audit, names in [(short, ["seat", "cap"]),
                             (full, ["frame", "lid-L", "lid-R", "fresh-pin-L", "fresh-pin-R"])]:
            self.assertTrue(audit["geometry"]["passed"])
            self.assertFalse(audit["support_paths"] or audit["warnings"])
            report = load(self.verified(audit["report"]))
            self.assertEqual(report["return_code"], 0)
            result, = report["sliced_plates"]
            self.assertFalse(result["warning_message"])
            self.assertEqual(audit["grams"], result["filaments"][0]["total_used_g"])
            self.assertEqual(audit["seconds"], int(result["total_predication"]))
            with ZipFile(self.verified(audit["project"])) as project:
                self.assertIsNone(project.testzip())
                settings = ET.fromstring(project.read("Metadata/model_settings.config"))
                objects = [obj.find("metadata[@key='name']").get("value") for obj in settings.findall("object")]
                self.assertEqual(objects, ["K39 " + name for name in names])
                cfg = json.loads(project.read("Metadata/project_settings.config"))
                for key, value in dict(printer_model="Bambu Lab X2D", filament_type=["PETG"],
                                       wall_loops="1", sparse_infill_density="5%", sparse_infill_pattern="gyroid",
                                       enable_support="0", print_sequence="by layer").items():
                    self.assertEqual(cfg[key], value)
                profiles = project.read("Metadata/layer_heights_profile.txt").splitlines()
                self.assertEqual(len(profiles), 2 if audit is short else 3)
            for row in audit["geometry"]["normal_parts"]:
                self.verified(row["stl"])
                self.assertLess(row["maximum_vertex_coordinate_difference_mm"], 0.0001)
        for lid in ("lid-L", "lid-R"):
            self.assertEqual(short["sections"]["cap"], full["paths"][lid]["sections"])
        self.assertEqual(len(full["paths"]["frame"]["sections"]), 4)
        for hand in ("L", "R"):
            gaps = full["paths"]["fresh-pin-" + hand]["slot_half_gap_centerline_mm"]
            self.assertEqual(len(gaps), 16)
            self.assertTrue(all(1.56 < x < 1.92 for x in gaps))

    def test_k28_replacements_and_retained_control(self):
        base = "design/roller-k28"
        trace = load(f"{base}/slicing.json")
        fit = load(f"{base}/fit-slice.json")
        guide = ROOT / base / "README.md"
        links = re.findall(r"\]\(([^)]+\.3mf)\)", guide.read_text(encoding="utf8"))
        jobs = [fit, trace["TPU"]]
        self.assertEqual(links, ["plates/K28-Fit.3mf", "plates/K28-Inserts.3mf"])
        meshes = Counter()
        for link, job, n in zip(links, jobs, [3, 4], strict=True):
            files = [self.verified(f) for f in job["files"]]
            self.assertEqual(files[0], guide.parent / link)
            with ZipFile(files[0]) as project:
                self.assertFalse(any(p.endswith(".gcode") for p in project.namelist()))
                conf = ET.fromstring(project.read("Metadata/model_settings.config"))
                self.assertEqual([len(p.findall("model_instance")) for p in conf.findall("plate")], [n])
                self.assertEqual("Metadata/layer_heights_profile.txt" in project.namelist(), n == 3)
            with ZipFile(files[1]) as job_file:
                code = job_file.read("Metadata/plate_1.gcode")
                self.assertEqual(hashlib.sha256(code).hexdigest(), job["gcode_sha256"])
                self.assertNotIn(b"; FEATURE: Support", code)
            for part in job["geometry"]["normal_parts"]:
                self.assertLess(part["source_error_mm"], 0.0001)
                meshes[self.verified(part["stl"])] += 1
        expected = Counter()
        for row in guide.read_text(encoding="utf8").splitlines():
            mesh = re.search(r"\]\(([^)]+\.stl)\)", row)
            if mesh:
                expected[guide.parent / mesh[1]] += int(row.split("|")[2])
        self.assertEqual(meshes, expected)
        self.assertEqual(set(fit["fit"]), {"lid-L", "lid-R"})
        for side, case in fit["fit"].items():
            self.assertEqual(case["feet_layers_mm"], [20.6, 20.7, 20.8])
            self.assertEqual(case["case_opening_mm"], 40.5)
            self.assertEqual(fit["rejected_uniform"][side]["case_opening_mm"], 40.4)
        for item in trace["TPU"]["paths"]["order"]:
            delta = item["flat_shift_mm"]
            self.assertEqual(delta["count"], 24)
            self.assertTrue(0.04 < delta["low"] <= delta["high"] < 0.06)

    def test_k28_pair_and_lid_evidence(self):
        base = "design/roller-k28"
        v = load(f"{base}/review/views.json")
        original = load(f"{K26}/review/views.json")
        self.assertEqual(v["source"], original["model"])
        self.assertEqual(v["views"][:43], original["views"])
        self.assertEqual(len(v["views"]), 48)
        self.verified(v["model"])
        scan = load(f"{base}/review/scan.json")
        self.assertEqual(scan["model"], v["model"])
        self.assertTrue(scan["restored"])
        self.assertEqual(scan["flags"], [[1, 3], [2, 4]])
        self.assertEqual(len(scan["rows"]), 139)
        for name, count in {"stops": 43, "close": 48, "lift": 39, "access": 86, "drop": 24}.items():
            data = load(f"{base}/{name}.json")
            self.assertEqual(data["model"], v["model"])
            self.assertEqual(data["runtime"], v["runtime"])
            self.assertEqual(data["status"], "completed")
            self.assertEqual(data["findings"], [])
            self.verified(data["method"])
            self.verified(data["script"])
            self.assertEqual(sum(len(g["native_boolean_ledger"]) for g in data["groups"]), count)
            for g in data["groups"]:
                self.assertTrue(g["source_metrics_preserved"])
                self.assertTrue(g["controls"])
                for i, row in enumerate(g["native_boolean_ledger"]):
                    self.assertEqual(i in g["controls"], not row["empty_native_topology"])
                    self.assertEqual(row["empty_native_topology"], g["expect_empty"][row["label"]])

    def test_k29_uses_the_grooved_frame_and_one_matched_lid_design(self):
        base = "design/roller-k29"
        prior = load("design/roller-k28/review/views.json")
        review = load(f"{base}/review/views.json")
        self.assertEqual(review["source"], prior["model"])
        self.assertEqual(review["views"][:48], prior["views"])
        self.assertEqual(len(review["views"]), 52)
        self.verified(review["model"])
        for name in ("frame", "frame-coupon", "liner", "cushion"):
            self.assertEqual(review["stock"][name], prior["stock"][name])
        self.assertNotEqual(review["stock"]["lid"], prior["stock"]["lid"])
        evidence = load(f"{base}/slicing.json")
        for f in evidence["files"]:
            self.verified(f)
        with ZipFile(self.verified(evidence["files"][0])) as project:
            self.assertNotIn("Metadata/plate_1.gcode", project.namelist())
            self.assertIn("Metadata/layer_heights_profile.txt", project.namelist())
        with ZipFile(self.verified(evidence["files"][1])) as job:
            code = job.read("Metadata/plate_1.gcode")
            self.assertEqual(hashlib.sha256(code).hexdigest(), evidence["gcode_sha256"])
            self.assertNotIn(b"; FEATURE: Support", code)
        parts = evidence["geometry"]["normal_parts"]
        self.assertEqual([p["name"] for p in parts], ["frame", "lid-L", "lid-R"])
        for p in parts:
            self.assertEqual(p["stl"], review["stock"][p["name"].split("-")[0]]["stl"])
            self.verified(p["stl"])
        for side, hand in (("L", "1"), ("R", "-1")):
            lid = evidence["fit"]["lids"]["lid-" + side]
            self.assertEqual(lid["case_opening_mm"], 40.5)
            for a, b in zip(lid["split"], evidence["fit"]["frame"][hand], strict=True):
                for u, v, delta in zip(a["shoulder_paths_mm"], b["shoulder_paths_mm"],
                                       (-0.4, 0.4, -0.4, 0.4), strict=True):
                    self.assertAlmostEqual(u - v, delta, delta=0.002)

    def test_k29_rejects_old_overtravel_assumption(self):
        base = "design/roller-k29"
        self.assertEqual(load(f"{base}/close.json")["status"], "failed")
        self.assertEqual(load(f"{base}/close-full.json")["findings"], ["Axial range 1 contains 0.8"])
        current = load(f"{base}/review/views.json")
        for test, count in (("closure", 67), ("stops", 43), ("access", 86), ("lift", 39)):
            r = load(f"{base}/{test}.json")
            self.assertEqual(r["status"], "completed")
            self.assertEqual(r["findings"], [])
            self.assertEqual(r["model"], current["model"])
            self.assertEqual(r["runtime"], current["runtime"])
            self.verified(r["script"])
            self.verified(r["method"])
            self.assertEqual(sum(len(g["native_boolean_ledger"]) for g in r["groups"]), count)
            for g in r["groups"]:
                self.assertTrue(g["source_metrics_preserved"])
                for row in g["native_boolean_ledger"]:
                    self.assertEqual(row["empty_native_topology"], g["expect_empty"][row["label"]])
                    self.assertEqual(row["id"] in g["controls"], not row["empty_native_topology"])
        closure, = load(f"{base}/closure.json")["groups"]
        expected = closure["expect_empty"]
        self.assertTrue(expected["Axial range 1 contains -0.5"])
        self.assertTrue(expected["Axial range 1 contains 0.3"])
        self.assertFalse(expected["outboard plus .8 exits gauge"])
        self.assertFalse(expected["outboard plus .8 blocked by lower shoulder"])

    def test_k30_native_split_and_rejection_of_mislocated_features(self):
        base = ROOT / "design/roller-k30"
        split = runpy.run_path(str(base / "split30.py"))["verify_split"]
        edges = load(base / "split-edges.json")
        self.verified(edges["script"])
        prior = load("design/roller-k29/review/views.json")
        v = load(base / "review/views.json")
        self.assertEqual(v["source"], prior["model"])
        self.assertEqual(v["runtime"], edges["runtime"])
        with ZipFile(self.verified(v["model"])) as native, ZipFile(self.verified(v["source"])) as old:
            doc = json.loads(native.read("model.json"))
            self.assertEqual(doc["views"][:52], json.loads(old.read("model.json"))["views"])
        self.assertEqual(len(doc["views"]), 58)
        self.assertEqual(len(doc["document"]["history"]["features"]), 54)
        replay = load(base / "review/reopen.json")
        self.assertEqual(replay["model"], v["model"])
        self.assertTrue(replay["unchanged"] and replay["views_match"])
        self.assertEqual(replay["reopen"]["error_count"], 0)
        self.assertEqual([p["view"] for p in replay["captures"]], v["views"][52:])
        for p in replay["captures"]:
            self.verified(p["photo"])
        for role in ("cushion", "liner"):
            self.assertEqual(v["stock"][role], prior["stock"][role])
        for role, entry in edges["profiles"].items():
            build = load(base / role / "build.json")
            self.assertTrue(build["replayed"])
            self.verified(build["model"])
            self.verified(build["script"])
            self.assertEqual(entry["step"], v["stock"][role]["step"])
            self.assertEqual(entry["step"], build["parts"][role]["step"])
            self.verified(entry["step"])
        split(edges["profiles"])
        for role, x, y in (("frame", 27.6, -83), ("lid", 41.5, 79.8),
                           ("frame", 30.88, 96.86), ("lid", 20.75, 19)):
            damaged = copy.deepcopy(edges["profiles"])
            point = next(p for path in damaged[role]["edges"] for p in path if p == [x, y])
            point[0] += .1
            with self.assertRaises(AssertionError):
                split(damaged)

    def test_k30_housing_and_service_exceptions_are_exact(self):
        base = ROOT / "design/roller-k30"
        v = load(base / "review/views.json")
        self.verified(v["script"])
        scan = load(base / "review/scan.json")
        self.verified(scan["views"])
        self.assertEqual(scan["model"], v["model"])
        self.assertTrue(scan["restored"])
        self.assertEqual((scan["pairs"], scan["close"], scan["controls"]), (666, 102, 37))
        self.assertEqual(scan["width_mm"], 295.8)
        self.assertEqual(scan["flags"], [[1, 3], [2, 4]])
        self.assertEqual(len({tuple(row["pair"]) for row in scan["rows"]}), 139)
        for row in scan["rows"]:
            a, b = row["pair"]
            self.assertEqual(row["hit"], a == b or row["pair"] in scan["flags"])
        counts = {"access": (86, 26), "closure": (93, 43), "lift": (39, 18),
                  "drop": (27, 14), "stops": (51, 20), "order": (14, 9), "service": (53, 22)}
        for name, expected in counts.items():
            record = load(base / (name + ".json"))
            findings = ["vertical lift near cap", "vertical lift far cap"] if name == "service" else []
            self.assertEqual(record["findings"], findings)
            self.assertEqual(record["status"], "findings" if findings else "completed")
            self.assertEqual(record["model"], v["model"])
            self.assertEqual(record["runtime"], v["runtime"])
            for key in ("script", "method", "access_source"):
                self.verified(record[key])
            rows, controls, actual = 0, 0, []
            for group in record["groups"]:
                self.assertTrue(group["source_metrics_preserved"])
                for item in group["imports"]:
                    self.verified(item["file"])
                    self.assertEqual(item["file"]["sha256"], item["payload_sha256"])
                for i, row in enumerate(group["native_boolean_ledger"]):
                    label, empty = row["label"], row["empty_native_topology"]
                    self.assertEqual(row["id"], i)
                    self.assertEqual(empty, row["result_metrics"]["triangle_count"] == 0)
                    self.assertEqual(i in group["controls"], not group["expect_empty"][label])
                    if empty != group["expect_empty"][label]:
                        actual.append(label)
                    rows += 1
                controls += len(group["controls"])
            self.assertEqual(actual, findings)
            self.assertEqual((rows, controls), expected)
        self.assertEqual(load(base / "rejected/offset-scan.json")["flags"][2:],
                         [[32, 36], [32, 38], [33, 37], [33, 39]])
        inventory = load(base / "rejected/inventory.json")
        by_path = {item["path"]: item for item in inventory["files"]}
        for file, archive in inventory["copies"].items():
            self.verified(dict(by_path[archive], path=base / "rejected" / file))

    def test_k30_seam_down_prepare_and_sliced_paths(self):
        base = ROOT / "design/roller-k30"
        s = load(base / "slicing.json")
        parts = load(base / "review/views.json")["stock"]
        project, job, report, *_ = [self.verified(ref) for ref in s["files"]]
        self.assertGreater(s["bed_margin_mm"], 1.25)
        self.assertEqual(load(report)["sliced_plates"][0]["warning_message"], "")
        self.assertTrue(s["geometry"]["passed"])
        self.assertEqual([p["stl"] for p in s["geometry"]["normal_parts"]],
                         [parts[role]["stl"] for role in ("frame", "lid", "lid")])
        for part in s["geometry"]["normal_parts"]:
            self.verified(part["stl"])
            self.assertLess(part["source_error_mm"], .0001)
        with ZipFile(project) as f:
            self.assertFalse(any(p.endswith(".gcode") for p in f.namelist()))
            self.assertIn("Metadata/layer_heights_profile.txt", f.namelist())
            cfg = json.loads(f.read("Metadata/project_settings.config"))
            for key, expected in {"wall_loops": "1", "enable_support": "0", "infill_direction": "22.5",
                                  "sparse_infill_pattern": "gyroid", "sparse_infill_density": "5%",
                                  "print_sequence": "by layer", "filament_type": ["PETG"]}.items():
                self.assertEqual(cfg[key], expected)
        with ZipFile(job) as f:
            code = f.read("Metadata/plate_1.gcode")
            self.assertEqual(hashlib.sha256(code).hexdigest(), s["gcode_sha256"])
            self.assertNotRegex(code, rb"; FEATURE: (Support|Prime tower|Inner wall)")
        for hand in ("-1", "1"):
            self.assertEqual(s["fit"][hand]["bearings"], [[26, 7.13], [26, 7.13]])
        for lid in ("lid-L", "lid-R"):
            self.assertEqual(s["fit"][lid]["case_opening_mm"], 40.5)
        self.assertLess(max(b["max_interval_mm"] for g in s["bridges"].values() for b in g), 28)

    def test_wheel_and_assembly_history(self):
        for report in ("wheel/wheel.json", "review/views.json"):
            record = load(f"{K26}/{report}")
            with ZipFile(self.verified(record["model"])) as native:
                model = json.loads(native.read("model.json"))
            self.assertEqual(len(model["document"]["history"]["features"]), record["features"])
            if report == "review/views.json":
                self.assertEqual([v["name"] for v in model["views"]], record["views"])
                self.assertEqual(record["views"][40:], [
                    "41 Bare 128 wheels", "42 Level on wheels", "43 Wheel and pin access",
                ])


class HistoricalPageTests(unittest.TestCase):
    def test_s31_pages_only_resolve_for_original_references(self):
        document = f"{REFIT}/improvements.json"
        sources = load(document)["sources"]
        self.assertEqual(len(S31_PAGES), 3)
        for pointer, (path, sha) in S31_PAGES.items():
            ref = sources[int(pointer.split("/")[-1])]
            self.assertEqual((ref["path"], ref["sha256"]), (path, sha))
            self.assertTrue(Check(ROOT).hash_file(path, sha, document, pointer))
            self.assertFalse(Check(ROOT).hash_file(path, sha, document, "/other"))
            self.assertFalse(Check(ROOT).hash_file(path, sha, "other.json", pointer))
            self.assertFalse(Check(ROOT).hash_file(path, "0" * 64, document, pointer))
            self.assertFalse(Check(ROOT).hash_file("other.md", sha, document, pointer))

    def test_early_drive_studies_still_match_s31(self):
        old = (ROOT / "S31.md").read_bytes()
        for study, group, key in (
            ("architecture-audit", "source_evidence", 0),
            ("bearing-research", "inputs", "README"),
            ("native-DS1", "inputs", "README.md"),
            ("native-DS2", "inputs", "README.md"),
            ("requirements-and-stack", "source_bindings", 0),
        ):
            ref = load(f"design/drive-stack-redesign-2026-10-18/{study}.json")[group][key]
            self.assertEqual(ref["path"], "README.md")
            self.assertEqual(ref["sha256"], hashlib.sha256(old).hexdigest())
            if "bytes" in ref:
                self.assertEqual(ref["bytes"], len(old))


if __name__ == "__main__":
    unittest.main()
