"""Portable checks for the build guide, editable projects and archived S31 pages."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from check_current_state import Check, REFIT, S31_PAGES

ROOT = Path(__file__).resolve().parents[1]
K26 = "design/roller-k26"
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
        for page in ("README.md", "design/README.md", "first-prints/README.md", "CURRENT.md",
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
        }
        guide = (ROOT / "README.md").read_text(encoding="utf8")
        self.assertCountEqual(re.findall(r"\]\(([^)]+\.3mf)\)", guide), projects.keys())
        files = load(f"{K26}/slicing.json")["files"] + load(f"{FLEX}/verified.json")["job"]["files"]
        for name, counts in projects.items():
            ref, = [f for f in files if f["path"] == name]
            with ZipFile(self.verified(ref)) as project:
                self.assertFalse(any(p.endswith(".gcode") for p in project.namelist()))
                settings = ET.fromstring(project.read("Metadata/model_settings.config"))
                self.assertEqual([len(p.findall("model_instance")) for p in settings.findall("plate")], counts)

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
