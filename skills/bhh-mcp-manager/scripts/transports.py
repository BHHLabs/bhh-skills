"""Bounded, explicit MCP 2025.x transport adapters. No tool calls."""
import http.client
import io
import json
import os
import queue
import re
import ssl
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit
from inspect_mcp import unique, finite_float, reject_constant

MAX_MESSAGE = 1024 * 1024
MAX_MESSAGES = 128
MAX_REQUEST = 8192


class MCPError(Exception):
    """A fixed public error code, never a raw remote exception."""


def remaining(deadline):
    left = deadline - time.monotonic()
    if left <= 0:
        raise MCPError("timeout")
    return left


def decode(raw):
    if not raw or len(raw) > MAX_MESSAGE:
        raise MCPError("invalid-message-size")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                          parse_constant=reject_constant, parse_float=finite_float)
    except (ValueError, UnicodeError, RecursionError, OverflowError):
        raise MCPError("invalid-json") from None
    if not isinstance(data, dict):
        raise MCPError("invalid-jsonrpc")
    return data


def encode(msg):
    raw = json.dumps(msg, ensure_ascii=True, allow_nan=False,
                     separators=(",", ":")).encode("ascii")
    if len(raw) > MAX_REQUEST:
        raise MCPError("request-too-large")
    return raw


def message_kind(msg, expected):
    if msg.get("jsonrpc") != "2.0":
        raise MCPError("invalid-jsonrpc")
    if "method" in msg:
        if not isinstance(msg["method"], str) or "result" in msg or "error" in msg:
            raise MCPError("invalid-jsonrpc")
        if "id" not in msg:
            return "notification"
        if type(msg["id"]) not in (int, str):
            raise MCPError("invalid-jsonrpc")
        return "request"
    if type(msg.get("id")) is not int or msg["id"] != expected:
        raise MCPError("response-id-mismatch")
    if "error" in msg and "result" not in msg:
        raise MCPError("rpc-error")
    if "error" in msg or "result" not in msg or not isinstance(msg["result"], dict):
        raise MCPError("invalid-jsonrpc")
    return "result"


def call_bounded(fn, deadline, abort=None):
    """Bound wall-clock waiting even if a worker is blocked on I/O."""
    result = queue.Queue(1)
    def work():
        try:
            result.put((True, fn()))
        except Exception as exc:
            result.put((False, exc))
    wait = remaining(deadline)
    threading.Thread(target=work, daemon=True).start()
    try:
        ok, value = result.get(timeout=wait)
    except queue.Empty:
        if abort:
            # Closing a socket/file can itself block; do not extend the deadline.
            threading.Thread(target=abort, daemon=True).start()
        raise MCPError("timeout") from None
    if not ok:
        if isinstance(value, MCPError):
            raise value
        # Socket timeouts can reach the worker before the queue's deadline.
        if isinstance(value, TimeoutError):
            raise MCPError("timeout") from None
        raise MCPError("transport-error") from None
    return value


def process_env(names):
    # No wholesale inheritance of application tokens or API keys.
    safe = ("PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "WINDIR", "TEMP",
            "TMP", "TMPDIR", "PREFIX", "LANG", "LC_ALL", "APPDATA", "LOCALAPPDATA")
    return {name: os.environ[name] for name in (*safe, *names) if name in os.environ}


class StdioTransport:
    def __init__(self, config):
        self.config = config
        self.process = None
        self.messages = queue.Queue(16)
        self.stopping = threading.Event()
        self.version = None

    def start(self):
        spec = self.config
        command = sys.executable if spec["command"] == "@python" else spec["command"]
        try:
            self.process = subprocess.Popen([command, *spec["args"]],
                                            cwd=spec["cwd"], env=process_env(spec["env_allow"]),
                                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.DEVNULL, shell=False, bufsize=0)
        except (OSError, ValueError):
            raise MCPError("launch-failed") from None
        threading.Thread(target=self._read, daemon=True).start()

    def _offer(self, value):
        while not self.stopping.is_set():
            try:
                self.messages.put(value, timeout=0.1)
                return
            except queue.Full:
                pass

    def _read(self):
        try:
            # Buffer only the reader; stdin remains unbuffered for complete writes.
            with io.BufferedReader(self.process.stdout, buffer_size=8192) as stream:
                while not self.stopping.is_set():
                    line = stream.readline(MAX_MESSAGE + 2)
                    if not line:
                        self._offer(MCPError("server-closed"))
                        return
                    if len(line) > MAX_MESSAGE + 1 or not line.endswith(b"\n"):
                        self._offer(MCPError("invalid-message-size"))
                        return
                    self._offer(decode(line.rstrip(b"\r\n")))
        except MCPError as exc:
            self._offer(exc)
        except (OSError, ValueError):
            self._offer(MCPError("transport-error"))

    def _write(self, msg, deadline):
        raw = encode(msg) + b"\n"
        def send():
            # A raw pipe write can be short.
            view = memoryview(raw)
            while view:
                n = self.process.stdin.write(view)
                if not n:
                    raise MCPError("server-closed")
                view = view[n:]
        call_bounded(send, deadline)

    def exchange(self, msg, deadline):
        self._write(msg, deadline)
        expected = msg.get("id")
        if expected is None:
            return None
        for _ in range(MAX_MESSAGES):
            try:
                received = self.messages.get(timeout=remaining(deadline))
            except queue.Empty:
                raise MCPError("timeout") from None
            if isinstance(received, MCPError):
                raise received
            kind = message_kind(received, expected)
            if kind == "result":
                return received["result"]
            if kind == "request":
                # Respond to protocol pings; decline all server callbacks.
                response = {"jsonrpc": "2.0", "id": received["id"]}
                if received["method"] == "ping":
                    response["result"] = {}
                else:
                    response["error"] = {"code": -32601, "message": "Method not supported"}
                self._write(response, deadline)
        raise MCPError("message-limit")

    def close(self):
        self.stopping.set()
        p = self.process
        if p is None:
            return
        try:
            p.stdin.close()
            try:
                p.wait(timeout=0.3)
            except subprocess.TimeoutExpired:
                p.terminate()
                try:
                    p.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=0.5)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
        finally:
            if p.poll() is None:
                try:
                    p.kill()
                    p.wait(timeout=0.5)
                except (OSError, subprocess.TimeoutExpired):
                    return
            try:
                p.stdout.close()
            except (OSError, ValueError):
                pass


