"""Build and run the offline Rust capture checker without installing anything."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description="Check recorded optical crossings. No arguments runs a synthetic demo.")
    parser.add_argument("capture", type=Path, nargs="?")
    parser.add_argument("side", choices=("L", "R"), nargs="?")
    parser.add_argument("mode", choices=("forward", "reverse", "coupon", "trace"), nargs="?")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    if args.capture is None:
        args.capture = source / "review/demo.csv"
        args.side, args.mode = "R", "forward"
        print("Synthetic demo of the right wheel at 30 rpm. No hardware connected.", flush=True)
    elif not args.side or not args.mode:
        parser.error("Supply a CSV, side and mode. Example: right.csv R forward")
    if not args.capture.is_file():
        parser.error(f"Missing capture file {args.capture}")
    rustc = shutil.which("rustc")
    if not rustc:
        parser.error("The checker requires rustc on PATH.")
    with tempfile.TemporaryDirectory(dir=source) as tmp:
        exe = Path(tmp) / "wheel-check.exe"
        subprocess.run([rustc, "--edition=2021", "-O", "-Dwarnings", source / "replay.rs",
                        "-o", exe], check=True, cwd=tmp)
        flags = ["--trace", args.side] if args.mode == "trace" else ["--check", args.side, args.mode]
        with args.capture.open("rb") as capture:
            return subprocess.run([exe, *flags], stdin=capture, cwd=tmp).returncode


if __name__ == "__main__":
    raise SystemExit(main())
