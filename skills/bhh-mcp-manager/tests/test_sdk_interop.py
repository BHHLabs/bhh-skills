"""Optional interoperability suite; install the Python MCP SDK only if desired."""
import importlib.util
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from mcp_manager import probe

SDK = importlib.util.find_spec("mcp") is not None


@unittest.skipUnless(SDK, "Optional MCP Python SDK is not installed")
class SDKInteropTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.marker = Path(self.tmp.name) / "called.txt"
        self.args = [str(ROOT / "tests" / "sdk_server.py"), "--marker", str(self.marker)]

    def assert_probe(self, cfg):
        report, code = probe("sdk", cfg, seconds=15)
        self.assertEqual(code, 0, report)
        self.assertEqual(report["inspector"]["tool_count"], 1)
        self.assertTrue(report["ping"])
        self.assertFalse(self.marker.exists(), "Manager unexpectedly called a tool")
        self.assertEqual(report["authorization"], "not_granted")

    def test_sdk_stdio(self):
        self.assert_probe({"transport": "stdio", "command": "@python", "args": self.args,
                           "cwd": str(ROOT), "env_allow": []})

    def http_case(self, json_response):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cmd = [sys.executable, *self.args, "--transport", "streamable-http", "--port", str(port)]
        if json_response:
            cmd.append("--json")
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            until = time.monotonic() + 10
            while time.monotonic() < until:
                if p.poll() is not None:
                    self.fail("SDK HTTP fixture terminated before listening")
                try:
                    with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                        break
                except OSError:
                    time.sleep(0.05)
            else:
                self.fail("SDK HTTP fixture not listening")
            self.assert_probe({"transport": "http", "url": f"http://127.0.0.1:{port}/mcp",
                               "local": True, "token_env": None})
        finally:
            if p.poll() is None:
                p.terminate()
            try:
                p.wait(timeout=2)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=2)

    def test_sdk_http_json(self):
        self.http_case(True)

    def test_sdk_http_sse(self):
        self.http_case(False)


if __name__ == "__main__":
    unittest.main()
