"""Capture a supplied CAD desktop session through the installed native helper."""
import json
from pathlib import Path
import sys

from native_cad_client import NativeCadClient


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: cad_native_capture.py SESSION_ID DESTINATION")
    session_id, destination = sys.argv[1:]
    output = Path(destination).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    previous = output.stat() if output.exists() else None
    with NativeCadClient() as client:
        inspection = client.call("cad_interface", {"action": "inspect", "session_id": session_id})
        if isinstance(inspection, dict) and (inspection.get("status") in {"failed", "error"}
                                           or inspection.get("ok") is False or inspection.get("success") is False):
            raise RuntimeError(str(inspection.get("message", "Native desktop inspection failed"))[:400])
        result = client.call("cad_interface", {
            "action": "capture", "session_id": session_id,
            "path": str(output), "overwrite": True,
        })
    if isinstance(result, dict) and (result.get("status") in {"failed", "error"}
                                    or result.get("ok") is False or result.get("success") is False):
        raise RuntimeError(str(result.get("message", "Native desktop capture failed"))[:400])
    if not output.is_file():
        raise RuntimeError("Native desktop capture did not create the requested file")
    current = output.stat()
    if current.st_size == 0:
        raise RuntimeError("Native desktop capture produced an empty file")
    if previous is not None and (current.st_mtime_ns, current.st_size) == (previous.st_mtime_ns, previous.st_size):
        raise RuntimeError("Native desktop capture did not update the pre-existing file")
    print(json.dumps({"path": str(output), "exists": True,
        "status": result.get("status") if isinstance(result, dict) else None}, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
