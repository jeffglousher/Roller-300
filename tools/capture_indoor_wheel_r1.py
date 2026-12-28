"""Capture the already-open R1 desktop through bounded native tool output.

The full chassis tool response exceeds the chat bridge frame size. This client
keeps native payloads local and prints only receipts; it does not reopen a file.
"""
import json
from pathlib import Path

from native_cad_client import NativeCadClient


def main():
    root = Path(__file__).resolve().parents[1]
    instance = "f50c9b03-c035-40c4-8de5-8f0dacdaf51c"
    with NativeCadClient(timeout_seconds=360) as c:
        windows = c.call("cad_list_sessions", {})["windows"]
        matches = [w for w in windows if w["process_instance_id"] == instance]
        assert len(matches) == 1
        session = matches[0]["active_session_id"]
        print(json.dumps({"stage": "attach_already_open_owned_desktop", "session_id": session}), flush=True)
        attached = c.call("cad_attach", {"session_id": session})
        assert attached["attached"] is True
        print(json.dumps({"stage": "attached", "session_id": session}), flush=True)
        state = c.call("cad_interface", {"action": "inspect", "session_id": session})
        controls = [v for s in state["ui"]["surfaces"] for v in s.get("controls", [])]
        assert any("NIW3-R1 full chassis candidate" in v.get("label", "") for v in controls)
        refs = next(v for v in controls if v.get("label") == "Show refs")
        if refs.get("selected"):
            reply = c.call("cad_interface", {"action": "click", "target": refs["id"], "session_id": session})
            assert reply["status"] == "applied"
        view = "43 NIW3-R1 full chassis candidate - physical HOLD"
        c.call("recall_named_view", {"name": view})
        reply = c.call("cad_interface", {"action": "view", "view": "current", "fit": True, "session_id": session})
        assert reply["status"] == "applied"
        path = root / "design/indoor-wheel-2026-10-17/NIW3-R1-chassis-native.png"
        reply = c.call("cad_interface", {"action": "capture", "path": str(path), "overwrite": True, "session_id": session})
        assert reply["status"] == "applied" and path.is_file()
        print(json.dumps({"stage": "native_capture_applied", "path": str(path.relative_to(root)), "bytes": path.stat().st_size}), flush=True)


if __name__ == "__main__":
    main()
