"""Thin JSON-RPC client for the installed CAD application's headless MCP helper.

The helper starts with an empty document. Calls targeting a desktop must supply
that desktop's session ID. Closing this client only terminates its own helper.
The CLI prints bounded metadata, never full meshes or base64 exports. A response
timeout stops only this helper; a routed desktop operation may still complete.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import math
from pathlib import Path
import queue
import subprocess
import sys
import threading
import time
from typing import Any


DEFAULT_EXECUTABLE = Path.home() / "AppData/Local/limo-cad/bevy/Limo-CAD.exe"
DEFAULT_TIMEOUT_SECONDS = 120.0
GEOMETRY_KEYS = {
    "mesh", "meshes", "vertices", "triangles", "vertex_data", "vertexdata",
    "triangle_indices", "triangleindices",
}
BODY_COLLECTION_KEYS = {"bodies", "body_records", "bodyrecords", "body_reports", "bodyreports"}
BASE64_KEYS = {
    "base64", "base64_data", "data_base64", "base64data", "database64",
    "bytes_base64", "bytesbase64", "file_base64", "filebase64",
    "content_base64", "contentbase64", "data", "bytes", "content",
}
MESH_METADATA_KEYS = {
    "bbox", "bounds", "bounding_box", "boundingbox", "topology", "mass",
    "mass_properties", "massproperties", "volume", "surface_area", "surfacearea",
    "area", "center_of_mass", "centerofmass", "centroid", "statistics", "counts",
}


class NativeCadTimeoutError(RuntimeError):
    """The response deadline expired; the desktop operation outcome is unknown."""


class NativeCadClosedError(RuntimeError):
    """The owned helper explicitly closed before delivering its response."""


class NativeCadClient:
    """One owned helper process and a synchronous, stateless tool-call transport."""

    def __init__(self, executable: str | Path = DEFAULT_EXECUTABLE,
                 timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS):
        if not math.isfinite(timeout_seconds) or timeout_seconds <= 0:
            raise ValueError("Response timeout must be a finite positive number")
        self.timeout_seconds = timeout_seconds
        self._next_id = 0
        self._closed = False
        self._process = subprocess.Popen(
            [str(executable), "--headless"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        # Windows pipe reads cannot use select(). A dedicated owned-process
        # reader lets the calling thread enforce a deadline without touching CAD.
        self._output: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._reader = threading.Thread(target=self._read_output,
                                        name="roller300-cad-helper-reader", daemon=True)
        self._reader.start()
        try:
            self._request("initialize", {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "roller300-native-cad-client", "version": "1"},
            })
            self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        except BaseException as error:
            try:
                self.close()
            except Exception as cleanup_error:
                error.add_note(f"Owned CAD helper cleanup also failed: {cleanup_error}")
            raise

    def _read_output(self) -> None:
        assert self._process.stdout is not None
        try:
            while True:
                line = self._process.stdout.readline()
                if not line:
                    break
                self._output.put(("line", line))
        except (OSError, ValueError) as error:
            self._output.put(("error", error))
        finally:
            self._output.put(("closed", None))

    def _send(self, message: dict[str, Any]) -> None:
        if self._closed or self._process.stdin is None or self._process.stdin.closed:
            raise NativeCadClosedError("Native CAD helper is closed")
        try:
            self._process.stdin.write((json.dumps(message, separators=(",", ":")) + "\n").encode("utf-8"))
            self._process.stdin.flush()
        except OSError as error:
            raise NativeCadClosedError(f"Native CAD helper write pipe closed: {error}") from error

    def _request(self, method: str, params: dict[str, Any]) -> Any:
        self._next_id += 1
        request_id = self._next_id
        self._send({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params})
        deadline = time.monotonic() + self.timeout_seconds
        while True:
            remaining = deadline - time.monotonic()
            try:
                if remaining <= 0:
                    raise queue.Empty
                kind, line = self._output.get(timeout=remaining)
            except queue.Empty:
                error = NativeCadTimeoutError(
                    f"Native CAD response timed out after {self.timeout_seconds:g}s "
                    f"during {method} (request {request_id}). The operation outcome is "
                    "unknown; stopping this helper does not cancel a routed desktop "
                    "operation. Inspect its state before retrying; no automatic retry occurred."
                )
                try:
                    self.close()
                except Exception as cleanup_error:
                    error.add_note(f"Owned CAD helper cleanup also failed: {cleanup_error}")
                raise error
            if kind != "line":
                detail = f": {line}" if kind == "error" else ""
                raise NativeCadClosedError(f"Native CAD helper closed during {method}{detail}")
            try:
                reply = json.loads(line)
            except (ValueError, UnicodeDecodeError):
                # A startup diagnostic is not a JSON-RPC response.
                continue
            if not isinstance(reply, dict):
                continue
            if "method" in reply:
                if "id" in reply:
                    if reply["method"] == "ping":
                        self._send({"jsonrpc": "2.0", "id": reply["id"], "result": {}})
                    else:
                        self._send({"jsonrpc": "2.0", "id": reply["id"], "error": {
                            "code": -32601, "message": "Client-side requests are not supported",
                        }})
                continue
            if reply.get("id") != request_id:
                continue
            if "error" in reply:
                raise RuntimeError(json.dumps(compact(reply["error"]), separators=(",", ":")))
            return reply.get("result")

    def call(self, tool: str, arguments: dict[str, Any] | None = None) -> Any:
        """Return structuredContent, or JSON parsed from the tool's text content."""
        result = self._request("tools/call", {"name": tool, "arguments": arguments or {}})
        if not isinstance(result, dict):
            raise RuntimeError("Native CAD returned a non-object tool result")
        if result.get("isError"):
            raise RuntimeError(json.dumps(compact(result), separators=(",", ":")))
        if result.get("structuredContent") is not None:
            return result["structuredContent"]
        texts = [item.get("text", "") for item in result.get("content", []) if item.get("type") == "text"]
        parsed = []
        for text in texts:
            try:
                parsed.append(json.loads(text))
            except ValueError:
                continue
        if len(parsed) == 1:
            return parsed[0]
        if parsed:
            return parsed
        # Some inspection tools legitimately return short plain text.
        return {"text": "\n".join(texts)}

    def close(self) -> None:
        """Close pipes and terminate only the Popen child owned by this client."""
        if self._closed:
            return
        process = self._process
        if process.stdin is not None:
            try:
                process.stdin.close()
            except OSError:
                # A closed child can leave a broken write pipe; still reap it.
                pass
        try:
            if process.poll() is None:
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    try:
                        process.kill()
                    except OSError:
                        if process.poll() is None:
                            raise
                    process.wait()
            self._closed = True
        finally:
            if process.stdout is not None:
                try:
                    process.stdout.close()
                except OSError:
                    pass
            self._reader.join(timeout=2)

    def __enter__(self) -> NativeCadClient:
        return self

    def __exit__(self, exc_type: Any, exc_value: Any, traceback: Any) -> None:
        try:
            self.close()
        except Exception as cleanup_error:
            if exc_value is None:
                raise
            # Preserve the tool/transport failure instead of hiding it behind cleanup.
            exc_value.add_note(f"Owned CAD helper cleanup also failed: {cleanup_error}")


