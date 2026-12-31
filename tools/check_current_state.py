#!/usr/bin/env python3
"""Read-only S31 and DS10 integrity/link checks; no CAD replay, geometry inspection or authoring.

Run from any directory: python tools/check_current_state.py [--root PATH]
Only retained current registers and their referenced local files are traversed.
The checker prints a concise result and writes no reports, caches or snapshots.
"""

import argparse
from copy import deepcopy
import hashlib
import io
import json
import math
import re
import struct
import sys
import tarfile
import zipfile
from collections import Counter, deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
sys.dont_write_bytecode = True
from native_stl_payload import payload
from validate_cradle_service import joined, complement, qualify_interval
from fixture_source_transfer import (TRANSFER_PATH, SOURCE_SHA as FIXTURE_DONOR_SHA,
    SOURCE_FEATURES as FIXTURE_DONOR_FEATURES, DONOR_PATHS as FIXTURE_DONOR_PATHS,
    validate_transfer, validate_donor)
import hood_source_transfer as hood
from validate_battery_corridors import validate as validate_battery_corridors
from validate_positioning_allowances import validate as validate_positioning_allowances
from validate_purchased_wheel_envelope import validate as validate_purchased_wheel_envelope
from validate_purchased_wheel_envelope import validate_candidates as validate_wheel_candidates
from validate_indoor_wheel import validate as validate_indoor_wheel


REVISION = "S31"
MODEL_SHA = "36d1d909325a91d280ef30f454e5e84f53d507e59b0661adcdc77852c77a1f36"
FEATURE_COUNT = 2818
VIEW_COUNT = 40
PLANNING_OCCURRENCE_IDS = {286, 287, 288, 289, 290}
REFIT = "design/interior-refit-2026-10-10"
JSON_ROOTS = (
    "parameters.json", "test-record.json", "parts-sources.json", "checks/bom-check.json",
    "design/assembly-view-presets.json",
    "design/battery-body-candidates.json", "design/battery-corridor-review.json",
    "design/positioning-allowance-review.json",
    "design/purchased-wheel-candidates.json", "design/purchased-wheel-envelope-review.json",
    "design/pi-gpio-candidates.json",
    f"{REFIT}/validation-summary.json", f"{REFIT}/parts.json",
    f"{REFIT}/harness-register.json", f"{REFIT}/equipment-interface-research.json",
    f"{REFIT}/improvements.json", f"{REFIT}/captures.json",
    f"{REFIT}/native-exports.json", "first-prints/print-sequence.json",
    f"{REFIT}/cradle-service-clearance.json",
    f"{REFIT}/assembly-register.json",
    f"{REFIT}/service-access-validation.json", f"{REFIT}/cassette-service-validation.json",
    f"{REFIT}/pack-service-validation.json",
    f"{REFIT}/board-retention-validation.json", f"{REFIT}/output-clamp-access-validation.json",
    f"{REFIT}/frame-adjustment-validation.json", f"{REFIT}/drive-board-service-validation.json",
    f"{REFIT}/connected-packing-validation.json", f"{REFIT}/mux-service-validation.json",
    f"{REFIT}/cassette-geometry-equivalence.json",
    f"{REFIT}/end-anchor-service-validation.json", f"{REFIT}/cassette-guard-relief-validation.json",
    f"{REFIT}/drive-full-chassis-collision-scout.json", f"{REFIT}/tie-anchor-drive-transfer-validation.json",
    f"{REFIT}/saved-view-validation.json", f"{REFIT}/frame-drive-final-source-transfer.json",
    "first-prints/meshes/manifest.json",
    "first-prints/chassis-fit-2026-10-07/selected-wheel.json",
)
if REVISION in {"S30", "S31"}:
    JSON_ROOTS += (TRANSFER_PATH, f"{REFIT}/native-static-layout-S29-donor.json")
if REVISION == "S31":
    JSON_ROOTS += (hood.TRANSFER_PATH, f"{REFIT}/single-hood-validation.json",
                   f"{REFIT}/single-hood-authoring.json")
# The published S31 pages moved together with their original relative link bases.
# Only these three fields of the immutable improvements report cite those bytes.
S31_PAGES = {
    "/sources/7": ("first-prints/README.md", "a1d241fc2778a56876009f2d44cd51eef2891bd50320fe98efe1984b893497f9"),
    "/sources/21": ("README.md", "3cf84829640b5669ca91f69b21f2f7c45632e173ba919ce186841df08e8d388d"),
    "/sources/22": ("design/README.md", "42ca6429a5b6409c200c0e02e4a5571b1454ad46ba95a04ea4a8cc9d8289ef4d"),
}
S31_PATHS = {path: path.replace("README.md", "S31.md") for path, _ in S31_PAGES.values()}

DOC_ROOTS = (
    "README.md", "PLAN.md", "design/README.md", "first-prints/README.md",
    f"{REFIT}/README.md", f"{REFIT}/index.html", "knowledge/index.md",
    "knowledge/components/index.md", "knowledge/references/index.md",
    "knowledge/references/open-knowledge-format.md",
    *(f"knowledge/components/{name}.md" for name in (
        "e01-battery", "e02-pixracer", "e03-pi", "m05-wheel-hub",
        "m07-output-shaft", "s01-tof", "s02-thermal-camera", "s03-visible-camera",
    )),
)
ROOT_PATH = re.compile(
    r"^(?:\.{1,2}/|(?:design|first-prints|knowledge|tools)/|"
    r"(?:README|PLAN|BOM|Roller-300|parameters|parts-sources|test-record|bom)\.)"
)
LOCAL_EXTENSIONS = {".json", ".md", ".html", ".png", ".jpg", ".pdf", ".zip",
                    ".3mf", ".stl", ".step", ".nbcad", ".xlsx", ".js", ".mjs"}
MOUNT_STUDY = "design/wheel-mount-review-2026-10-18"
ORGANIC_STUDY = "design/indoor-wheel-2026-10-18"
ARCHIVED_FILES = {
    **{f"{MOUNT_STUDY}/native/{name}": (f"{MOUNT_STUDY}/rejected-native-models-archive.json", "tar")
       for name in ("NM1-first-union-failure.limo", "Roller-300-NM1-wheel-mount.limo",
                    "Roller-300-NM1-wheel-mount-clean.limo", "NM1-hardware-void-witness.limo")},
    **{f"{ORGANIC_STUDY}/native/{name}": (f"{ORGANIC_STUDY}/rejected-native-stl-archive.json", "zip")
       for name in ("NIW4-organic-rotor.stl", "NIW4-organic-light-rotor.stl")},
}
VERSION_INDEX = f"{MOUNT_STUDY}/retained-source-versions.json"
BASELINE_CHECKER_SHA = "687cc7dd66bd8d7f810f03417d50e9a31930191f4bbc6a024f7319b3289b9677"
CAPTURED_REJECTION_SHA = "0e76b7774e4973d29ab975bb3324a954f33af3d628287cfe428dd3a32f3a3820"
COMPLETED_REJECTION_SHA = "bedca26a6380676fdcbbd126b4042d92213d17fbf7bcff5f09a44ddb9d789327"
VERSION_CONTEXTS = {
    **{(document, pointer): ("tools/check_current_state.py", BASELINE_CHECKER_SHA)
       for document, pointer in ((f"{MOUNT_STUDY}/verification-baseline.json", "/checker"),
          (f"{REFIT}/improvements.json", "/sources/30"),
          ("design/indoor-wheel-2026-10-17/verification-summary.json", "/inputs/2"),
          ("design/indoor-wheel-2026-10-17/verification-initial.json", "/inputs/2"))},
    **{(f"{MOUNT_STUDY}/assembly-audit.json", pointer):
       (f"{MOUNT_STUDY}/native-NM1-final.json", CAPTURED_REJECTION_SHA)
       for pointer in ("/inputs/rejected_NM1_clean_rebuild", "/candidate_disposition/evidence")},
    **{(f"{MOUNT_STUDY}/assembly-final.json", f"/historical_audit_erratum/stale_snapshot_pin_locations/{i}/captured_in_progress_pin"):
       (f"{MOUNT_STUDY}/native-NM1-final.json", CAPTURED_REJECTION_SHA) for i in range(2)},
}


class HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        self.links.extend(value for key, value in attrs
                          if key in ("href", "src") and value)