class HttpTransport:
    def __init__(self, config):
        self.url = urlsplit(config["url"])
        self.token = None
        name = config.get("token_env")
        if name:
            self.token = os.environ.get(name)
            if not self.token or len(self.token) > 8192 or not re.fullmatch(r"[!-~]+", self.token):
                raise MCPError("missing-or-invalid-token")
        self.version = None
        self.session = None

    def start(self):
        pass

    def _headers(self):
        headers = {"Accept": "application/json, text/event-stream",
                   "Content-Type": "application/json", "Accept-Encoding": "identity"}
        if self.version:
            headers["MCP-Protocol-Version"] = self.version
        if self.session:
            headers["MCP-Session-Id"] = self.session
        if self.token:
            headers["Authorization"] = "Bearer " + self.token
        return headers

    def _connection(self, deadline):
        if self.url.scheme == "https":
            return http.client.HTTPSConnection(self.url.hostname, self.url.port,
                                               timeout=remaining(deadline),
                                               context=ssl.create_default_context())
        return http.client.HTTPConnection(self.url.hostname, self.url.port,
                                          timeout=remaining(deadline))

    def _sse(self, response, expected, deadline):
        chunks, size, count = [], 0, 0
        while True:
            remaining(deadline)
            line = response.readline(MAX_MESSAGE + 2)
            if not line:
                raise MCPError("stream-ended")
            size += len(line)
            if size > MAX_MESSAGE:
                raise MCPError("invalid-message-size")
            line = line.rstrip(b"\r\n")
            if not line:
                if chunks:
                    payload = b"\n".join(chunks)
                    chunks = []
                    if payload:
                        msg = decode(payload)
                        kind = message_kind(msg, expected)
                        if kind == "result":
                            return msg["result"]
                        if kind == "request":
                            # Unsupported server callback: fail closed instead of executing it.
                            raise MCPError("http-server-callback-unsupported")
                        count += 1
                        if count >= MAX_MESSAGES:
                            raise MCPError("message-limit")
            elif line.startswith(b"data:"):
                data = line[5:]
                chunks.append(data[1:] if data.startswith(b" ") else data)
            # Comments, event, retry and id fields do not carry executable data.

    def exchange(self, msg, deadline):
        conn = self._connection(deadline)
        expected = msg.get("id")
        is_init = msg.get("method") == "initialize"
        headers = self._headers()
        def work():
            try:
                conn.request("POST", self.url.path or "/", body=encode(msg), headers=headers)
                with conn.getresponse() as response:
                    status = response.status
                    if status == 401 or status == 403:
                        raise MCPError("http-auth")
                    if status == 404 and self.session:
                        raise MCPError("session-expired")
                    if expected is None:
                        if status != 202:
                            raise MCPError("notification-rejected")
                        return None
                    if status != 200:
                        raise MCPError("http-status")
                    if is_init:
                        sessions = response.headers.get_all("MCP-Session-Id") or []
                        if len(sessions) > 1:
                            raise MCPError("invalid-session")
                        if sessions:
                            session = sessions[0]
                            if not re.fullmatch(r"[!-~]{1,512}", session):
                                raise MCPError("invalid-session")
                            self.session = session
                    if response.headers.get("Content-Encoding", "identity").lower() != "identity":
                        raise MCPError("unsupported-content-encoding")
                    kind = response.headers.get_content_type()
                    if kind == "application/json":
                        data = decode(response.read(MAX_MESSAGE + 1))
                        if message_kind(data, expected) != "result":
                            raise MCPError("invalid-jsonrpc")
                        return data["result"]
                    if kind == "text/event-stream":
                        return self._sse(response, expected, deadline)
                    raise MCPError("unsupported-content-type")
            finally:
                conn.close()
        return call_bounded(work, deadline, conn.close)

    def close(self):
        # Best-effort session termination at the same explicit endpoint. Never retry.
        if not self.session or not self.version:
            return
        deadline = time.monotonic() + 1.0
        try:
            conn = self._connection(deadline)
            def work():
                try:
                    conn.request("DELETE", self.url.path or "/", headers=self._headers())
                    with conn.getresponse():
                        pass
                finally:
                    conn.close()
            call_bounded(work, deadline, conn.close)
        except MCPError:
            pass
