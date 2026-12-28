"""Protect hash-bound evidence from Git's platform-dependent text conversion."""

from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class RepositoryByteTests(unittest.TestCase):
    def test_staging_preserves_exact_text_bytes_even_with_autocrlf_enabled(self):
        # hash-object without -w is read-only; no index, objects or config change.
        sample = b"historical proof\r\nsecond line\nthird line\r\n"
        def digest(*args):
            return subprocess.run(["git", *args, "--stdin"], cwd=ROOT, input=sample,
                                  capture_output=True, check=True).stdout.strip()
        expected = digest("hash-object", "--no-filters")
        for path in ("parameters.json", "tools/check_battery_corridors.py", "README.md",
                     "design/interior-refit-2026-10-10/index.html",
                     "design/interior-refit-2026-10-10/cradle-service-clearance.json"):
            with self.subTest(path=path):
                self.assertEqual(digest("-c", "core.autocrlf=true", "hash-object", "--path=" + path),
                                 expected, f"Git would rewrite hash-bound bytes: {path}")


if __name__ == "__main__":
    unittest.main()