class Check:
    def __init__(self, root):
        self.root = root.resolve()
        self.errors = []
        self.counts = Counter()
        self.hashes = {}
        self.zips = set()
        self.documents = {}
        self.checked_links = set()
        self.bom_ids = set()
        self.model = {}
        self.hood_chain = None

    def require(self, condition, message):
        if not condition:
            self.errors.append(message)
        return condition

    def drive_stack_evidence(self):
        """Versioned native execution/archive custody has a dedicated strict checker.

        Generic recursive path/hash traversal cannot interpret native delta archives,
        process-local IDs or explicitly retained old execution-source versions.
        This boundary requires the complete DS10 certificate; it never skips proof.
        """
        if getattr(self, "_drive_stack_checked", False):
            return
        self._drive_stack_checked = True
        try:
            from validate_drive_stack_ds10 import validate
            result = validate(self.root)
            self.require(result["run_complete"] and result["physical_release"] is False,
                         "DS10 native closure/physical hold differs")
            self.counts["DS10_nominal_relationships_reviewed"] = result["nominal_relationships_reviewed"]
            self.counts["DS10_continuous_input_relationships"] = result["input_travel_relationships_closed"]
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, zipfile.BadZipFile) as error:
            self.errors.append("DS10 dedicated evidence validation: " + str(error))

    def relative(self, path):
        return path.relative_to(self.root).as_posix()

    def load_json(self, relative):
        if relative in self.documents:
            return self.documents[relative]
        path = self.root / relative
        try:
            def unique(pairs):
                result = {}
                for key, value in pairs:
                    if key in result:
                        raise ValueError(f"duplicate JSON key: {key}")
                    result[key] = value
                return result
            def invalid_constant(value):
                raise ValueError(f"non-finite JSON constant: {value}")
            data = json.loads(path.read_text(encoding="utf-8-sig"),
                              object_pairs_hook=unique, parse_constant=invalid_constant)
            self.documents[relative] = data
            self.counts["json"] += 1
            return data
        except (OSError, ValueError) as error:
            self.errors.append(f"{relative}: {error}")
            return None

    def retained_member(self, archive_binding, member, expected, size, kind):
        """Read exact retained bytes in memory; never extract or replace a file."""
        archive_path = (self.root / archive_binding["path"]).resolve()
        if not archive_path.is_relative_to(self.root) or Path(member).name != member or member in ("", ".", ".."):
            raise ValueError("unsafe retained archive path/member")
        if type(size) is not int or not 0 <= size <= 16 * 1024 * 1024:
            raise ValueError("retained member size outside bounded scope")
        raw = archive_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != archive_binding["sha256"] or len(raw) != archive_binding["bytes"]:
            raise ValueError("retained archive SHA256/size mismatch")
        if kind == "zip":
            with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                matches = [entry for entry in archive.infolist() if entry.filename == member]
                if len(matches) != 1 or matches[0].is_dir() or matches[0].file_size != size:
                    raise ValueError("retained ZIP member missing, duplicated or wrong size")
                data = archive.read(matches[0])
        else:
            with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
                matches = [entry for entry in archive.getmembers() if entry.name == member]
                if len(matches) != 1 or not matches[0].isfile() or matches[0].size != size:
                    raise ValueError("retained TAR member missing, duplicated, linked or wrong size")
                data = archive.extractfile(matches[0]).read()
        if len(data) != size or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError("retained member SHA256/size mismatch")
        self.counts["retained_archive_reads"] += 1
        return data

    def read_bytes(self, relative):
        path = self.root / relative
        if path.exists():
            # A corrupt loose file cannot be hidden by an older archive copy.
            return path.read_bytes()
        if relative not in ARCHIVED_FILES:
            return path.read_bytes()
        index_path, kind = ARCHIVED_FILES[relative]
        index = self.load_json(index_path)
        if not index or index.get("owner") != "Roller-300":
            raise ValueError("retained archive registry missing or has wrong owner")
        rows = [r for r in index["members"] if r.get("path", r.get("original_path")) == relative]
        if len(rows) != 1:
            raise ValueError("retained original path missing or duplicated")
        row = rows[0]
        binding = index["archive"] if kind == "tar" else {"path": index["archive_path"],
            "sha256": index["archive_sha256"], "bytes": index["archive_bytes"]}
        return self.retained_member(binding, row.get("member", row.get("archive_member")),
            row.get("sha256", row.get("original_sha256")), row.get("bytes", row.get("original_bytes")), kind)

    def digest(self, relative):
        if relative not in self.hashes:
            try:
                hasher = hashlib.sha256()
                if (self.root / relative).is_file():
                    with (self.root / relative).open("rb") as stream:
                        for block in iter(lambda: stream.read(1024 * 1024), b""):
                            hasher.update(block)
                else:
                    hasher.update(self.read_bytes(relative))
                self.hashes[relative] = hasher.hexdigest()
                self.counts["hashed_files"] += 1
            except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, zipfile.BadZipFile, RuntimeError) as error:
                self.errors.append(f"{relative}: {error}")
                return None
        return self.hashes[relative]

    def historical_snapshot(self, document, location, relative, expected):
        """Only eight named historical fields may resolve an exact older version."""
        if VERSION_CONTEXTS.get((document, location)) != (relative, expected):
            return False
        try:
            index = self.load_json(VERSION_INDEX)
            if not index or index.get("schema") != "roller300.retained-source-versions.v1" or index.get("current_acceptance_claim") is not False:
                raise ValueError("historical version registry is not explicitly non-acceptance evidence")
            rows = [v for v in index["versions"] if (v["original_path"], v["captured_sha256"]) == (relative, expected)
                    and {"document": document, "json_pointer": location} in v["contexts"]]
            if len(rows) != 1:
                raise ValueError("historical source version/context missing or duplicated")
            snapshot = rows[0]["snapshot"]
            if snapshot.get("sha256") != expected:
                raise ValueError("historical snapshot fingerprint differs from the exact captured version")
            if "archive" in snapshot:
                data = self.retained_member(snapshot["archive"], snapshot["member"], expected, snapshot["bytes"], "zip")
            else:
                snapshot_path = (self.root / snapshot["path"]).resolve()
                if not snapshot_path.is_relative_to(self.root):
                    raise ValueError("historical snapshot escapes repository")
                data = snapshot_path.read_bytes()
                if hashlib.sha256(data).hexdigest() != expected or len(data) != snapshot["bytes"] or snapshot["sha256"] != expected:
                    raise ValueError("exact historical checker bytes missing")
            if expected == CAPTURED_REJECTION_SHA:
                captured = json.loads(data)
                overlay = self.load_json(f"{MOUNT_STUDY}/assembly-final.json")
                audit = self.load_json(f"{MOUNT_STUDY}/assembly-audit.json")
                erratum = overlay["historical_audit_erratum"]
                old = {"path": relative, "sha256": expected, "bytes": 117353}
                current = {"path": relative, "sha256": COMPLETED_REJECTION_SHA, "bytes": 159010}
                pointers = {r["json_pointer"]: r["captured_in_progress_pin"] for r in erratum["stale_snapshot_pin_locations"]}
                if (len(data) != 117353 or captured.get("run_complete") is not False or
                    not captured.get("status", "").startswith("REJECTED") or
                    erratum.get("frozen_audit_preserved") is not True or erratum.get("blanket_historical_binding_validity_claim") is not False or
                    pointers != {"/inputs/rejected_NM1_clean_rebuild": old, "/candidate_disposition/evidence": old} or
                    audit["inputs"]["rejected_NM1_clean_rebuild"] != old or audit["candidate_disposition"]["evidence"] != old or
                    erratum["completed_rejection_record"] != current or overlay.get("run_complete") is not True or overlay.get("physical_release") != "HOLD"):
                    raise ValueError("historical capture/completed-record erratum differs from the exact two old fields")
                for binding in overlay["inputs"].values():
                    if not self.hash_file(binding["path"], binding["sha256"]):
                        raise ValueError("new assembly overlay has an invalid current source fingerprint")
                completed = self.load_json(relative)
                if (not self.hash_file(relative, COMPLETED_REJECTION_SHA) or completed.get("run_complete") is not True or
                    completed.get("candidate_geometry_accepted") is not False or not completed.get("status", "").startswith("REJECTED")):
                    raise ValueError("completed record is not the exact completed rejection")
            self.counts["exact_historical_snapshots"] += 1
            return True
        except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, zipfile.BadZipFile, RuntimeError) as error:
            self.errors.append(f"{document}:{location}: historical source snapshot rejected: {error}")
            return False

    def hash_file(self, relative, expected, document=None, location=None):
        if document == f"{REFIT}/improvements.json" and location in S31_PAGES:
            if not self.require(S31_PAGES[location] == (relative, expected),
                                f"{document}:{location}: wrong S31 document or hash"):
                return False
            relative = S31_PATHS[relative]
        actual = self.digest(relative)
        if expected and actual != expected and self.historical_snapshot(document, location, relative, expected):
            return True
        return self.require(bool(expected) and actual == expected,
                            f"{relative}: SHA256 mismatch (expected {expected}, got {actual})")

    def zip_crc(self, relative):
        if relative in self.zips:
            return
        self.zips.add(relative)
        try:
            source = self.root / relative if (self.root / relative).is_file() else io.BytesIO(self.read_bytes(relative))
            with zipfile.ZipFile(source) as archive:
                bad = archive.testzip()
                self.require(bad is None, f"{relative}: ZIP CRC failed at {bad}")
            self.counts["zip_crc"] += 1
        except (OSError, ValueError, zipfile.BadZipFile, RuntimeError) as error:
            self.errors.append(f"{relative}: invalid ZIP: {error}")

    def native_model(self):
        name = "Roller-300.nbcad"
        self.hash_file(name, MODEL_SHA)
        self.zip_crc(name)
        try:
            with zipfile.ZipFile(self.root / name) as archive:
                manifest = json.loads(archive.read("manifest.json"))
                self.require(manifest.get("format") == "limo-cad-project", "Native container format changed")
                model = json.loads(archive.read(manifest["model"]))
            self.model = model
            features = model["document"]["history"]["features"]
            self.require(len(features) == FEATURE_COUNT, f"Native feature count {len(features)} != {FEATURE_COUNT}")
            self.require(len({f["id"] for f in features}) == len(features), "Native feature IDs are duplicated")
            bad = [f["id"] for f in features if f.get("status", {}).get("state") != "ok"]
            self.require(not bad, f"Native features have non-ok saved status: {bad}")
            views = model["views"]
            self.require(len(views) == VIEW_COUNT, f"Native saved-view count {len(views)} != {VIEW_COUNT}")
            self.require(len({v["name"] for v in views}) == VIEW_COUNT, "Native view names are duplicated")
            self.counts["features"] = len(features)
            self.counts["views"] = len(views)
            return views
        except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
            self.errors.append(f"{name}: saved metadata unavailable: {error}")
            return []

    def resolve_link(self, document, target, base="document"):
        target = target.strip().strip("<>")
        parts = urlsplit(target)
        if parts.scheme or parts.netloc or not parts.path:
            return None
        path = (self.root if base == "root" else (self.root / document).parent) / unquote(parts.path)
        path = path.resolve()
        try:
            relative = self.relative(path)
        except ValueError:
            self.errors.append(f"{document}: local reference escapes repository: {target}")
            return None
        key = (document, target)
        if key not in self.checked_links:
            self.checked_links.add(key)
            self.counts["local_links"] += 1
            retained = relative in ARCHIVED_FILES and self.digest(relative) is not None
            self.require(path.exists() or retained, f"{document}: missing local reference: {target}")
        return relative if path.is_file() or relative in ARCHIVED_FILES and self.digest(relative) is not None else None

    def json_links(self, document, data, queue, location=""):
        if document.startswith("design/drive-stack-redesign-2026-10-18/"):
            self.drive_stack_evidence()
            return
        if isinstance(data, dict):
            for key, value in data.items():
                if key in ("bom_id", "bom_ids"):
                    values = value if isinstance(value, list) else [value]
                    for bom_id in values:
                        self.require(bom_id in self.bom_ids,
                                     f"{document}:{location}/{key}: unknown BOM ID {bom_id}")
                pointer_key = key.replace("~", "~0").replace("/", "~1")
                self.json_links(document, value, queue, location + "/" + pointer_key)
            # Current file snapshots and primary archives have explicit path/hash pairs.
            for path_key, hash_key in (("path", "sha256"), ("file", "sha256"), ("project", "sha256"), ("archive", "sha256"), ("archive", "archive_sha256")):
                path = data.get(path_key)
                expected = data.get(hash_key)
                if isinstance(path, str) and ROOT_PATH.match(path) and expected:
                    self.hash_file(path, expected, document, location)
                    if Path(path).suffix.lower() in (".zip", ".3mf"):
                        self.zip_crc(path)
        elif isinstance(data, list):
            for index, item in enumerate(data):
                self.json_links(document, item, queue, location + f"/{index}")
        elif isinstance(data, str) and ROOT_PATH.match(data) and Path(data).suffix.lower() in LOCAL_EXTENSIONS:
            # Register paths are repository-relative. External source-repository profiles
            # such as resources/profiles/... are deliberately not local dependencies.
            relative = self.resolve_link(document, data, base="root")
            if relative and Path(relative).suffix.lower() in (".json", ".md", ".html") and "/sources/" not in relative and not relative.startswith("design/vendor/"):
                queue.append(relative)

    def document_links(self, relative, queue):
        if relative.startswith("design/drive-stack-redesign-2026-10-18/"):
            self.drive_stack_evidence()
            return
        try:
            content = (self.root / relative).read_text(encoding="utf-8-sig")
        except OSError as error:
            self.errors.append(f"{relative}: {error}")
            return
        self.counts["docs"] += 1
        targets = re.findall(r"\]\((<[^>]+>|[^)\n]+)\)", content)
        parser = HTMLLinks()
        parser.feed(content)
        targets.extend(parser.links)
        # Knowledge source metadata uses repository-relative archives in YAML.
        targets.extend(re.findall(r'^\s*(?:resource|archive|evidence):\s*"(\.{1,2}/[^"\n]+)"', content, re.M))
        for target in targets:
            # A Markdown optional link title is not part of the file path.
            target = re.sub(r'\s+"[^"]*"$', "", target)
            linked = self.resolve_link(relative, target)
            if linked and Path(linked).suffix.lower() in (".json", ".md", ".html") and "/sources/" not in linked and not linked.startswith("design/vendor/"):
                queue.append(linked)
        for match in re.finditer(r'^\s*archive:\s*"([^"\n]+)"\s*\n\s*archive_sha256:\s*"([a-f0-9]{64})"', content, re.M):
            path = ((self.root / relative).parent / match[1]).resolve()
            self.hash_file(self.relative(path), match[2])
        if relative.startswith("knowledge/components/") and relative.endswith(".md") and not relative.endswith("index.md"):
            self.require(re.search(r'^received_measurements:\s*null$',content,re.M) is not None, f"{relative}: received-measurement gate changed")
            self.require(re.search(r'^physical_fit_results:\s*null$',content,re.M) is not None, f"{relative}: physical-fit gate changed")

    def planning_exclusions(self, proof):
        """Require declared HOLD exclusions; a service scope cannot hide physical parts."""
        identifiers = proof.get("excluded_planning_occurrence_ids", [])
        self.require(isinstance(identifiers, list) and len(identifiers) == 5
                     and set(identifiers) == PLANNING_OCCURRENCE_IDS,
                     "Native service/static scope must explicitly exclude the five HOLD planning reservations")
        structure = self.model.get("assembly", {}).get("component_structure", {})
        definitions = {item["id"]: item for item in structure.get("definitions", [])}
        occurrences = {item["id"]: item for item in structure.get("occurrences", [])}
        self.require(all(identifier in occurrences and occurrences[identifier]["name"].startswith("HOLD ")
                         and definitions[occurrences[identifier]["component_id"]]["name"].startswith("HOLD ")
                         for identifier in identifiers), "A physical component was classified as a planning exclusion")
        return set(identifiers)

    def fixture_transfer(self):
        """Validate the single reviewed fixture-only transfer before reusing donors."""
        proof = self.load_json(TRANSFER_PATH)
        if not proof:
            return None, None
        try:
            if REVISION == "S31":
                chain = self.hood_transfer()
                if chain is None:
                    return None, None
                prior = chain["S29"]
            else:
                prior = validate_transfer(proof, self.model, MODEL_SHA)
            for row in proof["retained_native_donors"].values():
                self.hash_file(row["path"], row["sha256"])
            return proof, prior
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
            self.errors.append(f"Fixture-only source transfer: {error}")
            return None, None

    def hood_transfer(self):
        """The sole S31 source chain; raw earlier query sources stay earlier."""
        if self.hood_chain is not None:
            return self.hood_chain
        proof = self.load_json(hood.TRANSFER_PATH)
        fixture = self.load_json(TRANSFER_PATH)
        if proof is None or fixture is None:
            return None
        try:
            chain = hood.validate_transfer(proof, self.model, MODEL_SHA, fixture)
            hood.verify_donor_files(self.root, proof, fixture)
            self.hood_chain = chain
            return chain
        except (KeyError, TypeError, ValueError, AttributeError, IndexError, OSError) as error:
            self.errors.append(f"Single-hood source transfer: {error}")
            return None

    def native_source_binding(self, proof, path, feature_field="features",
                              error_field="feature_errors", view_field="native_named_views"):
        """Current source, or an exact allowlisted S29 donor through the fixture proof."""
        if REVISION == "S31":
            retained = set(hood.S30_DONORS) | set(FIXTURE_DONOR_PATHS)
            if path in retained:
                if self.hood_transfer() is None:
                    return False
                try:
                    source = hood.validate_donor(self.load_json(hood.TRANSFER_PATH), proof, path,
                                                 self.load_json(TRANSFER_PATH))
                    expected_sha = hood.SOURCE_SHA if source == "S30" else FIXTURE_DONOR_SHA
                    expected_features = hood.SOURCE_FEATURES if source == "S30" else FIXTURE_DONOR_FEATURES
                    return (proof.get("source_sha256") == expected_sha
                            and proof.get("revision") == source
                            and proof.get(feature_field) == expected_features
                            and proof.get(error_field) == 0 and proof.get(view_field) == 37)
                except (KeyError, TypeError, ValueError, AttributeError) as error:
                    self.errors.append(f"{path}: retained hood-transfer donor rejected: {error}")
                    return False
        if REVISION != "S30" and proof.get("source_sha256") == MODEL_SHA:
            return (proof.get("revision") == REVISION and proof.get(feature_field) == FEATURE_COUNT
                    and proof.get(error_field) == 0 and proof.get(view_field) == VIEW_COUNT)
        if not (REVISION == "S30" and proof.get("source_sha256") == FIXTURE_DONOR_SHA
                and proof.get("revision") == "S29" and proof.get(feature_field) == FIXTURE_DONOR_FEATURES
                and proof.get(error_field) == 0 and proof.get(view_field) == VIEW_COUNT):
            return False
        transfer, _ = self.fixture_transfer()
        if transfer is None:
            return False
        try:
            validate_donor(transfer, proof, path)
            return True
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            self.errors.append(f"{path}: retained fixture-transfer donor rejected: {error}")
            return False

    def cradle_evidence(self, proof):
        """Recompute interval claims and their retained-model scope without CAD."""
        finite_number = lambda value: type(value) in (int, float) and math.isfinite(value)
        identifier = lambda value: type(value) is int and value > 0
        self.require(self.native_source_binding(proof, f"{REFIT}/cradle-service-clearance.json"),
                     "Cradle interval evidence differs from canonical CAD")
        try:
            fixed = proof.get("stationary_occurrence_ids", [])
            active_ids = proof.get("native_active_body_ids", [])
            removed = {265}
            moving = {283, 285}
            excluded = self.planning_exclusions(proof)
            if not self.require(isinstance(fixed, list) and bool(fixed) and
                                all(identifier(item) for item in fixed) and len(fixed) == len(set(fixed)),
                                "Cradle stationary scope is empty, invalid or duplicated"):
                return
            if not self.require(isinstance(active_ids, list) and bool(active_ids) and
                                all(identifier(item) for item in active_ids) and
                                len(active_ids) == len(set(active_ids)) and
                                proof.get("native_active_body_count") == len(active_ids),
                                "Cradle native active-body register is missing or inconsistent"):
                return
            self.require(proof.get("all_retained_active_occurrences_checked") is True and
                         proof.get("cassette_and_board_occurrences_retained") is True,
                         "Cradle certificate does not cover retained native occurrences")
            self.require(proof.get("moving_occurrence_ids") == [283, 285] and
                         proof.get("removed_occurrence_ids") == sorted(removed),
                         "Cradle moving or removed occurrence scope changed")
            structure = self.model["assembly"]["component_structure"]
            definitions = {item["id"]: item for item in structure["definitions"]}
            occurrences = {item["id"]: item for item in structure["occurrences"]}
            active = set(active_ids)
            expected = {oid for oid, occurrence in occurrences.items()
                        if oid not in moving | removed | excluded and
                        active.intersection(definitions[occurrence["component_id"]]["body_ids"])}
            self.require(len(expected) == 68 and set(fixed) == expected and {269, 272, 273, 281} <= set(fixed),
                         "Cradle stationary scope differs from the 68 retained native occurrences, including cassette and boards")
            records = proof.get("stationary_geometry", [])
            self.require(isinstance(records, list) and len(records) == len(fixed) and
                         {item["occurrence_id"] for item in records} == set(fixed) and
                         all(item["body_ids"] == definitions[occurrences[item["occurrence_id"]]["component_id"]]["body_ids"]
                             for item in records), "Cradle stationary body definitions differ from canonical CAD")
            co_moving = proof.get("co_moving_installed_check", [])
            if not self.require(proof.get("co_moving_relative_transform_unchanged") is True and
                         isinstance(co_moving, list) and len(co_moving) == 1 and
                         isinstance(co_moving[0], dict) and
                         {co_moving[0].get("occurrence_a"), co_moving[0].get("occurrence_b")} == moving and
                         co_moving[0].get("interfering") is False and
                         finite_number(co_moving[0].get("overlap_volume_mm3")) and co_moving[0]["overlap_volume_mm3"] == 0 and
                         finite_number(co_moving[0].get("minimum_clearance_mm")) and co_moving[0]["minimum_clearance_mm"] >= 0,
                         "Cradle and pack installed relationship is missing, interfering or changed"):
                return
            for pair in co_moving:
                for side in ("a", "b"):
                    oid, bid = pair.get(f"occurrence_{side}"), pair.get(f"body_{side}")
                    self.require(oid in moving and bid in active and
                                 bid in definitions[occurrences[oid]["component_id"]]["body_ids"],
                                 "Co-moving native pair body differs from its canonical occurrence")
            margin = proof.get("numeric_margin_mm")
            if not self.require(finite_number(margin) and margin >= .01,
                                "Cradle numeric margin must be finite and at least 0.01 mm"):
                return
            samples = {}
            for sample in proof.get("samples", []):
                offset, obstacle = sample["z_mm"], sample["stationary_occurrence_id"]
                if not self.require(finite_number(offset) and 0 <= offset <= 140 and
                                    identifier(obstacle) and obstacle in fixed and sample.get("exact") is True,
                                    "Cradle sample has an invalid pose, obstacle or native exact flag"):
                    continue
                key = (offset, obstacle)
                if not self.require(key not in samples, "Cradle native sample keys are duplicated"):
                    continue
                pairs = sample["pairs"]
                if not self.require(isinstance(pairs, list) and all(isinstance(pair, dict) for pair in pairs),
                                    "Cradle native sample pairs are malformed"):
                    continue
                for pair in pairs:
                    for side in ("a", "b"):
                        oid, bid = pair.get(f"occurrence_{side}"), pair.get(f"body_{side}")
                        self.require(identifier(oid) and oid in moving | {obstacle} and identifier(bid) and
                                     bid in active and bid in definitions[occurrences[oid]["component_id"]]["body_ids"],
                                     "Cradle native pair body differs from its canonical occurrence")
                samples[key] = pairs
            certified, unresolved = [], []
            intervals = proof.get("intervals", [])
            for interval in intervals:
                low, high = interval["range_z_mm"]
                midpoint = interval["midpoint_z_mm"]
                obstacle = interval["stationary_occurrence_id"]
                if not self.require(all(finite_number(value) for value in (low, high, midpoint)) and
                                    0 <= low < high <= 140 and midpoint == (low + high) / 2 and
                                    identifier(obstacle) and obstacle in fixed,
                                    "Invalid cradle interval range, midpoint or obstacle"):
                    continue
                passed, reason, bound = qualify_interval(low, high, samples.get((midpoint, obstacle), []),
                                                         margin, (obstacle,))
                self.require(type(interval.get("certified")) is bool and passed == interval["certified"] and
                             reason == interval["reason"], "Cradle interval claim differs from native pair evidence")
                recorded = interval.get("positive_clearance_lower_bound_mm")
                self.require((bound is None and recorded is None) or
                             (bound is not None and finite_number(recorded) and
                              math.isclose(bound, recorded, rel_tol=0, abs_tol=1e-10)),
                             "Cradle clearance bound differs")
                (certified if passed else unresolved).append([low, high])
            self.require(complement(unresolved) == proof.get("certified_ranges_z_mm") and
                         joined(unresolved) == proof.get("unresolved_ranges_z_mm") and
                         joined(certified + unresolved) == [[0, 140]], "Cradle interval coverage differs")
            for obstacle in fixed:
                ranges = [item["range_z_mm"] for item in intervals
                          if item["stationary_occurrence_id"] == obstacle]
                self.require(joined(ranges) == [[0, 140]], "Cradle evidence omits part of an obstacle path")
                ordered = sorted(ranges)
                self.require(bool(ordered) and ordered[0][0] == 0 and ordered[-1][1] == 140 and
                             all(left[1] == right[0] for left, right in zip(ordered, ordered[1:])),
                             "Cradle terminal intervals overlap or do not partition an obstacle path")
            self.require(bool(certified) and proof.get("initial_contact_release_qualified") is False and
                         proof.get("physical_fit") is False and proof.get("complete_chassis_or_harness_qualified") is False and
                         proof.get("canonical_saved_file_unchanged") is True and proof.get("native_trial_poses_restored") is True,
                         "Cradle service, restored-pose or physical-fit scope changed")
        except (KeyError, TypeError, ValueError) as error:
            self.errors.append(f"Cradle certificate unavailable: {error}")

    def record_index(self, records, label):
        """Validate a named register before using IDs as cross references."""
        if not self.require(isinstance(records, list) and bool(records), f"{label}: missing records"):
            return {}
        result = {}
        for record in records:
            if not self.require(isinstance(record, dict) and isinstance(record.get("id"), str) and
                                re.fullmatch(r"[A-Z][A-Z0-9_]*", record["id"]),
                                f"{label}: invalid record ID"):
                continue
            identifier = record["id"]
            self.require(identifier not in result, f"{label}: duplicate ID {identifier}")
            result[identifier] = record
        return result

    def native_geometry_evidence(self, evidence, proof):
        """Check current native static-layout and closed-solid evidence, not service paths."""
        finite_number = lambda value: type(value) in (int, float) and math.isfinite(value)
        try:
            self.require(evidence.get("revision") == REVISION and evidence.get("source_sha256") == MODEL_SHA and
                         evidence.get("features") == FEATURE_COUNT and evidence.get("feature_errors") == 0 and
                         evidence.get("native_named_views") == VIEW_COUNT,
                         "Current native geometry evidence differs from canonical CAD")
            for field in ("full_equipment_envelopes_qualified", "whole_chassis_fit_released", "physical_print",
                          "physical_test_performed", "physical_shaft_cut", "powered_release", "strength_optimized"):
                if field in evidence:
                    self.require(evidence[field] is False, f"Current native geometry evidence: {field} gate changed")
            checks = evidence.get("checks", evidence)
            solids = checks["current_native_closed_solids"]
            if REVISION == "S31":
                transfer, _ = self.fixture_transfer()
                donor_path = f"{REFIT}/native-static-layout-S29-donor.json"
                donor = self.load_json(donor_path)
                fresh_path = f"{REFIT}/single-hood-validation.json"
                fresh = self.load_json(fresh_path)
                if transfer is None or donor is None or fresh is None:
                    return
                validate_donor(transfer, donor, donor_path)
                layout = checks["current_cassette_layout"]
                refs = (("fixture_transfer", TRANSFER_PATH),
                        ("hood_transfer", hood.TRANSFER_PATH),
                        ("fresh_hood_evidence", fresh_path))
                for field, path in refs:
                    binding = layout.get(field, {})
                    self.require(binding.get("path") == path,
                                 f"S31 static layout lacks {field} binding")
                    self.hash_file(path, binding.get("sha256"))
                expected_layout = hood.compose_cassette_layout(
                    donor["checks"]["current_cassette_layout"], fresh,
                    layout.get("fixture_transfer"), layout.get("hood_transfer"),
                    layout.get("fresh_hood_evidence"))
                self.require(layout == expected_layout,
                             "S31 static layout differs from retained nonhood pairs and fresh hood pairs")
            if REVISION == "S30":
                transfer, _ = self.fixture_transfer()
                donor_path = f"{REFIT}/native-static-layout-S29-donor.json"
                donor = self.load_json(donor_path)
                self.require(transfer is not None and donor is not None,
                             "S30 static layout lacks a bound retained S29 donor")
                if transfer is None or donor is None:
                    return
                validate_donor(transfer, donor, donor_path)
                layout = deepcopy(checks["current_cassette_layout"])
                query_source = layout.pop("native_query_source_sha256", None)
                provenance = layout.pop("query_provenance", None)
                exact_current = layout.pop("current_minima_exact", None)
                binding = layout.pop("fixture_transfer", {})
                self.require(query_source == FIXTURE_DONOR_SHA
                             and provenance == "retained_S29_fixture_subset_lower_bounds"
                             and exact_current is False
                             and binding.get("path") == TRANSFER_PATH,
                             "S30 static layout relabels retained query provenance or minima")
                self.hash_file(TRANSFER_PATH, binding.get("sha256"))
                self.require(layout == donor["checks"]["current_cassette_layout"]
                             and solids == donor["checks"]["current_native_closed_solids"],
                             "S30 static layout/closed-solid donor content differs")
            expected_solids = {"32", "461", "505", "664"} if REVISION == "S31" else {"32", "505", "664"}
            self.require(set(solids) == expected_solids and
                         all(type(item.get("manifold_solid_brep_count")) is int and item["manifold_solid_brep_count"] == 1 and
                             type(item.get("closed_shell_count")) is int and item["closed_shell_count"] == 1 and
                             item.get("native_operation") == "solid_export_step" and
                             type(item.get("bytes")) is int and item["bytes"] > 0 for item in solids.values()),
                         "Every current checked frame, cassette, cradle and hood must have one native STEP solid/closed shell")
            layout = checks["current_cassette_layout"]
            moving = {269, 272, 273, 281}
            excluded = self.planning_exclusions(layout)
            active = set(proof["native_active_body_ids"])
            if REVISION == "S31":
                active.remove(591)
            structure = self.model["assembly"]["component_structure"]
            definitions = {item["id"]: item for item in structure["definitions"]}
            occurrences = {item["id"]: item for item in structure["occurrences"]}
            expected = {oid for oid, occurrence in occurrences.items() if oid not in moving | excluded and
                        active.intersection(definitions[occurrence["component_id"]]["body_ids"])}
            stationary = layout["stationary_occurrence_ids"]
            expected_count = 66 if REVISION == "S31" else 67
            self.require(layout.get("moving_occurrence_ids") == sorted(moving) and len(expected) == expected_count and
                         isinstance(stationary, list) and all(type(oid) is int and oid > 0 for oid in stationary) and
                         len(stationary) == len(set(stationary)) and set(stationary) == expected,
                         "Cassette static layout differs from the four moving and 67 retained native occurrences")
            samples = layout["samples"]
            self.require(len(samples) == len(expected) and {item["stationary_occurrence_id"] for item in samples} == expected,
                         "Cassette static layout samples omit or duplicate an obstacle")
            pair_count = 0
            for sample in samples:
                obstacle, pairs = sample["stationary_occurrence_id"], sample["pairs"]
                keys = [frozenset((pair["occurrence_a"], pair["occurrence_b"])) for pair in pairs]
                self.require(sample.get("exact") is True and len(pairs) == len(moving) and
                             set(keys) == {frozenset((oid, obstacle)) for oid in moving},
                             "Cassette static layout pair coverage is incomplete, duplicated or inexact")
                for pair in pairs:
                    for side in ("a", "b"):
                        oid, bid = pair.get(f"occurrence_{side}"), pair.get(f"body_{side}")
                        self.require(type(oid) is int and oid in moving | {obstacle} and
                                     type(bid) is int and bid in active and
                                     bid in definitions[occurrences[oid]["component_id"]]["body_ids"],
                                     "Cassette static native pair body differs from its canonical occurrence")
                    self.require(pair.get("interfering") is False and
                                 finite_number(pair.get("overlap_volume_mm3")) and pair["overlap_volume_mm3"] == 0 and
                                 finite_number(pair.get("minimum_clearance_mm")) and pair["minimum_clearance_mm"] >= 0,
                                 "Cassette static layout has native interference or invalid distance/volume")
                pair_count += len(pairs)
            self.require(pair_count == expected_count * len(moving) and layout.get("exact_pair_count") == pair_count and
                         type(layout.get("interference_count")) is int and layout["interference_count"] == 0,
                         "Cassette static layout aggregate counts differ from native pairs")
            self.counts["cassette_static_pairs"] = pair_count
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            self.errors.append(f"Current native geometry evidence unavailable: {error}")

    def single_hood_evidence(self, summary):
        """Fresh S31 closure plus explicit current scopes of immutable donors."""
        try:
            if self.hood_transfer() is None:
                return
            path = f"{REFIT}/single-hood-validation.json"
            evidence = self.load_json(path)
            cradle = self.load_json(f"{REFIT}/cradle-service-clearance.json")
            hood.validate_closed_hood_evidence(evidence, self.model, MODEL_SHA,
                                               cradle["native_active_body_ids"])
            removal = hood.validate_removal_evidence(evidence, self.model)
            checks = summary["checks"]
            reference = checks["single_hood"]
            self.require(reference.get("evidence") == path, "S31 closure evidence index differs")
            self.hash_file(path, reference.get("evidence_sha256"))
            self.require(reference.get("closed_native_pair_count") == evidence["closed_hood"]["native_exact_pair_count"]
                         and reference.get("closed_no_native_volumetric_interference") is True
                         and reference.get("removal_bounds") == removal
                         and reference.get("removal_segments") == evidence["segments"]
                         and reference.get("continuous_complete_removal_qualified") is removal["continuous_complete_removal_qualified"]
                         and reference.get("physical_seal_qualified") is False
                         and reference.get("loaded_strength_qualified") is False
                         and reference.get("physical_fit") is False,
                         "S31 closure index qualification or pair count differs")
            image_path = f"{REFIT}/single-hood-native-images.json"
            images = self.load_json(image_path)
            image_ref = checks["saved_views"]["current_single_hood_images"]
            self.require(image_ref.get("path") == image_path
                         and checks["saved_views"].get("current_native_UI_recalls_passed") == 3,
                         "S31 current native image index or view count differs")
            self.hash_file(image_path, image_ref.get("sha256"))
            self.require(images.get("source_sha256") == MODEL_SHA and images.get("revision") == "S31"
                         and images.get("features") == FEATURE_COUNT and images.get("feature_errors") == 0
                         and images.get("native_named_views") == VIEW_COUNT
                         and len(images["captures"]) == 3
                         and [row["named_view"] for row in images["captures"]] == [row["name"] for row in self.model["views"][-3:]],
                         "S31 current native capture source or appended views differ")
            for image in images["captures"]:
                self.hash_file(image["path"], image.get("sha256"))
                self.require(image.get("operation") == "cad_interface/capture" and image.get("source") == "bevy_window"
                             and image["receipt"].get("status") == "applied"
                             and image["receipt"]["value"].get("source") == "bevy_window"
                             and image.get("native_history_features") == FEATURE_COUNT
                             and image.get("replay_errors") == 0 and image.get("visual_qa_passed") is True,
                             "S31 current image native receipt or replay differs")
            service = self.load_json(f"{REFIT}/service-access-validation.json")
            by_id = {row["id"]: row for row in service["paths"]}
            cassette = self.load_json(f"{REFIT}/cassette-service-validation.json")["paths"][0]
            transferred = [(checks["cassette_service"], cassette),
                           (checks["cradle_service"], cradle)]
            guard_refs = checks["guard_service"]["paths"]
            transferred += list(zip(guard_refs, [by_id["P09_left_guard"], by_id["P09_right_guard"]]))
            self.require(len(guard_refs) == 2, "S31 guard transfer omits a side")
            for current, donor in transferred:
                moving = donor.get("moving_occurrence_ids", [donor.get("moving_occurrence_id")])
                mapping = hood.open_hood_scope(moving, donor["removed_occurrence_ids"], donor["stationary_occurrence_ids"])
                self.require(current.get("current_scope_transfer") == mapping
                             and current.get("stationary_occurrence_count") == len(mapping["stationary_occurrence_ids"])
                             and current.get("removed_occurrence_ids") == mapping["removed_occurrence_ids"],
                             "S31 compiled service scope differs from single-hood removal mapping")
            packing = hood.packing_hood_interface(evidence, self.model)
            self.require(checks["connected_packing"].get("fresh_hood_interface") == packing
                         and checks["connected_packing"].get("changed_hood_packing_clearance_qualified")
                             is packing["changed_hood_packing_clearance_qualified"],
                         "Changed hood packing interface differs from fresh HOLD queries")
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
            self.errors.append(f"Fresh single-hood evidence: {error}")

    def service_binding(self, evidence, label, source_path):
        active = (self.documents.get(f"{REFIT}/cradle-service-clearance.json") or {}).get("native_active_body_ids", [])
        self.require(self.native_source_binding(evidence, source_path) and
                     evidence.get("native_active_body_ids") == active and evidence.get("native_active_body_count") == len(active),
                     f"{label}: source/replay/active-body binding differs")
        self.require(evidence.get("canonical_saved_file_unchanged") is True and evidence.get("shared_desktop_modified") is False and
                     evidence.get("physical_fit") is False, f"{label}: canonical, desktop or physical-fit scope changed")
        return set(active)

    def service_pairs(self, pairs, moving, obstacle, active, label):
        """Validate a complete exact moving-group/obstacle pair set."""
        structure = self.model["assembly"]["component_structure"]
        definitions = {item["id"]: item for item in structure["definitions"]}
        occurrences = {item["id"]: item for item in structure["occurrences"]}
        keys = [frozenset((pair["occurrence_a"], pair["occurrence_b"])) for pair in pairs]
        self.require(len(pairs) == len(moving) and set(keys) == {frozenset((oid, obstacle)) for oid in moving},
                     f"{label}: native pair coverage differs")
        distances, collision = [], False
        for pair in pairs:
            for side in ("a", "b"):
                oid, bid = pair[f"occurrence_{side}"], pair[f"body_{side}"]
                self.require(type(oid) is int and oid in moving | {obstacle} and type(bid) is int and bid in active and
                             bid in definitions[occurrences[oid]["component_id"]]["body_ids"], f"{label}: native pair body differs")
            distance, volume = pair["minimum_clearance_mm"], pair["overlap_volume_mm3"]
            self.require(type(distance) in (int, float) and math.isfinite(distance) and distance >= 0 and
                         type(volume) in (int, float) and math.isfinite(volume) and volume >= 0 and
                         type(pair.get("interfering")) is bool, f"{label}: invalid native separation")
            distances.append(distance)
            collision |= pair["interfering"] or volume > 0
        return min(distances), collision

    def service_paths(self, evidence, requested):
        """Validate waypoint and optional interval evidence without requiring a path to pass."""
        from cassette_service_derivation import RECORD_KIND
        if evidence.get("record_kind") == RECORD_KIND:
            self.composed_cassette_service(evidence, requested)
            return
        from validate_service_access import PATHS, translation, moving_ids
        label = "Service path evidence"
        try:
            path = f"{REFIT}/cassette-service-validation.json" if requested == ["P08_cassette"] else f"{REFIT}/service-access-validation.json"
            active = self.service_binding(evidence, label, path)
            excluded = self.planning_exclusions(evidence)
            self.require(evidence.get("all_completed_trial_poses_restored") is True and
                         evidence.get("complete_service_or_harness_qualified") is False and
                         type(evidence.get("inspection_complete")) is bool, f"{label}: restoration/qualification scope changed")
            noninstalled = evidence["noninstalled_occurrence_ids"]
            self.require(isinstance(noninstalled, list) and len(noninstalled) == len(set(noninstalled)) and
                         set(noninstalled) <= {179}, f"{label}: an installed part was excluded as a profile alternative")
            specs = {spec["id"]: spec for spec in PATHS}
            paths = evidence["paths"]
            path_ids = [path["id"] for path in paths]
            self.require(evidence.get("requested_paths") == requested and len(path_ids) == len(set(path_ids)) and
                         set(path_ids) <= set(requested) and
                         (not evidence["inspection_complete"] or set(path_ids) == set(requested)),
                         f"{label}: completed/requested path scope differs")
            structure = self.model["assembly"]["component_structure"]
            definitions = {item["id"]: item for item in structure["definitions"]}
            occurrences = {item["id"]: item for item in structure["occurrences"]}
            for path in paths:
                identifier, spec = path["id"], specs[path["id"]]
                moving, removed = set(moving_ids(spec)), set(spec["removed"])
                fixed = {oid for oid, occurrence in occurrences.items() if oid not in moving | removed | set(noninstalled) | excluded and
                         active.intersection(definitions[occurrence["component_id"]]["body_ids"])}
                actual_moving = path.get("moving_occurrence_ids", [path.get("moving_occurrence_id")])
                self.require(actual_moving == list(moving_ids(spec)) and
                             path.get("removed_occurrence_ids") == list(spec["removed"]) and
                             len(path["stationary_occurrence_ids"]) == len(fixed) and set(path["stationary_occurrence_ids"]) == fixed,
                             f"{label}/{identifier}: moving/removed/stationary scope differs")
                records = path["stationary_geometry"]
                self.require(len(records) == len(fixed) and {record["occurrence_id"] for record in records} == fixed and
                             all(record["body_ids"] == definitions[occurrences[record["occurrence_id"]]["component_id"]]["body_ids"] for record in records),
                             f"{label}/{identifier}: stationary body definitions differ")
                boards = {269, 272, 273, 281}
                self.require(set(path["cassette_and_board_occurrences_retained"]) == boards & fixed and
                             set(path.get("cassette_and_board_occurrences_moving", [])) == boards & moving and
                             path.get("native_trial_pose_restored") is True and path.get("initial_seat_release_qualified") is False and
                             path.get("co_moving_relative_transforms_unchanged", len(moving) == 1) is True and
                             path.get("internal_co_moving_pairs_excluded", False) is (len(moving) > 1) and
                             path.get("real_fasteners_tools_latches_plugs_harness_or_handling_qualified") is False,
                             f"{label}/{identifier}: board, pose or handling scope changed")
                segments = {segment["id"]: segment for segment in spec["segments"]}
                margin = path["numeric_margin_mm"]
                self.require(type(margin) in (int, float) and math.isfinite(margin) and margin >= .01,
                             f"{label}/{identifier}: invalid numeric margin")
                samples, separation = {}, {}
                for sample in path["samples"]:
                    offset, obstacle = sample["translation_mm"], sample["stationary_occurrence_id"]
                    self.require(isinstance(offset, list) and len(offset) == 3 and
                                 all(type(value) in (int, float) and math.isfinite(value) for value in offset) and
                                 obstacle in fixed and sample.get("exact") is True and
                                 any(0 <= offset[segment["axis"]] - segment["base"][segment["axis"]] <= segment["length"] and
                                     offset == translation(segment, offset[segment["axis"]] - segment["base"][segment["axis"]])
                                     for segment in segments.values()), f"{label}/{identifier}: sample pose/scope differs")
                    key = (tuple(offset), obstacle)
                    self.require(key not in samples, f"{label}/{identifier}: duplicate native sample")
                    pairs = sample.get("pairs", [sample.get("pair")])
                    separation[key] = self.service_pairs(pairs, moving, obstacle, active, label + "/" + identifier)
                    samples[key] = pairs
                waypoint_keys, scan = set(), []
                for waypoint in path["waypoints"]:
                    segment, position = segments[waypoint["segment"]], waypoint["position_mm"]
                    offset = tuple(translation(segment, position))
                    self.require(0 <= position <= segment["length"] and waypoint["translation_mm"] == list(offset),
                                 f"{label}/{identifier}: waypoint translation differs")
                    values = [separation[(offset, obstacle)] for obstacle in fixed]
                    clear = not any(value[1] for value in values)
                    self.require(waypoint.get("all_retained_stationary_occurrences_checked") is True and
                                 waypoint.get("exact_pair_count") == len(fixed) * len(moving) and
                                 waypoint.get("no_volumetric_interference") is clear and
                                 math.isclose(waypoint["minimum_clearance_mm"], min(value[0] for value in values), rel_tol=0, abs_tol=1e-10),
                                 f"{label}/{identifier}: waypoint claim differs from native pairs")
                    waypoint_keys.update((offset, obstacle) for obstacle in fixed)
                    scan.append((waypoint["segment"], position))
                expected_scan = [(segment["id"], position) for phase in ("scouts", "waypoints")
                                 for segment in spec["segments"] for position in segment[phase]]
                complete = scan == expected_scan
                all_clear = all(waypoint["no_volumetric_interference"] for waypoint in path["waypoints"])
                self.require(scan == expected_scan[:len(scan)] and
                             path.get("all_requested_waypoints_completed") is complete and
                             path.get("scout_and_waypoint_scan_passed") is (complete and all_clear) and
                             path.get("no_native_volumetric_interference_at_completed_waypoints") is all_clear,
                             f"{label}/{identifier}: waypoint completion scope differs")
                expected_collisions = [(offset, obstacle, pair) for (offset, obstacle), pairs in samples.items()
                                       for pair in pairs if pair["interfering"] or pair["overlap_volume_mm3"] > 0]
                collisions = path["collisions"]
                self.require(len(collisions) == len(expected_collisions) and
                             all(record.get("exact") is True and (tuple(record["translation_mm"]), record["stationary_occurrence_id"], record["pair"]) in expected_collisions
                                 for record in collisions), f"{label}/{identifier}: collision register differs from samples")
                for interval in path["intervals"]:
                    segment, obstacle = segments[interval["segment"]], interval["stationary_occurrence_id"]
                    low, high = interval["interval_mm"]
                    midpoint = interval["midpoint_mm"]
                    self.require(obstacle in fixed and 0 <= low < high <= segment["length"] and midpoint == (low + high) / 2,
                                 f"{label}/{identifier}: interval pose/range differs")
                    key = (tuple(translation(segment, midpoint)), obstacle)
                    value = separation.get(key)
                    bound = value[0] - margin - (high - low) / 2 if value else None
                    reason = "query_budget_exhausted" if value is None else "native_interference" if value[1] else "positive_translation_bound" if bound > 0 else "insufficient_bound"
                    recorded = interval["positive_clearance_lower_bound_mm"]
                    self.require(interval.get("certified") is (reason == "positive_translation_bound") and interval.get("reason") == reason and
                                 ((bound is None and recorded is None) or (bound is not None and math.isclose(bound, recorded, rel_tol=0, abs_tol=1e-10))),
                                 f"{label}/{identifier}: interval claim differs from native pairs")
                self.require({segment["id"] for segment in path["segments"]} == set(segments) and len(path["segments"]) == len(segments),
                             f"{label}/{identifier}: segment register differs")
                for result in path["segments"]:
                    segment = segments[result["id"]]
                    intervals = [item for item in path["intervals"] if item["segment"] == segment["id"]]
                    considered = {item["stationary_occurrence_id"] for item in intervals}
                    for obstacle in considered:
                        ranges = sorted(item["interval_mm"] for item in intervals if item["stationary_occurrence_id"] == obstacle)
                        self.require(ranges[0][0] == 0 and ranges[-1][1] == segment["length"] and
                                     all(left[1] == right[0] for left, right in zip(ranges, ranges[1:])), f"{label}/{identifier}: interval partition differs")
                    unresolved = joined([item["interval_mm"] for item in intervals if not item["certified"]]) if considered == fixed else [[0, segment["length"]]]
                    certified = complement(unresolved, 0, segment["length"])
                    self.require(result.get("axis") == "XYZ"[segment["axis"]] and result.get("base_translation_mm") == segment["base"] and
                                 result.get("interval_mm") == [0, segment["length"]] and result.get("certified_ranges_mm") == certified and
                                 result.get("unresolved_ranges_mm") == unresolved and
                                 result.get("all_retained_stationary_occurrences_considered") is (considered == fixed),
                                 f"{label}/{identifier}: segment certificate differs from covered intervals")
                count, charged = len(samples) * len(moving), (len(samples) - len(waypoint_keys)) * len(moving)
                self.require(path.get("native_exact_query_count") == count and
                             path.get("native_exact_moving_stationary_pair_count", count if len(moving) == 1 else None) == count and
                             path.get("cached_translation_obstacle_sample_count", len(samples) if len(moving) == 1 else None) == len(samples) and path.get("interval_query_count") == charged and
                             type(path.get("interval_query_budget")) is int and 0 <= charged <= path["interval_query_budget"],
                             f"{label}/{identifier}: query counts or budget differ")
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
            self.errors.append(f"{label}: invalid evidence: {error}")

    def composed_cassette_service(self, evidence, requested):
        """Keep this declared subset proof separate from every exact-query path."""
        from cassette_service_derivation import validate, MOVING
        label = "Composed cassette service evidence"
        try:
            active = self.service_binding(evidence, label, f"{REFIT}/cassette-service-validation.json")
            excluded = self.planning_exclusions(evidence)
            self.require(requested == ["P08_cassette"]
                         and evidence.get("requested_paths") == requested
                         and evidence.get("inspection_complete") is True
                         and evidence.get("noninstalled_occurrence_ids") == [179]
                         and evidence.get("all_completed_trial_poses_restored") is True
                         and len(evidence["paths"]) == 1,
                         f"{label}: requested scope or restoration differs")
            structure = self.model["assembly"]["component_structure"]
            definitions = {row["id"]: row for row in structure["definitions"]}
            occurrences = {row["id"]: row for row in structure["occurrences"]}
            fixed = {oid for oid, row in occurrences.items()
                     if oid not in set(MOVING) | {265, 179} | excluded
                     and active.intersection(definitions[row["component_id"]]["body_ids"])}
            path = evidence["paths"][0]
            self.require(path.get("id") == "P08_cassette"
                         and path.get("moving_occurrence_ids") == list(MOVING)
                         and path.get("removed_occurrence_ids") == [265]
                         and set(path["stationary_occurrence_ids"]) == fixed
                         and len(path["stationary_geometry"]) == len(fixed)
                         and all(row["body_ids"] == definitions[occurrences[row["occurrence_id"]]["component_id"]]["body_ids"]
                                 for row in path["stationary_geometry"]),
                         f"{label}: installed moving/fixed native scope differs")
            self.require(path.get("cassette_and_board_occurrences_moving") == list(MOVING)
                         and path.get("cassette_and_board_occurrences_retained") == []
                         and path.get("native_trial_pose_restored") is True
                         and path.get("internal_co_moving_pairs_excluded") is True
                         and path.get("co_moving_relative_transforms_unchanged") is True
                         and path.get("real_fasteners_tools_latches_plugs_harness_or_handling_qualified") is False,
                         f"{label}: co-moving or physical scope differs")
            expected_refs = {
                "custody": f"{REFIT}/frame-drive-final-source-transfer.json",
                "equality": f"{REFIT}/cassette-geometry-equivalence.json",
                "guard": f"{REFIT}/cassette-guard-relief-validation.json",
            }
            references = {}
            self.require(set(evidence["reference_bindings"]) == set(expected_refs),
                         f"{label}: derivation reference set differs")
            for key, name in expected_refs.items():
                binding = evidence["reference_bindings"][key]
                self.require(binding["path"] == name, f"{label}: reference path differs")
                self.hash_file(name, binding["sha256"])
                references[key] = self.load_json(name)
            model = self.model
            if evidence.get("source_sha256") != MODEL_SHA:
                transfer, model = self.fixture_transfer()
                self.require(transfer is not None and model is not None,
                             f"{label}: missing strict fixture-only source projection")
                if model is None:
                    return
            result = validate(evidence, model, references)
            self.counts["cassette_covered_waypoint_pairs"] = result["covered_waypoint_pairs"]
            self.counts["cassette_fresh_native_queries"] = result["fresh_native_exact_queries"]
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
            self.errors.append(f"{label}: invalid evidence: {error}")

    def pack_evidence(self, evidence, external, summary):
        """Recompute internal pack bounds and the external/internal rigid-path intersection."""
        label = "Pack-only service evidence"
        try:
            active = self.service_binding(evidence, label, f"{REFIT}/pack-service-validation.json")
            self.require(evidence.get("moving_occurrence_ids") == [285] and evidence.get("stationary_occurrence_ids") == [283] and
                         evidence.get("moving_body_ids") == [689] and evidence.get("stationary_body_ids") == [664] and evidence.get("range_z_mm") == [0, 140] and
                         evidence.get("native_trial_poses_restored") is True and evidence.get("stationary_cradle_pose_unchanged") is True and
                         evidence.get("all_retained_active_occurrences_checked") is False and evidence.get("initial_contact_release_qualified") is False and
                         evidence.get("complete_pack_service_path_qualified") is False and evidence.get("powered_test") is False,
                         f"{label}: internal pair, pose or qualification scope changed")
            margin = evidence["numeric_margin_mm"]
            self.require(type(margin) in (int, float) and math.isfinite(margin) and margin >= .01, f"{label}: invalid numeric margin")
            samples = {}
            for sample in evidence["samples"]:
                offset = sample["z_mm"]
                self.require(type(offset) in (int, float) and math.isfinite(offset) and 0 <= offset <= 140 and
                             offset not in samples and sample.get("exact") is True, f"{label}: invalid or duplicate exact sample")
                samples[offset] = self.service_pairs([sample["pair"]], {285}, 283, active, label)
            self.require(set(evidence["explicit_sample_offsets_z_mm"]) <= samples.keys() and {0, 20, 140} <= samples.keys(),
                         f"{label}: baseline or end samples missing")
            self.require(evidence.get("sampled_interference_offsets_z_mm") == sorted(offset for offset, value in samples.items() if value[1]),
                         f"{label}: sampled collision register differs")
            intervals = evidence["terminal_intervals"]
            for interval in intervals:
                low, high = interval["range_z_mm"]
                midpoint = interval["midpoint_z_mm"]
                self.require(0 <= low < high <= 140 and midpoint == (low + high) / 2, f"{label}: interval range/midpoint differs")
                distance, collision = samples[midpoint]
                bound = distance - margin - (high - low) / 2
                reason = "native_interference" if collision else "positive_translation_bound" if bound > 0 else "insufficient_bound"
                self.require(interval.get("certified") is (reason == "positive_translation_bound") and interval.get("reason") == reason and
                             math.isclose(interval["positive_clearance_lower_bound_mm"], bound, rel_tol=0, abs_tol=1e-10), f"{label}: interval claim differs")
            ordered = sorted(item["range_z_mm"] for item in intervals)
            self.require(bool(ordered) and ordered[0][0] == 0 and ordered[-1][1] == 140 and
                         all(left[1] == right[0] for left, right in zip(ordered, ordered[1:])), f"{label}: terminal interval partition differs")
            certified = joined([item["range_z_mm"] for item in intervals if item["certified"]])
            unresolved = joined([item["range_z_mm"] for item in intervals if not item["certified"]])
            self.require(evidence.get("certified_ranges_z_mm") == certified and evidence.get("unresolved_ranges_z_mm") == unresolved,
                         f"{label}: internal coverage differs")
            combined = joined([[max(left[0], right[0]), min(left[1], right[1])] for left in certified for right in external["certified_ranges_z_mm"]
                               if max(left[0], right[0]) < min(left[1], right[1])])
            composite = evidence["combined_rigid_pack_certificate"]
            binding = composite["external_certificate"]
            path = f"{REFIT}/cradle-service-clearance.json"
            self.hash_file(path, binding["sha256"])
            fixed = set(external["stationary_occurrence_ids"]) | {283}
            self.require(binding.get("path") == path and binding.get("source_sha256") == external.get("source_sha256") and binding.get("moving_pack_occurrence_id") == 285 and
                         set(binding["stationary_occurrence_ids"]) == set(external["stationary_occurrence_ids"]) and binding.get("certified_ranges_z_mm") == external["certified_ranges_z_mm"] and
                         composite.get("moving_occurrence_ids") == [285] and composite.get("removed_occurrence_ids") == [265] and
                         len(composite["stationary_occurrence_ids"]) == 69 and set(composite["stationary_occurrence_ids"]) == fixed and
                         composite.get("range_z_mm") == [0, 140] and composite.get("certified_ranges_z_mm") == combined and
                         composite.get("unresolved_ranges_z_mm") == complement(combined, 0, 140) and
                         composite.get("pack_world_translation_matches_external_pairs") is True and composite.get("stationary_cradle_checked_independently") is True and
                         composite.get("initial_contact_release_qualified") is False and composite.get("complete_pack_service_path_qualified") is False,
                         f"{label}: combined external/internal scope or intersection differs")
            if summary:
                internal_path = f"{REFIT}/pack-service-validation.json"
                self.hash_file(path, summary["external_certificate_sha256"])
                self.hash_file(internal_path, summary["internal_certificate_sha256"])
                summary_fixed = fixed - {279} if REVISION == "S31" else fixed
                if REVISION == "S31":
                    mapping = hood.open_hood_scope([285], [265], sorted(fixed))
                    self.require(summary.get("current_scope_transfer") == mapping,
                                 f"{label}: current single-hood scope mapping differs")
                self.require(summary.get("external_certificate") == path and summary.get("internal_certificate") == internal_path and
                             summary.get("moving_occurrence_ids") == [285] and summary.get("retained_cradle_occurrence_id") == 283 and
                             summary.get("removed_occurrence_ids") == [265] and summary.get("cassette_and_board_occurrences_retained") == [269, 272, 273, 281] and
                             summary.get("external_stationary_occurrence_count") == len(summary_fixed) - 1 and summary.get("combined_retained_stationary_occurrence_count") == len(summary_fixed) and
                             summary.get("internal_exact_sample_count") == len(samples) and summary.get("internal_terminal_interval_count") == len(intervals) and
                             summary.get("internal_certified_ranges_z_mm") == certified and summary.get("certified_ranges_z_mm") == combined and
                             summary.get("unresolved_ranges_z_mm") == complement(combined, 0, 140) and
                             summary.get("initial_contact_release_qualified") is False and summary.get("complete_pack_service_path_qualified") is False and
                             summary.get("actual_straps_leads_connectors_tools_hands_or_physical_fit_qualified") is False and summary.get("canonical_saved_file_unchanged") is True,
                             f"{label}: compiled pack-service summary differs")
        except (KeyError, TypeError, ValueError, AttributeError, IndexError) as error:
            self.errors.append(f"{label}: invalid evidence: {error}")

    def references(self, values, registry, label, nullable=False):
        if values is None and nullable:
            return []
        values = values if isinstance(values, list) else [values]
        if not self.require(all(isinstance(value, str) for value in values), f"{label}: invalid reference type"):
            return []
        self.require(len(values) == len(set(values)), f"{label}: duplicate references")
        self.require(set(values) <= set(registry), f"{label}: unknown references {sorted(set(values) - set(registry))}")
        return values

    def dependency_graph(self, records, field, label, ordered=False):
        """Check prerequisite references, acyclicity and optional execution order."""
        dependencies = {}
        for identifier, record in records.items():
            values = record.get(field)
            self.require(isinstance(values, list), f"{label}/{identifier}: prerequisites must be a list")
            values = self.references(values, records, f"{label}/{identifier}/{field}")
            dependencies[identifier] = set(values) & records.keys()
        pending = {identifier: set(values) for identifier, values in dependencies.items()}
        while pending:
            ready = {identifier for identifier, values in pending.items() if not values}
            if not ready:
                self.require(False, f"{label}: cyclic prerequisites among {sorted(pending)}")
                break
            pending = {identifier: values - ready for identifier, values in pending.items() if identifier not in ready}
        if ordered:
            orders = [record.get("order") for record in records.values()]
            valid = all(type(order) is int and order > 0 for order in orders)
            self.require(valid and sorted(orders) == list(range(1, len(records) + 1)),
                         f"{label}: orders must be unique and consecutive from 1")
            if valid:
                for identifier, values in dependencies.items():
                    self.require(all(records[value]["order"] < records[identifier]["order"] for value in values),
                                 f"{label}/{identifier}: prerequisite does not precede the stage")

    def kit_contract(self, kit, harness):
        """Validate the logical kit contract; this cannot qualify physical assembly."""
        label = "Kit assembly register"
        quantity = lambda value: value is None or (type(value) is int and value >= 0)
        def product(left, right):
            return 0 if left == 0 or right == 0 else None if left is None or right is None else left * right
        try:
            self.require(kit.get("schema_version") == 1 and kit.get("revision") == REVISION and
                         kit.get("canonical_model") == "Roller-300.nbcad" and kit.get("canonical_sha256") == MODEL_SHA,
                         f"{label}: schema or canonical CAD binding differs")
            profiles = kit["profiles"]
            self.require(set(profiles) == {"first_article", "full_vehicle"}, f"{label}: profile IDs changed")
            modules = self.record_index(kit.get("modules"), label + "/modules")
            roles = self.record_index(kit.get("fastener_roles"), label + "/fastener_roles")
            restraints = self.record_index(kit.get("restraints"), label + "/restraints")
            stages = self.record_index(kit.get("ordered_installation_stages"), label + "/stages")
            operations = self.record_index(kit.get("service_operations"), label + "/service")
            gates = self.record_index(kit.get("equipment_unknown_gates"), label + "/gates")
            branches = {branch["id"] for branch in harness["logical_branches"]}
            namespaces = {
                "module_id": modules, "module_ids": modules, "board_module_ids": modules, "parent_module_id": modules,
                "attachment_role_ids": roles, "bench_fastener_role_ids": roles, "fastener_role_ids": roles,
                "release_fastener_role_ids": roles, "retained_fastener_role_ids": roles, "restraint_role_ids": restraints,
                "release_restraint_role_ids": restraints, "textile_restraint_role_ids": restraints,
                "access_gate_ids": gates, "completion_gate_ids": gates, "hardware_gate_id": gates,
                "acceptance_gate_id": gates, "acceptance_gate_ids": gates, "open_gate_ids": gates,
                "disconnect_branch_ids": branches, "conditional_disconnect_branch_ids": branches,
                "internal_branch_ids": branches, "internal_branch_ids_to_keep_with_module": branches,
                "isolate_branch_ids": branches, "equipment_ids": self.bom_ids,
                "nut_bom_id": self.bom_ids, "washer_bom_id": self.bom_ids,
                "conditional_additional_operation_ids": operations,
                "current_fallback_service_operation_id": operations,
            }
            def walk(value, location):
                if isinstance(value, dict):
                    for key, item in value.items():
                        # This node describes field semantics; its prose is not
                        # an instance of the references used by stage records.
                        if location == label and key == "ordered_installation_contract":
                            continue
                        if key in namespaces:
                            self.references(item, namespaces[key], location + "/" + key, nullable=True)
                        walk(item, location + "/" + key)
                elif isinstance(value, list):
                    for index, item in enumerate(value):
                        walk(item, location + f"/{index}")
            walk(kit, label)
            for kind, records in (("module", modules), ("fastener", roles), ("restraint", restraints)):
                for identifier, record in records.items():
                    values = record.get("profile_quantities", {})
                    self.require(set(values) == set(profiles) and all(quantity(value) for value in values.values()),
                                 f"{label}/{identifier}: invalid {kind} profile quantities")
            for identifier, module in modules.items():
                for field in ("attachment_role_ids", "bench_fastener_role_ids"):
                    for role in module.get(field) or []:
                        self.require(roles[role]["module_id"] == identifier, f"{label}/{identifier}: role {role} has another owner")
            for identifier, role in roles.items():
                module = modules[role["module_id"]]
                self.require(identifier in (module.get("attachment_role_ids") or []) + (module.get("bench_fastener_role_ids") or []),
                             f"{label}/{identifier}: role is absent from its owning module")
                per_module = role.get("quantity_per_module")
                self.require(quantity(per_module), f"{label}/{identifier}: invalid per-module quantity")
                for profile in profiles:
                    self.require(role["profile_quantities"][profile] == product(module["profile_quantities"][profile], per_module),
                                 f"{label}/{identifier}: {profile} quantity differs from module arithmetic")
                for item in ("nut", "washer"):
                    count = role.get(item + "_quantity_per_module", 0)
                    self.require(quantity(count) and (role.get(item + "_bom_id") is not None or count == 0),
                                 f"{label}/{identifier}: invalid {item} allocation")
                if "screws_per_retainer" in role:
                    self.require(per_module == product(role["retainer_quantity_per_module"], role["screws_per_retainer"]),
                                 f"{label}/{identifier}: retainer arithmetic differs")
            self.dependency_graph(stages, "requires_stage_ids", label + "/stages", ordered=True)
            from first_article_print_validation import validate_first_article_print_dependencies
            try:
                validate_first_article_print_dependencies(stages)
            except (KeyError, TypeError, ValueError) as error:
                self.errors.append(f"{label}: printed-part availability: {error}")
            self.dependency_graph(operations, "requires_service_operation_ids", label + "/service")
            allowed = set(profiles) | {"both"}
            self.require(set(kit["ordered_installation_contract"]["stage_profile_values"]) == allowed,
                         f"{label}: installation profile contract differs")
            for identifier, stage in stages.items():
                profile = stage.get("profile")
                self.require(profile in allowed and stage.get("physical_status") == "not_run", f"{label}/{identifier}: profile or physical status differs")
                criteria = stage.get("stage_local_completion_criteria")
                self.require(isinstance(criteria, list) and bool(criteria) and
                             all(isinstance(item, str) and bool(item.strip()) for item in criteria),
                             f"{label}/{identifier}: stage-local completion criteria must be nonempty prose")
                selected = profiles if profile == "both" else [profile] if profile in profiles else []
                for module in stage.get("module_ids", []):
                    self.require(all(modules[module]["profile_quantities"][name] != 0 for name in selected),
                                 f"{label}/{identifier}: includes a module absent from this profile")
                if profile == "first_article":
                    self.require(all(stages[value].get("profile") in ("first_article", "both") for value in stage["requires_stage_ids"]),
                                 f"{label}/{identifier}: first article depends on full-vehicle assembly")
                for role in stage.get("fastener_role_ids", []):
                    self.require(roles[role]["module_id"] in stage.get("module_ids", []), f"{label}/{identifier}: role owner is absent from the stage")
            for identifier, operation in operations.items():
                for role in operation.get("release_fastener_role_ids", []):
                    self.require(roles[role]["module_id"] in operation.get("module_ids", []), f"{label}/{identifier}: release role belongs to another module")
                expected_roles = {role for module in operation.get("module_ids", [])
                                  for role in modules[module].get("attachment_role_ids") or []}
                released = set(operation.get("release_fastener_role_ids", []))
                retained = set(operation.get("retained_fastener_role_ids", []))
                self.require(not (released & retained) and (released | retained) == expected_roles,
                             f"{label}/{identifier}: module attachment releases/retentions are inconsistent")
                for field in ("disconnect_branch_ids", "conditional_disconnect_branch_ids"):
                    expected_branches = {branch for module in operation.get("module_ids", [])
                                         for branch in modules[module].get(field, [])}
                    self.require(set(operation.get(field, [])) == expected_branches,
                                 f"{label}/{identifier}: module branch releases differ")
                self.require(not set(operation.get("disconnect_branch_ids", [])) & set(operation.get("internal_branch_ids_to_keep_with_module", [])),
                             f"{label}/{identifier}: an internal retained branch is also disconnected")
                if "qualified" in operation:
                    self.require(operation["qualified"] is False, f"{label}/{identifier}: physical service qualification changed")
            totals = kit["known_hardware_totals"]
            for profile in profiles:
                screws = sum(role["profile_quantities"][profile] or 0 for role in roles.values())
                boards = sum(role["profile_quantities"][profile] or 0 for role in roles.values() if role["attachment_level"] == "board_to_cassette")
                nuts = Counter()
                washers = 0
                for role in roles.values():
                    count = modules[role["module_id"]]["profile_quantities"][profile]
                    nuts[role.get("nut_bom_id")] += product(count, role.get("nut_quantity_per_module", 0)) or 0
                    washers += product(count, role.get("washer_quantity_per_module", 0)) or 0
                expected = {"M3_plain_nuts_H11": nuts["H11"], "M4_plain_nuts_H12": nuts["H12"],
                            "board_nuts_H28": nuts["H28"], "separate_washers": washers}
                if profile == "first_article":
                    expected.update(separately_specified_screws=screws, board_screws=boards)
                else:
                    first = sum(role["profile_quantities"]["first_article"] or 0 for role in roles.values() if role["attachment_level"] != "board_to_cassette")
                    expected.update(separately_specified_screws_excluding_boards=screws - boards,
                                    board_screws_H28=boards, known_screws_including_board_proposals=screws,
                                    module_cover_screws_beyond_the_two_drives=screws - boards - first * len(profiles[profile]["drive_sides"]))
                self.require(all(type(totals[profile].get(key)) is int and totals[profile][key] == value for key, value in expected.items()),
                             f"{label}/{profile}: hardware totals differ from role arithmetic")
            article = kit["first_article_required_components"]
            expected_roles = {identifier for identifier, role in roles.items() if (role["profile_quantities"]["first_article"] or 0) > 0}
            self.require(set(article["fastener_role_ids"]) == expected_roles, f"{label}: first-article role list is incomplete")
            components = article["separately_sourced_drive_components"]
            self.require(len({item["bom_id"] for item in components}) == len(components) and
                         all(type(item["quantity"]) is int and item["quantity"] > 0 for item in components),
                         f"{label}: first-article component quantities or IDs differ")
            printed = article["unique_printed_definition_bodies"]
            mesh_ids = {item["native_body_id"] for item in self.documents["first-prints/meshes/manifest.json"]["meshes"]}
            self.require(len({item["body_id"] for item in printed}) == len(printed) and
                         {item["body_id"] for item in printed} == mesh_ids and
                         all(type(item["quantity"]) is int and item["quantity"] == 1 for item in printed),
                         f"{label}: first-article printed definitions differ from the native mesh manifest")
            first = profiles["first_article"]
            print_stages = sorted((stage for stage in stages.values() if stage["id"].startswith("PRINT")), key=lambda stage: stage["order"])
            self.require(first.get("print_order") == [stage["id"] for stage in print_stages], f"{label}: first-article print order differs from installation stages")
            self.require(first.get("drive_sides") == ["L"] and first.get("connected_actuator_quantity") == 0 and
                         first.get("electrical_equipment_required") is False and first.get("hatch_installed") is False and
                         first.get("material") == "PETG" and first.get("printer") == "Bambu X2D" and first.get("nozzle_mm") == .4 and
                         all(profile.get("shaft_cutting_permitted") is False for profile in profiles.values()) and
                         article.get("electrical_components_required") == [], f"{label}: unpowered first-article contract differs")
            for field in ("native_geometry_authored_by_this_register", "physical_print", "received_hardware_measured",
                          "physical_assembly_demonstrated", "physical_service_demonstrated", "electrical_design_released",
                          "powered_test", "complete_kit_released"):
                self.require(kit["scope"].get(field) is False, f"{label}: {field} gate changed")
            self.require(all(gate.get("status") in ("not_run", "open", "unfinished", "deferred") for gate in gates.values()) and
                         totals.get("complete_fastener_kit_quantity_known") is False and totals.get("head_and_length_variants_released") is False and
                         totals.get("torque_values_Nm") is None, f"{label}: hardware or equipment release gate changed")
            design = kit["assembly_design_contract"]
            target = design["chassis_attachment_target"]
            for identifier in target["module_ids"]:
                attachment_roles = modules[identifier].get("attachment_role_ids")
                expected = None if attachment_roles is None else sum(roles[role]["quantity_per_module"] for role in attachment_roles)
                actual = target["current_known_counts"].get(identifier)
                self.require(actual == expected and (actual is None or actual <= target["maximum_fasteners_per_nonstructural_electronics_or_battery_module"]),
                             f"{label}/{identifier}: chassis attachment target differs from role arithmetic")
            self.require(design["individual_board_replacement"].get("current_qualified") is False and
                         design["disconnect_and_branch_contract"].get("selected_connector_or_port_claimed") is False and
                         design["frequent_pack_swap"].get("current_complete_pack_swap_demonstrated") is False,
                         f"{label}: board, connector or pack handling qualification changed")
            self.counts["kit_modules"], self.counts["kit_roles"] = len(modules), len(roles)
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            self.errors.append(f"{label}: invalid contract: {error}")

    def assets(self, views):
        view_map = {view["name"]: view for view in views}
        captures = self.documents.get(f"{REFIT}/captures.json") or []
        meshes = (self.documents.get("first-prints/meshes/manifest.json") or {}).get("meshes", [])
        exports = self.documents.get(f"{REFIT}/native-exports.json") or []
        sequence = self.documents.get("first-prints/print-sequence.json") or {}
        stages = sequence.get("stages", [])
        for label, items, expected in (("captures",captures,16), ("definition_meshes",meshes,11), ("staged_projects",stages,4), ("native_exports",exports,9)):
            self.require(len(items)==expected, f"{label}: count {len(items)} != {expected}")
            self.counts[label] = len(items)
        for capture in captures:
            self.hash_file(capture["file"],capture["sha256"])
            native = view_map.get(capture["name"])
            self.require(native is not None, f"{capture['file']}: saved view is missing")
            if native:
                for key,value in capture["native_view"].items():
                    actual = native.get(key, [] if key in ("part_offsets", "occurrence_offsets") else None)
                    if key == "visible_body_ids":
                        actual, value = sorted(actual), sorted(value)
                    elif key == "occurrence_offsets":
                        def normalized(items):
                            return sorted((item["occurrence_id"], tuple(item["translation"]),
                                           tuple(item.get("rotation", [0, 0, 0, 1]))) for item in items)
                        actual, value = normalized(actual), normalized(value)
                    elif key == "camera" and isinstance(actual, dict) and isinstance(value, dict):
                        # The desktop renders f32 camera coordinates; saved views
                        # retain f64 definitions. Check the rendered pose without
                        # rewriting the user's saved camera for rounding alone.
                        self.require(set(actual) == set(value) == {"position", "target", "up"}
                                     and all(len(actual[field]) == len(value[field]) == 3
                                             and all(math.isclose(a, b, rel_tol=0, abs_tol=1e-4)
                                                     for a, b in zip(actual[field], value[field]))
                                             for field in actual),
                                     f"{capture['file']}: rendered camera differs from saved native view")
                        continue
                    self.require(actual==value,
                                 f"{capture['file']}: saved-view {key} differs from native CAD")
        for mesh in meshes:
            self.hash_file(mesh["file"],mesh["sha256"])
            try:
                decoded = payload((self.root/mesh["file"]).read_bytes())
                self.require(decoded["triangle_count"]==mesh["triangles"],
                             f"{mesh['file']}: STL triangle count mismatch")
                self.require(hashlib.sha256(decoded["vertex_bytes"]).hexdigest()==mesh["ordered_float32_vertex_payload_sha256"],
                             f"{mesh['file']}: ordered float32 vertex payload mismatch")
            except (OSError, struct.error, ValueError, AssertionError) as error:
                self.errors.append(f"{mesh['file']}: STL structure unavailable: {error}")
        for item in exports:
            self.hash_file(item["file"],item["sha256"])
            if item["file"].endswith(".3mf"):
                self.zip_crc(item["file"])
        for stage in stages:
            self.hash_file(stage["project"],stage["sha256"])
            self.zip_crc(stage["project"])
            self.require(stage.get("physical_print") is False, f"{stage['project']}: physical-print gate changed")
        if REVISION in {"S30", "S31"}:
            self.require([stage.get("order") for stage in stages] == [1,2,3,4],
                         "Current print stages must retain the four-stage order")
            retained = {
                1:("first-prints/receiving-fit-gate-2026-10-06/Roller-300-small-fit-gate.3mf",
                   "f180923b46ecce317e92434c337b2a468cb258a4eff7e72ce8628ad95386ea88"),
                2:("first-prints/carrier-roof-trial-2026-10-06/Roller-300-carrier-roof-trial.3mf",
                   "e9e594cbadcb05bc3dd69df95a29f70676f9796038dc24e67cba1bd9a5220606"),
                4:("first-prints/chassis-fit-2026-10-07/outboard-down/Roller-300-wheel-open-fit.3mf",
                   "49aff353152fd969ce95039b4033b7fee2abc18eb95a5ce0f70a2a688d776943"),
            }
            for stage in stages:
                if stage.get("order") in retained:
                    self.require((stage.get("project"),stage.get("sha256")) == retained[stage["order"]],
                                 "S30 changed a retained receiving/carrier/selected-wheel project")
            try:
                from first_article_print_validation import validate_selected_stage3
                transfer, _ = self.fixture_transfer()
                self.require(transfer is not None, "S30 stage3 lacks fixture source transfer")
                if transfer is not None and len(stages) == 4:
                    result = validate_selected_stage3(self.root,stages[2],transfer,meshes)
                    self.counts["current_stage3_normal_parts"] = len(result["normal_body_ids"])
            except (KeyError, TypeError, ValueError, AttributeError, IndexError,
                    OSError, AssertionError, zipfile.BadZipFile) as error:
                self.errors.append(f"S30 selected stage3 geometry: {error}")
        selected = self.documents.get("first-prints/chassis-fit-2026-10-07/selected-wheel.json") or {}
        self.hash_file(selected.get("selected_project","missing-wheel"),selected.get("selected_project_sha256"))
        wheel = next((s for s in stages if s.get("project")==selected.get("selected_project")),None)
        self.require(wheel is not None, "Selected wheel is absent from staged print sequence")
        if wheel:
            self.require(wheel["reference_grams_including_supports"]==selected.get("grams") and wheel["reference_seconds"]==selected.get("seconds"), "Selected wheel estimates differ from print sequence")
        self.hash_file(selected.get("definition_mesh","missing-wheel-mesh"),selected.get("definition_mesh_sha256"))
        presets = self.documents.get("design/assembly-view-presets.json") or {}
        self.require(presets.get("presets")==views, "Saved-view register differs from native views")
        parameters = self.documents.get("parameters.json") or {}
        self.require(parameters.get("views",{}).get("native_named_view_names")==[v["name"] for v in views], "Parameter saved-view names differ from native views")

    def run(self):
        views = self.native_model()
        for relative in JSON_ROOTS:
            self.load_json(relative)
        source = self.documents.get("parts-sources.json") or {}
        bom = source.get("bom",{})
        rows = bom.get("rows",[])
        self.bom_ids = {row.get("id") for row in rows}
        self.require(len(rows)==53 and len(self.bom_ids)==53 and bom.get("row_count")==53, "Current source BOM must contain 53 unique IDs")
        self.counts["BOM_IDs"] = len(self.bom_ids)
        self.require(bom.get("priced_first_stage_subtotal_usd")==100.12 and bom.get("priced_vehicle_purchase_subtotal_usd")==175.58, "Priced purchase estimates changed")
        queue = deque((*JSON_ROOTS,*DOC_ROOTS))
        if (self.root / "DS10-FIT-TRIAL.md").is_file():
            queue.append("DS10-FIT-TRIAL.md")
        seen = set()
        while queue:
            # Traverse the original evidence graph. Live build links are tested separately.
            relative = queue.popleft()
            relative = S31_PATHS.get(relative, relative)
            if relative in seen:
                continue
            seen.add(relative)
            if relative.endswith(".json"):
                data = self.load_json(relative)
                if data is not None:
                    self.json_links(relative,data,queue)
            else:
                self.document_links(relative,queue)
        self.assets(views)
        harness = self.documents.get(f"{REFIT}/harness-register.json") or {}
        branches = {b.get("id") for b in harness.get("logical_branches", [])}
        service = harness.get("service_boundary_contract", {})
        service_branches = service.get("branches", [])
        self.require(len(service_branches)==10 and {b.get("branch_id") for b in service_branches}==branches,
                     "Harness service boundaries do not cover all ten logical branches")
        self.require(service.get("physical_handling_qualified") is False and service.get("installed_routes") is None,
                     "Harness physical/installed-route gate changed")
        self.kit_contract(self.documents.get(f"{REFIT}/assembly-register.json") or {}, harness)
        self.cradle_evidence(self.documents.get(f"{REFIT}/cradle-service-clearance.json") or {})
        self.native_geometry_evidence(self.documents.get(f"{REFIT}/validation-summary.json") or {},
                                      self.documents.get(f"{REFIT}/cradle-service-clearance.json") or {})
        if REVISION == "S31":
            self.single_hood_evidence(self.documents.get(f"{REFIT}/validation-summary.json") or {})
        self.service_paths(self.documents.get(f"{REFIT}/service-access-validation.json") or {},
                           ["P10_front_panel", "P09_left_guard", "P09_right_guard"])
        self.service_paths(self.documents.get(f"{REFIT}/cassette-service-validation.json") or {}, ["P08_cassette"])
        self.pack_evidence(self.documents.get(f"{REFIT}/pack-service-validation.json") or {},
                           self.documents.get(f"{REFIT}/cradle-service-clearance.json") or {},
                           (self.documents.get(f"{REFIT}/validation-summary.json") or {}).get("checks", {}).get("pack_service"))
        try:
            validate_battery_corridors(self.root, self.model,
                                       self.documents.get("design/battery-corridor-review.json") or {},
                                       self.documents.get("design/battery-body-candidates.json") or {})
        except ValueError as error:
            self.errors.append(f"Battery corridor evidence: {error}")
        try:
            validate_positioning_allowances(self.root,
                self.documents.get("design/positioning-allowance-review.json") or {},
                self.documents.get("design/battery-corridor-review.json") or {})
        except ValueError as error:
            self.errors.append(f"Positioning allowance evidence: {error}")
        try:
            validate_purchased_wheel_envelope(self.root, self.model,
                self.documents.get("design/purchased-wheel-envelope-review.json") or {})
            validate_wheel_candidates(self.root,
                self.documents.get("design/purchased-wheel-envelope-review.json") or {},
                self.documents.get("design/purchased-wheel-candidates.json") or {})
        except ValueError as error:
            self.errors.append(f"Purchased-wheel body-band evidence: {error}")
        try:
            validate_indoor_wheel(self.root)
        except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
            self.errors.append(f"NIW3 indoor wheel evidence: {error}")
        for relative in ("parameters.json","test-record.json"):
            data = self.documents.get(relative) or {}
            model = data.get("native_model",{})
            self.require(model.get("revision")==REVISION and model.get("source_sha256")==MODEL_SHA and model.get("features")==FEATURE_COUNT and model.get("feature_errors")==0 and model.get("native_named_views")==VIEW_COUNT,
                         f"{relative}: current native metadata differs")
            self.require(data.get("physical_measurements") is None and data.get("physical_fit_results") is None and data.get("whole_chassis_fit_released") is False, f"{relative}: physical/whole-fit gate changed")
        self.errors = list(dict.fromkeys(self.errors))
        if self.errors:
            print(f"FAIL: {len(self.errors)} current-state integrity issue(s)")
            for error in self.errors:
                print("- " + error)
            return 1
        print(f"PASS {REVISION}: CAD SHA/CRC; {FEATURE_COUNT} saved features ok; {VIEW_COUNT} views; 53 BOM IDs; 16 captures; 11 meshes; 4 staged projects; 9 native exports; {self.counts['kit_modules']} kit modules; {self.counts['kit_roles']} fastener roles.")
        print(f"Checked {self.counts['json']} JSON files, {self.counts['docs']} documents, {self.counts['local_links']} local references, {self.counts['hashed_files']} file hashes and {self.counts['zip_crc']} ZIP CRCs. No replay or physical-fit qualification.")
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    return Check(args.root).run()


if __name__ == "__main__":
    sys.exit(main())
