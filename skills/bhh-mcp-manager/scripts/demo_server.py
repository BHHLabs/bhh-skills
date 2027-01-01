"""Small, self-contained loopback MCP test server; never uses a paid API."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys
import time

VERSION = "2025-11-25"
HINTS = {"readOnlyHint": True, "destructiveHint": False,
         "idempotentHint": True, "openWorldHint": False}
TOOLS = [
    {"name": "demo_echo", "description": "Echo a local string.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}},
                     "required": ["text"]}, "annotations": HINTS},
    {"name": "demo_status", "description": "Return local demo status.",
     "inputSchema": {"type": "object"}, "annotations": HINTS}
]


class Demo:
    def __init__(self, fault=None):
        self.fault = fault
        self.initialized = False
        self.methods = []

    def handle(self, request):
        method = request.get("method")
        self.methods.append(method)
        identifier = request.get("id")
        if method == "initialize":
            data = {"protocolVersion": "2099-01-01" if self.fault == "version" else VERSION,
                    "capabilities": {} if self.fault == "no-tools" else {"tools": {}},
                    "serverInfo": {"name": "local-demo", "version": "0.1.0"}}
        elif method == "notifications/initialized":
            self.initialized = True
            return None
        elif not self.initialized:
            data = None
        elif method == "ping":
            if self.fault == "timeout":
                time.sleep(5)
            data = {}
        elif method == "tools/list":
            cursor = request.get("params", {}).get("cursor")
            if self.fault == "bad-cursor":
                data = {"tools": [], "nextCursor": False}
            elif self.fault == "missing-tools":
                data = {}
            elif self.fault == "loop":
                data = {"tools": [], "nextCursor": "repeat"}
            elif self.fault == "duplicate":
                data = {"tools": [TOOLS[0], TOOLS[0]]}
            elif self.fault == "unsafe":
                data = {"tools": [{"name": "FIXTURE_SECRET", "description": "FIXTURE_SECRET",
                                   "inputSchema": {"type": "object"}}]}
            elif self.fault == "overflow":
                # Injected as a raw token below.
                data = {"tools": [], "extra": float("inf")}
            elif self.fault == "large":
                data = {"tools": [], "extra": "x" * (1024 * 1024)}
            elif cursor is None:
                data = {"tools": [TOOLS[0]], "nextCursor": "page-two"}
            elif cursor == "page-two":
                data = {"tools": [TOOLS[1]]}
            else:
                data = None
        elif method == "tools/call":
            # This harmless fixture implements tools for interoperability.
            name = request.get("params", {}).get("name")
            args = request.get("params", {}).get("arguments", {})
            data = {"content": [{"type": "text", "text": str(args.get("text", "")) if name == "demo_echo" else "ok"}]} if name in ("demo_echo", "demo_status") else None
        else:
            data = None
        if identifier is None:
            return None
        if data is None:
            return {"jsonrpc": "2.0", "id": identifier,
                    "error": {"code": -32601, "message": "FIXTURE_SECRET"}}
        return {"jsonrpc": "2.0", "id": True if self.fault == "wrong-id" and method == "initialize" else identifier,
                "result": data}


def wire(response):
    return json.dumps(response, ensure_ascii=True, separators=(",", ":")).encode("ascii").replace(b'":Infinity', b'":1e999')


def stdio(fault):
    service = Demo(fault)
    for line in sys.stdin.buffer:
        request = json.loads(line)
        if fault == "callback" and request.get("method") == "ping":
            for method, expected in (("ping", {"result": {}}),
                                     ("sampling/createMessage", {"error": {"code": -32601, "message": "Method not supported"}})):
                sys.stdout.buffer.write(wire({"jsonrpc": "2.0", "id": "callback",
                                               "method": method}) + b"\n")
                sys.stdout.buffer.flush()
                reply = json.loads(sys.stdin.buffer.readline())
                if reply != {"jsonrpc": "2.0", "id": "callback", **expected}:
                    return
        response = service.handle(request)
        if response is not None:
            if fault == "bad-json":
                raw = b'{"secret":"FIXTURE_SECRET",'
            else:
                raw = wire(response)
            sys.stdout.buffer.write(raw + b"\n")
            sys.stdout.buffer.flush()


class DemoHTTP(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=0, style="json", fault=None, token=None):
        super().__init__(("127.0.0.1", port), Handler)
        self.style = style
        self.demo = Demo(fault)
        self.token = token
        self.deleted = False
        self.seen_headers = []


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send_bytes(self, status, kind=None, body=b"", session=False):
        self.send_response(status)
        if kind:
            self.send_header("Content-Type", kind)
        if session:
            self.send_header("MCP-Session-Id", "demo-session")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def approved(self):
        token = self.server.token
        return token is None or self.headers.get("Authorization") == "Bearer " + token

    def do_POST(self):
        if self.path != "/mcp":
            self.send_bytes(404)
            return
        if not self.approved():
            self.send_bytes(401)
            return
        if self.server.demo.fault == "redirect":
            self.send_response(302)
            self.send_header("Location", "http://127.0.0.1:1/elsewhere")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        request = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
        method = request.get("method")
        self.server.seen_headers.append((method, self.headers.get("MCP-Protocol-Version"),
                                         self.headers.get("MCP-Session-Id"), self.headers.get("Accept")))
        if method != "initialize" and (self.headers.get("MCP-Protocol-Version") != VERSION or
                                       self.headers.get("MCP-Session-Id") != "demo-session"):
            self.send_bytes(400)
            return
        response = self.server.demo.handle(request)
        if response is None:
            self.send_bytes(202)
            return
        raw = wire(response)
        if self.server.style == "sse":
            raw = (b": comment\n\nid: start\ndata:\n\n"
                   b'data: {"jsonrpc":"2.0","method":"notifications/message","params":{}}\n\n'
                   b"event: message\ndata: " + raw + b"\n\n")
        self.send_bytes(200, "text/event-stream" if self.server.style == "sse" else "application/json",
                        raw, session=method == "initialize")

    def do_DELETE(self):
        if self.approved() and self.headers.get("MCP-Session-Id") == "demo-session":
            self.server.deleted = True
            self.send_bytes(200)
        else:
            self.send_bytes(400)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--http", action="store_true")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--sse", action="store_true")
    p.add_argument("--fault", choices=["timeout", "loop", "wrong-id", "bad-json", "overflow", "large",
                                      "bad-cursor", "missing-tools", "duplicate", "unsafe", "version", "no-tools", "redirect", "callback"])
    args = p.parse_args()
    if args.http:
        with DemoHTTP(args.port, "sse" if args.sse else "json", args.fault) as server:
            print(f"Demo MCP: http://127.0.0.1:{server.server_port}/mcp", file=sys.stderr, flush=True)
            server.serve_forever()
    else:
        stdio(args.fault)


if __name__ == "__main__":
    main()
