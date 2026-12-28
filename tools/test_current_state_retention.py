"""Exact retained archives and context-bound historical-version regressions."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
import zipfile

from check_current_state import (Check,MOUNT_STUDY,ORGANIC_STUDY,VERSION_INDEX,
    BASELINE_CHECKER_SHA,CAPTURED_REJECTION_SHA,COMPLETED_REJECTION_SHA)

ROOT=Path(__file__).resolve().parents[1]


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.relative=f"{MOUNT_STUDY}/native/NM1-first-union-failure.limo"
        self.data=b"exact rejected native bytes";self.sha=hashlib.sha256(self.data).hexdigest()
        self.archive=f"{MOUNT_STUDY}/native/NM1-rejected-native-models.tar.xz"
        self.index=f"{MOUNT_STUDY}/rejected-native-models-archive.json"
        self.make_tar()

    def tearDown(self):self.temp.cleanup()

    def write_json(self,path,value):
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value))

    def make_tar(self,duplicate=False,symlink=False):
        p=self.root/self.archive;p.parent.mkdir(parents=True,exist_ok=True)
        with tarfile.open(p,"w:xz")as tar:
            for _ in range(2 if duplicate else 1):
                item=tarfile.TarInfo("NM1-first-union-failure.limo")
                if symlink:item.type=tarfile.SYMTYPE;item.linkname="elsewhere"
                else:item.size=len(self.data)
                tar.addfile(item,None if symlink else io.BytesIO(self.data))
        self.registry={"owner":"Roller-300","archive":{"path":self.archive,
            "sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bytes":p.stat().st_size},
            "members":[{"path":self.relative,"member":"NM1-first-union-failure.limo","sha256":self.sha,"bytes":len(self.data)}]}
        self.write_json(self.index,self.registry)

    def test_tar_original_hash_resolves_without_extraction(self):
        check=Check(self.root);self.assertTrue(check.hash_file(self.relative,self.sha));self.assertEqual(check.errors,[])
        self.assertFalse((self.root/self.relative).exists())

    def test_archived_document_link_resolves_without_loose_copy(self):
        check=Check(self.root)
        self.assertEqual(check.resolve_link("README.md",self.relative,base="root"),self.relative)
        self.assertEqual(check.errors,[])

    def test_corrupt_loose_file_is_not_hidden_by_valid_archive(self):
        (self.root/self.relative).write_bytes(b"corrupt loose copy")
        check=Check(self.root);self.assertFalse(check.hash_file(self.relative,self.sha))

    def test_archive_hash_corruption_rejected(self):
        self.registry["archive"]["sha256"]="0"*64;self.write_json(self.index,self.registry)
        check=Check(self.root);self.assertIsNone(check.digest(self.relative));self.assertTrue(check.errors)

    def test_member_hash_corruption_rejected(self):
        self.registry["members"][0]["sha256"]="0"*64;self.write_json(self.index,self.registry)
        check=Check(self.root);self.assertIsNone(check.digest(self.relative))

    def test_duplicate_tar_member_rejected(self):
        self.make_tar(duplicate=True);self.assertIsNone(Check(self.root).digest(self.relative))

    def test_tar_symlink_is_not_original_file_evidence(self):
        self.make_tar(symlink=True);self.assertIsNone(Check(self.root).digest(self.relative))

    def test_unregistered_missing_file_stays_missing(self):
        check=Check(self.root);self.assertIsNone(check.digest("design/unregistered-missing.limo"));self.assertTrue(check.errors)

    def test_organic_stl_registry_field_names_resolve(self):
        relative=f"{ORGANIC_STUDY}/native/NIW4-organic-rotor.stl"
        archive=f"{ORGANIC_STUDY}/native/NIW4-rejected-rotor-exports.zip"
        p=self.root/archive;p.parent.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(p,"w",zipfile.ZIP_LZMA)as z:z.writestr("NIW4-organic-rotor.stl",self.data)
        self.write_json(f"{ORGANIC_STUDY}/rejected-native-stl-archive.json",{"owner":"Roller-300",
            "archive_path":archive,"archive_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"archive_bytes":p.stat().st_size,
            "members":[{"original_path":relative,"original_sha256":self.sha,"original_bytes":len(self.data),"archive_member":"NIW4-organic-rotor.stl"}]})
        check=Check(self.root);self.assertTrue(check.hash_file(relative,self.sha));self.assertEqual(check.errors,[])


class HistoricalVersionTests(unittest.TestCase):
    def test_exact_old_checker_only_at_frozen_baseline_context(self):
        check=Check(ROOT)
        self.assertTrue(check.hash_file("tools/check_current_state.py",BASELINE_CHECKER_SHA,f"{MOUNT_STUDY}/verification-baseline.json","/checker"))
        self.assertEqual(check.errors,[])

    def test_three_older_checker_captures_resolve_only_at_their_exact_fields(self):
        contexts=(("design/interior-refit-2026-10-10/improvements.json","/sources/30"),
            ("design/indoor-wheel-2026-10-17/verification-summary.json","/inputs/2"),
            ("design/indoor-wheel-2026-10-17/verification-initial.json","/inputs/2"))
        for document,pointer in contexts:
            with self.subTest(document=document):
                check=Check(ROOT)
                self.assertTrue(check.hash_file("tools/check_current_state.py",BASELINE_CHECKER_SHA,document,pointer))
                self.assertEqual(check.errors,[])
                other=Check(ROOT)
                self.assertFalse(other.hash_file("tools/check_current_state.py",BASELINE_CHECKER_SHA,document,pointer+"0"))

    def test_same_old_hash_at_other_context_still_fails(self):
        check=Check(ROOT)
        self.assertFalse(check.hash_file("tools/check_current_state.py",BASELINE_CHECKER_SHA,"other.json","/checker"))

    def test_arbitrary_current_hash_mismatch_still_fails(self):
        check=Check(ROOT)
        self.assertFalse(check.hash_file("tools/check_current_state.py","0"*64,f"{MOUNT_STUDY}/verification-baseline.json","/checker"))

    def test_exact_recovered_capture_and_current_completed_record_both_validate(self):
        check=Check(ROOT);relative=f"{MOUNT_STUDY}/native-NM1-final.json"
        self.assertTrue(check.hash_file(relative,CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/candidate_disposition/evidence"))
        self.assertEqual(check.digest(relative),COMPLETED_REJECTION_SHA)
        self.assertEqual(check.errors,[])

    def test_capture_cannot_override_unrelated_old_fingerprint(self):
        check=Check(ROOT)
        self.assertFalse(check.hash_file(f"{MOUNT_STUDY}/native-NM1-final.json",CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/inputs/some_other_record"))

    def test_missing_or_corrupt_capture_does_not_become_a_waiver(self):
        check=Check(ROOT);index=copy.deepcopy(check.load_json(VERSION_INDEX))
        index["versions"][1]["snapshot"]["archive"]["sha256"]="0"*64;check.documents[VERSION_INDEX]=index
        self.assertFalse(check.hash_file(f"{MOUNT_STUDY}/native-NM1-final.json",CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/candidate_disposition/evidence"))

    def test_captured_member_registry_fingerprint_must_match_exact_version(self):
        check=Check(ROOT);index=copy.deepcopy(check.load_json(VERSION_INDEX))
        index["versions"][1]["snapshot"]["sha256"]="0"*64;check.documents[VERSION_INDEX]=index
        self.assertFalse(check.hash_file(f"{MOUNT_STUDY}/native-NM1-final.json",CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/candidate_disposition/evidence"))

    def test_flat_slash_key_cannot_spoof_nested_historical_context(self):
        check=Check(ROOT)
        check.json_links(f"{MOUNT_STUDY}/assembly-audit.json",{
            "inputs/rejected_NM1_clean_rebuild":{"path":f"{MOUNT_STUDY}/native-NM1-final.json","sha256":CAPTURED_REJECTION_SHA}},[])
        self.assertTrue(check.errors)
        self.assertEqual(check.counts["exact_historical_snapshots"],0)

    def test_completed_record_must_still_match_current_fingerprint(self):
        check=Check(ROOT);relative=f"{MOUNT_STUDY}/native-NM1-final.json";check.hashes[relative]="0"*64
        self.assertFalse(check.hash_file(relative,CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/candidate_disposition/evidence"))

    def test_erratum_cannot_claim_blanket_historical_validity(self):
        check=Check(ROOT);path=f"{MOUNT_STUDY}/assembly-final.json"
        overlay=copy.deepcopy(check.load_json(path));overlay["historical_audit_erratum"]["blanket_historical_binding_validity_claim"]=True;check.documents[path]=overlay
        self.assertFalse(check.hash_file(f"{MOUNT_STUDY}/native-NM1-final.json",CAPTURED_REJECTION_SHA,f"{MOUNT_STUDY}/assembly-audit.json","/candidate_disposition/evidence"))


if __name__=="__main__":unittest.main()