def dotted(value: Any, path: str) -> Any:
    for key in path.split("."):
        value = value[int(key)] if isinstance(value, list) else value[key]
    return value


def body_id(value: Any, fallback: Any = None) -> str:
    if isinstance(value, dict):
        for key in ("body_id", "bodyId", "id"):
            if key in value:
                return str(value[key])
    return str(fallback)


def compact(value: Any, wanted_bodies: set[str] | None = None, max_items: int = 64, depth: int = 0) -> Any:
    """Strip geometry payloads; retain ordinary bounds, topology and mass fields."""
    if depth > 24:
        return {"omitted": "maximum summary depth"}
    if isinstance(value, dict):
        result = {}
        omitted = {}
        mesh_metadata = {}
        for key, item in value.items():
            # Selected dot paths keep their full label in the CLI result.
            normalized = key.rsplit(".", 1)[-1].lower()
            if normalized in GEOMETRY_KEYS and (
                isinstance(item, (dict, list)) or isinstance(item, str) and len(item) > 1024
            ):
                omitted[key] = {"type": type(item).__name__, "items": len(item) if hasattr(item, "__len__") else None}
                if normalized in {"mesh", "meshes"} and isinstance(item, dict):
                    retained = {name: datum for name, datum in item.items()
                                if name.lower() in MESH_METADATA_KEYS or isinstance(datum, (int, float, bool))}
                    if retained:
                        mesh_metadata[key] = compact(retained, wanted_bodies, max_items, depth + 1)
                continue
            if normalized in BODY_COLLECTION_KEYS and wanted_bodies is not None:
                if isinstance(item, list):
                    item = [record for record in item if body_id(record) in wanted_bodies]
                elif isinstance(item, dict):
                    item = {identifier: record for identifier, record in item.items() if body_id(record, identifier) in wanted_bodies}
            result[key] = compact(item, wanted_bodies, max_items, depth + 1)
        if omitted:
            result["_omitted_geometry"] = omitted
        if mesh_metadata:
            result["_retained_mesh_metadata"] = mesh_metadata
        return result
    if isinstance(value, list):
        items = [compact(item, wanted_bodies, max_items, depth + 1) for item in value[:max_items]]
        return items if len(value) <= max_items else {"count": len(value), "items": items, "omitted_items": len(value) - max_items}
    if isinstance(value, str) and len(value) > 1024:
        return {"characters": len(value), "preview": value[:160], "omitted": "long string or encoded export"}
    return value


