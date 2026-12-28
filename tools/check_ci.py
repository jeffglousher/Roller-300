"""Portable, read-only local/hosted gate. Requires Python's standard library and Git.

Run: python -B tools/check_ci.py
No CAD replay, slicer, one-time migration, network access or report generation.
"""

import ast
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]


def main():
    failures = []
    for path in sorted((ROOT / "tools").glob("*.py")):
        try:
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        except (SyntaxError, ValueError) as error:
            failures.append(f"{path.name}: {error}")
    if failures:
        print("FAIL: Python syntax\n" + "\n".join(failures), flush=True)
        return 1
    suite = unittest.defaultTestLoader.discover(str(ROOT / "tools"), pattern="test_*.py")
    if suite.countTestCases() == 0:
        print("FAIL: no regression tests discovered", flush=True)
        return 1
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    # Always check evidence, even after regression failures. Never regenerate it
    # to turn a stale binding green, and propagate either failure to the caller.
    print("Checking retained design and print evidence...", flush=True)
    try:
        integrity = subprocess.run([sys.executable, "-B", str(ROOT / "tools/check_current_state.py")],
                                   cwd=ROOT, timeout=600, check=False)
    except subprocess.TimeoutExpired:
        print("FAIL: current-state check exceeded 600 seconds", flush=True)
        return 1
    return 0 if result.wasSuccessful() and integrity.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
