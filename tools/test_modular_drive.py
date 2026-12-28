"""Keep M2 native receipts and archived trials checked alongside the older designs."""
import subprocess
import sys
import unittest
from pathlib import Path


class ModularDrive(unittest.TestCase):
    def test_modular_evidence(self):
        folder = Path(__file__).resolve().parents[1] / "design" / "modular-drive"
        for script in ("validate.py", "test_evidence.py"):
            with self.subTest(script=script):
                result = subprocess.run(
                    [sys.executable, "-B", str(folder / script)],
                    cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, timeout=90, errors="replace",
                )
                self.assertEqual(result.returncode, 0, result.stdout[-1200:])