def decode_base64(value: Any) -> bytes:
    if not isinstance(value, str):
        raise ValueError("Export value is not a base64 string")
    if value.startswith("data:") and ";base64," in value:
        value = value.split(";base64,", 1)[1]
    value = "".join(value.split())
    if not value:
        raise ValueError("Export value is empty")
    return base64.b64decode(value, validate=True)


def base64_candidates(value: Any, path: str = ""):
    if isinstance(value, dict):
        for key, item in value.items():
            if key.lower() in BASE64_KEYS and isinstance(item, str):
                if key.lower() in {"data", "bytes", "content"} and len(item) < 128:
                    # Ordinary short words can accidentally be valid base64.
                    continue
                yield (f"{path}.{key}".lstrip("."), item)
        for key, item in value.items():
            if key.lower() not in GEOMETRY_KEYS:
                yield from base64_candidates(item, f"{path}.{key}".lstrip("."))
    elif isinstance(value, list):
        for index, item in enumerate(value):

            yield from base64_candidates(item, f"{path}.{index}".lstrip("."))


def find_base64(value: Any, path: str = "") -> tuple[str, bytes]:
    found = None
    for candidate_path, candidate in base64_candidates(value, path):
        try:
            decoded = decode_base64(candidate)
        except (ValueError, binascii.Error):
            continue
        if found is not None:
            raise ValueError(f"Multiple base64 payloads at {found[0]} and {candidate_path}; supply --base64-key")
        found = (candidate_path, decoded)
    if found is not None:
        return found
    raise ValueError("No base64 export found; inspect response keys and supply --base64-key")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--executable", type=Path, default=DEFAULT_EXECUTABLE)
    parser.add_argument("--save-base64", type=Path)
    parser.add_argument("--base64-key", help="Explicit dot path to an encoded export")
    parser.add_argument("--max-output-bytes", type=int, default=64000)
    parser.add_argument("--timeout-seconds", type=float, default=DEFAULT_TIMEOUT_SECONDS,
                        help="Response deadline per request, including startup (default: 120 s)")
    args = parser.parse_args()
    if args.max_output_bytes < 1024:
        parser.error("--max-output-bytes must be at least 1024")
    if args.base64_key and not args.save_base64:
        parser.error("--base64-key requires --save-base64")
    if not math.isfinite(args.timeout_seconds) or args.timeout_seconds <= 0:
        parser.error("--timeout-seconds must be a finite positive number")
    try:
        request = json.load(sys.stdin)
        if not isinstance(request, dict) or not isinstance(request.get("tool"), str):
            raise ValueError("stdin must be an object with a string tool name")
        if not isinstance(request.get("arguments", {}), dict):
            raise ValueError("arguments must be an object")
        if not isinstance(request.get("select", []), list) or not all(isinstance(path, str) for path in request.get("select", [])):
            raise ValueError("select must be a list of dot paths")
        if "body_ids" in request and not isinstance(request["body_ids"], list):
            raise ValueError("body_ids must be a list")
        with NativeCadClient(args.executable, timeout_seconds=args.timeout_seconds) as client:
            response = client.call(request["tool"], request.get("arguments", {}))
        saved = None
        if args.save_base64:
            if args.base64_key:
                export_path, payload = args.base64_key, decode_base64(dotted(response, args.base64_key))
            else:
                export_path, payload = find_base64(response)
            output = args.save_base64.resolve()
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
            saved = {"path": str(output), "bytes": len(payload), "response_key": export_path}
            del payload
        selected = {path: dotted(response, path) for path in request.get("select", [])} if request.get("select") else response
        wanted = {str(identifier) for identifier in request["body_ids"]} if request.get("body_ids") else None
        summary = compact(selected, wanted)
        if saved is not None:
            summary = {"saved_export": saved, "result": summary}
        encoded = json.dumps(summary, separators=(",", ":"), ensure_ascii=True)
        output_too_large = len(encoded) > args.max_output_bytes
        if output_too_large:
            # Do not emit invalid truncated JSON or leak a huge IPC response.
            encoded = json.dumps({"status": "summary_limit_exceeded", "summary_bytes": len(encoded),
                "hint": "Use select dot paths and/or body_ids for a smaller inspection result.",
                "saved_export": saved}, separators=(",", ":"))
        print(encoded)
        return 2 if output_too_large else 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError, IndexError) as error:
        failure = {"error": str(error)[:1500]}
        if isinstance(error, NativeCadTimeoutError):
            failure.update(failure_kind="response_timeout", operation_outcome="unknown",
                           automatic_retry=False)
        elif isinstance(error, NativeCadClosedError):
            failure.update(failure_kind="helper_closed", operation_outcome="unknown",
                           automatic_retry=False)
        print(json.dumps(failure, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
