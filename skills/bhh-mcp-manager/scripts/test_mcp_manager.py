import contextlib
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

from demo_server import DemoHTTP, TOOLS
import mcp_manager as manager
from transports import MCPError, call_bounded, decode, message_kind, process_env

HERE = Path(__file__).resolve().parent
EXPECTED_METHODS = ["initialize", "notifications/initialized", "ping", "tools/list", "tools/list"]


@contextlib.contextmanager
def http_server(style="json", fault=None, token=None):
    with DemoHTTP(0, style, fault, token) as server:
        t = threading.Thread(target=server.serve_forever, daemon=True)
        t.start()
        try:
            yield server
        finally:
            server.shutdown()
            t.join(timeout=2)


def stdio_config(fault=None):
    return {"transport": "stdio", "command": "@python",
            "args": [str(HERE / "demo_server.py")] + (["--fault", fault] if fault else []),
            "cwd": str(HERE), "env_allow": []}


def http_config(server, token=None):
    return {"transport": "http", "url": f"http://127.0.0.1:{server.server_port}/mcp",
            "local": True, "token_env": token}


class ManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = self.root / "servers.json"

    def config_file(self, servers):
        self.config.write_text(json.dumps({"version": 1, "servers": servers}), encoding="utf-8")

    def run_cli(self, *args):
        proc = subprocess.run([sys.executable, str(HERE / "mcp_manager.py"), "--config",
                               str(self.config), *args], capture_output=True, timeout=12)
        self.assertEqual(proc.stderr, b"")
        return json.loads(proc.stdout), proc.returncode

    def test_inspector_provenance(self):
        self.assertEqual(hashlib.sha256((HERE / "inspect_mcp.py").read_bytes()).hexdigest(),
                         "9b9db4ca69a0ced83ebde1b76fe1cb3262dfa6ce96216ea6200ce70e0fffd728")

    def test_stdio_real_process(self):
        report, code = manager.probe("demo", stdio_config())
        self.assertEqual(code, 0)
        self.assertTrue(report["connected"])
        self.assertEqual(report["pages"], 2)
        self.assertEqual(report["inspector"]["tool_count"], 2)
        self.assertEqual(report["inspector"]["findings"], [])
        self.assertEqual(report["authorization"], "not_granted")
        self.assertNotIn("demo_echo", json.dumps(report))

    def test_stdio_server_callback_is_declined(self):
        report, code = manager.probe("demo", stdio_config("callback"))
        self.assertEqual(code, 0)
        self.assertTrue(report["connected"])

    def test_stdio_wrong_id(self):
        report, code = manager.probe("demo", stdio_config("wrong-id"))
        self.assertEqual((code, report["error"]), (2, "response-id-mismatch"))

    def test_stdio_bad_json(self):
        report, code = manager.probe("demo", stdio_config("bad-json"))
        self.assertEqual((code, report["error"]), (2, "invalid-json"))
        self.assertNotIn("FIXTURE_SECRET", json.dumps(report))

    def test_stdio_overflow(self):
        report, code = manager.probe("demo", stdio_config("overflow"))
        self.assertEqual((code, report["error"]), (2, "invalid-json"))

    def test_stdio_large(self):
        report, code = manager.probe("demo", stdio_config("large"))
        self.assertEqual((code, report["error"]), (2, "invalid-message-size"))

    def test_stdio_timeout(self):
        start = time.monotonic()
        report, code = manager.probe("demo", stdio_config("timeout"), seconds=0.5)
        self.assertEqual((code, report["error"]), (2, "timeout"))
        self.assertLess(time.monotonic() - start, 3)

    def test_pagination_loop(self):
        report, code = manager.probe("demo", stdio_config("loop"))
        self.assertEqual((code, report["error"]), (2, "pagination-loop"))
        self.assertNotIn("inspector", report)

    def test_malformed_lists(self):
        for fault, expected in (("bad-cursor", "invalid-cursor"), ("missing-tools", "invalid-tool-list")):
            with self.subTest(fault=fault):
                report, code = manager.probe("demo", stdio_config(fault))
                self.assertEqual((code, report["error"]), (2, expected))

    def test_duplicate_tools(self):
        report, code = manager.probe("demo", stdio_config("duplicate"))
        self.assertEqual(code, 2)
        self.assertIn("duplicate-name", {f["code"] for f in report["inspector"]["findings"]})

    def test_annotation_review_no_echo(self):
        report, code = manager.probe("demo", stdio_config("unsafe"))
        self.assertEqual(code, 1)
        self.assertNotIn("FIXTURE_SECRET", json.dumps(report))
        self.assertEqual(report["inspector"]["authorization"], "not_granted")

    def test_unknown_protocol(self):
        report, code = manager.probe("demo", stdio_config("version"))
        self.assertEqual((code, report["error"]), (2, "unsupported-protocol-version"))

    def test_no_tools(self):
        report, code = manager.probe("demo", stdio_config("no-tools"))
        self.assertEqual(code, 0)
        self.assertFalse(report["capabilities"]["tools"])
        self.assertIsNone(report["inspector"])

    def test_http_json_and_session(self):
        with http_server() as server:
            report, code = manager.probe("http", http_config(server))
            self.assertEqual(code, 0)
            self.assertEqual(report["inspector"]["tool_count"], 2)
            self.assertEqual(server.demo.methods, EXPECTED_METHODS)
            self.assertTrue(server.deleted)
            for method, version, session, accept in server.seen_headers:
                self.assertIn("application/json", accept)
                self.assertIn("text/event-stream", accept)
                if method != "initialize":
                    self.assertEqual((version, session), ("2025-11-25", "demo-session"))

    def test_http_sse(self):
        with http_server("sse") as server:
            report, code = manager.probe("http", http_config(server))
            self.assertEqual(code, 0)
            self.assertEqual(report["pages"], 2)
            self.assertTrue(server.deleted)
            self.assertEqual(server.demo.methods, EXPECTED_METHODS)

    def test_http_token_env_and_no_echo(self):
        with http_server(token="TEST_TOKEN_ONLY") as server, patch.dict(os.environ, {"BHH_DEMO_TOKEN": "TEST_TOKEN_ONLY"}):
            report, code = manager.probe("http", http_config(server, "BHH_DEMO_TOKEN"))
            self.assertEqual(code, 0)
            self.assertNotIn("TEST_TOKEN_ONLY", json.dumps(report))
            self.assertTrue(server.deleted)
        with http_server(token="other") as server:
            report, code = manager.probe("http", http_config(server))
            self.assertEqual((code, report["error"]), (2, "http-auth"))

    def test_http_redirect_not_followed(self):
        with http_server(fault="redirect") as server:
            report, code = manager.probe("http", http_config(server))
            self.assertEqual((code, report["error"]), (2, "http-status"))
            self.assertEqual(server.demo.methods, [])

    def test_bounded_io_exception_classification(self):
        for exception, expected in ((TimeoutError("FIXTURE_SECRET"), "timeout"),
                                    (ConnectionResetError("FIXTURE_SECRET"), "transport-error")):
            with self.subTest(expected=expected):
                def fail():
                    raise exception
                with self.assertRaises(MCPError) as raised:
                    call_bounded(fail, time.monotonic() + 2)
                self.assertEqual(str(raised.exception), expected)

    def test_http_timeout(self):
        with http_server(fault="timeout") as server:
            start = time.monotonic()
            report, code = manager.probe("http", http_config(server), seconds=0.5)
            self.assertEqual((code, report["error"]), (2, "timeout"))
            self.assertLess(time.monotonic() - start, 3)

    def test_remote_requires_explicit_consent(self):
        self.config_file({"remote": {"transport": "http", "url": "https://example.invalid/mcp"}})
        report, code = self.run_cli("probe", "remote")
        self.assertEqual((code, report["error"]), (2, "remote-not-approved"))

    def test_config_rejects_bad_values(self):
        for spec in ({"transport": "http", "url": "http://example.invalid/mcp"},
                     {"transport": "http", "url": "https://u:p@example.invalid/mcp"},
                     {"transport": "http", "url": "https://example.invalid/mcp?token=FIXTURE_SECRET"},
                     {"transport": "stdio", "command": "x.cmd"},
                     {"transport": "stdio", "command": "python", "env": {"TOKEN": "FIXTURE_SECRET"}},
                     {"transport": "stdio", "command": "python", "args": "abc"},
                     {"transport": "bogus"}):
            with self.subTest(spec=spec):
                self.config_file({"test": spec})
                report, code = self.run_cli("list")
                self.assertEqual(code, 2)
                self.assertNotIn("FIXTURE_SECRET", json.dumps(report))

    def test_config_duplicate_and_oversize(self):
        for raw in (b'{"version":1,"version":1,"servers":{}}', b' ' * 65537):
            self.config.write_bytes(raw)
            report, code = self.run_cli("list")
            self.assertEqual((code, report["error"]), (2, "invalid-config"))

    def test_list_no_launch(self):
        self.config_file({"future": {"transport": "stdio", "command": "missing-executable"}})
        report, code = self.run_cli("list")
        self.assertEqual(code, 0)
        self.assertEqual(report["connections_opened"], 0)
        self.assertEqual(report["servers"], [{"alias": "future", "transport": "stdio"}])

    def test_environment_minimized(self):
        with patch.dict(os.environ, {"FIXTURE_SECRET": "yes", "FIXTURE_OPT_IN": "allowed"}):
            env = process_env(["FIXTURE_OPT_IN"])
            self.assertNotIn("FIXTURE_SECRET", env)
            self.assertEqual(env["FIXTURE_OPT_IN"], "allowed")

    def test_export_drift_and_no_overwrite(self):
        spec = stdio_config()
        self.config_file({"demo": spec})
        out = self.root / "snapshot.json"
        report, code = self.run_cli("probe", "demo", "--snapshot-out", str(out))
        self.assertEqual((code, report["error"]), (2, "raw-snapshot-confirmation-required"))
        self.assertFalse(out.exists())
        report, code = self.run_cli("probe", "demo", "--snapshot-out", str(out), "--allow-raw-snapshot")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.read_text())["tools"], TOOLS)
        content = out.read_bytes()
        report, code = self.run_cli("probe", "demo", "--snapshot-out", str(out), "--allow-raw-snapshot")
        self.assertEqual((code, report["error"]), (2, "snapshot-already-exists"))
        self.assertEqual(content, out.read_bytes())
        report, code = self.run_cli("probe", "demo", "--baseline", str(out))
        self.assertEqual((code, report["error"]), (2, "baseline-confirmation-required"))
        report, code = self.run_cli("probe", "demo", "--baseline", str(out), "--same-server")
        self.assertEqual(code, 0)
        self.assertFalse(any(report["inspector"]["drift"].values()))
        out.write_text(json.dumps({"tools": [TOOLS[0]]}), encoding="utf-8")
        report, code = self.run_cli("probe", "demo", "--baseline", str(out), "--same-server")
        self.assertEqual(code, 1)
        self.assertEqual(report["inspector"]["drift"]["added"], [1])

    def test_incomplete_baseline_blocked(self):
        self.config_file({"demo": stdio_config()})
        old = self.root / "old.json"
        old.write_text('{"tools":[],"nextCursor":"hidden"}')
        report, code = self.run_cli("probe", "demo", "--baseline", str(old), "--same-server")
        self.assertEqual((code, report["error"]), (2, "incomplete-baseline"))

    def test_response_id_property(self):
        rng = random.Random(20270101)
        for _ in range(256):
            expected = rng.randint(1, 1000)
            for identifier in (True, None, str(expected), expected + 1, [expected], float(expected)):
                with self.assertRaises(MCPError):
                    message_kind({"jsonrpc": "2.0", "id": identifier, "result": {}}, expected)
            self.assertEqual(message_kind({"jsonrpc": "2.0", "id": expected, "result": {}}, expected), "result")

    def test_reject_nonfinite_and_duplicate(self):
        for raw in (b'{"a":1e999}', b'{"a":1,"a":2}', b'{"x":NaN}', b'[]', b'{"x":-1e999}'):
            with self.assertRaises(MCPError):
                decode(raw)


if __name__ == "__main__":
    unittest.main()
