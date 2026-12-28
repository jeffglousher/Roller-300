"""Exercise helper deadlines and ownership using Python children, never CAD."""

from contextlib import redirect_stdout
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
from native_cad_client import (
    DEFAULT_TIMEOUT_SECONDS, NativeCadClient, NativeCadClosedError, NativeCadTimeoutError, main,
)


FAKE_HELPER = r'''
import json, sys, time

def emit(value):
    print(json.dumps(value), flush=True)

for line in sys.stdin:
    request = json.loads(line)
    method = request["method"]
    if method == "notifications/initialized":
        continue
    if method == "initialize":
        if STARTUP_STALL:
            time.sleep(10)
        print("startup diagnostic", flush=True)
        emit({"jsonrpc":"2.0", "id":-100, "result":{}})
        emit({"jsonrpc":"2.0", "id":request["id"], "result":{}})
        continue
    tool = request["params"]["name"]
    if tool == "stall":
        time.sleep(10)
    if tool == "noisy_stall":
        for _ in range(500):
            print("diagnostic while busy", flush=True)
            time.sleep(.01)
    if tool == "exit":
        sys.exit(0)
    if tool == "ping":
        emit({"jsonrpc":"2.0", "id":900, "method":"ping"})
        response = json.loads(sys.stdin.readline())
        assert response == {"jsonrpc":"2.0", "id":900, "result":{}}
    if tool == "rpc_error":
        emit({"jsonrpc":"2.0", "id":request["id"],
              "error":{"code":-32000, "message":"explicit error"}})
        continue
    result = {"structuredContent":{"tool":tool, "ok":True}}
    if tool == "tool_error":
        result = {"isError":True, "content":[{"type":"text", "text":"explicit tool error"}]}
    emit({"jsonrpc":"2.0", "id":request["id"], "result":result})
'''


class NativeCadClientTransportTests(unittest.TestCase):
    def setUp(self):
        self.processes = []
        self.real_popen = subprocess.Popen
        self.startup_stall = False

        def launch(command, **kwargs):
            self.assertEqual(command, [str(Path("fake-cad.exe")), "--headless"])
            code = f"STARTUP_STALL = {self.startup_stall!r}\n" + FAKE_HELPER
            process = self.real_popen([sys.executable, "-u", "-c", code], **kwargs)
            self.processes.append(process)
            return process

        self.launch_patch = patch("native_cad_client.subprocess.Popen", side_effect=launch)
        self.launch_patch.start()

    def tearDown(self):
        self.launch_patch.stop()
        for process in self.processes:
            if process.poll() is None:
                process.kill()
                process.wait()
            for stream in (process.stdin, process.stdout):
                if stream is not None and not stream.closed:
                    stream.close()

    def client(self):
        return NativeCadClient("fake-cad.exe", timeout_seconds=1)

    def test_normal_responses_skip_diagnostics_and_answer_ping(self):
        with self.client() as client:
            self.assertEqual(client.call("ping"), {"tool":"ping", "ok":True})
            self.assertEqual(client.call("normal"), {"tool":"normal", "ok":True})
        self.assertIsNotNone(self.processes[0].poll())
        self.assertFalse(client._reader.is_alive())
        client.close()  # Cleanup is idempotent.

    def test_timeout_reaps_only_owned_child_and_reports_unknown_outcome(self):
        unrelated = self.real_popen([sys.executable, "-c", "import time; time.sleep(10)"],
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            with self.client() as client:
                client.timeout_seconds = .15
                started = time.monotonic()
                with self.assertRaises(NativeCadTimeoutError) as caught:
                    client.call("stall")
                self.assertLess(time.monotonic() - started, 4)
                self.assertIn("outcome is unknown", str(caught.exception))
                self.assertIn("does not cancel", str(caught.exception))
                self.assertIsNotNone(client._process.poll())
                self.assertFalse(client._reader.is_alive())
                with self.assertRaises(NativeCadClosedError):
                    client.call("normal")
            self.assertIsNone(unrelated.poll())
            self.assertEqual(len(self.processes), 1)  # No replacement or retry.
        finally:
            unrelated.terminate()
            unrelated.wait()

    def test_diagnostics_do_not_reset_deadline(self):
        with self.client() as client:
            client.timeout_seconds = .15
            started = time.monotonic()
            with self.assertRaises(NativeCadTimeoutError):
                client.call("noisy_stall")
            self.assertLess(time.monotonic() - started, 4)

    def test_startup_timeout_also_reaps_helper(self):
        self.startup_stall = True
        with self.assertRaises(NativeCadTimeoutError):
            NativeCadClient("fake-cad.exe", timeout_seconds=.2)
        self.assertEqual(len(self.processes), 1)
        self.assertIsNotNone(self.processes[0].poll())

    def test_explicit_eof_is_distinct_from_timeout(self):
        with self.client() as client:
            with self.assertRaises(NativeCadClosedError):
                client.call("exit")

    def test_explicit_rpc_and_tool_errors_are_not_timeouts(self):
        with self.client() as client:
            for tool in ("rpc_error", "tool_error"):
                with self.assertRaises(RuntimeError) as caught:
                    client.call(tool)
                self.assertNotIsInstance(caught.exception, NativeCadTimeoutError)
                self.assertIn("explicit", str(caught.exception))
            self.assertEqual(client.call("normal"), {"tool":"normal", "ok":True})

    def test_invalid_deadline_does_not_launch_helper(self):
        for timeout in (0, -1, math.inf, math.nan):
            with self.assertRaises(ValueError):
                NativeCadClient("fake-cad.exe", timeout_seconds=timeout)
        self.assertEqual(self.processes, [])
        self.assertEqual(DEFAULT_TIMEOUT_SECONDS, 120)

    def test_cli_reports_timeout_and_closed_without_retry(self):
        for tool, kind in (("stall", "response_timeout"), ("exit", "helper_closed")):
            output = io.StringIO()
            request = io.StringIO(json.dumps({"tool":tool}))
            argv = ["native_cad_client.py", "--executable", "fake-cad.exe",
                    "--timeout-seconds", ".3"]
            with patch("sys.argv", argv), patch("sys.stdin", request), redirect_stdout(output):
                self.assertEqual(main(), 1)
            result = json.loads(output.getvalue())
            self.assertEqual(result["failure_kind"], kind)
            self.assertEqual(result["operation_outcome"], "unknown")
            self.assertFalse(result["automatic_retry"])
        self.assertEqual(len(self.processes), 2)


if __name__ == "__main__":
    unittest.main()
