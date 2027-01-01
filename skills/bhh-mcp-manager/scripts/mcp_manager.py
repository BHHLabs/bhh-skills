"""BHH MCP Manager Community: explicit, read-only MCP connection probes."""
import argparse
import ipaddress
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import time
from urllib.parse import urlsplit

import inspect_mcp as inspector
from transports import MCPError, StdioTransport, HttpTransport, decode

VERSION = "0.1.0"
SUPPORTED = ("2025-11-25", "2025-06-18", "2025-03-26")
MAX_CONFIG = 64 * 1024
MAX_SERVERS = 64
MAX_PAGES = 32
ALIAS = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
ENV = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,127}\Z")


def require(ok, code="invalid-config"):
    if not ok:
        raise MCPError(code)


def string(value, limit=4096):
    return isinstance(value, str) and 0 < len(value) <= limit and "\x00" not in value


def list_strings(value, limit, predicate):
    return isinstance(value, list) and len(value) <= limit and all(predicate(x) for x in value)


def read_config(path):
    p = Path(path)
    try:
        require(not p.is_symlink() and stat.S_ISREG(p.stat().st_mode))
        with p.open("rb") as src:
            require(stat.S_ISREG(os.fstat(src.fileno()).st_mode))
            raw = src.read(MAX_CONFIG + 1)
        require(len(raw) <= MAX_CONFIG)
        data = decode(raw)
    except (OSError, ValueError, MCPError):
        raise MCPError("invalid-config") from None
    require(set(data) == {"version", "servers"} and type(data["version"]) is int and data["version"] == 1)
    servers = data["servers"]
    require(isinstance(servers, dict) and 0 < len(servers) <= MAX_SERVERS)
    out = {}
    for alias, spec in servers.items():
        require(bool(ALIAS.fullmatch(alias)) and isinstance(spec, dict))
        transport = spec.get("transport")
        if transport == "stdio":
            require(set(spec) <= {"transport", "command", "args", "cwd", "env_allow"})
            command = spec.get("command")
            args = spec.get("args", [])
            env = spec.get("env_allow", [])
            cwd = spec.get("cwd", ".")
            require(string(command, 1024) and list_strings(args, 64, lambda x: isinstance(x, str) and len(x) <= 4096 and "\x00" not in x))
            require(string(cwd) and list_strings(env, 64, lambda x: isinstance(x, str) and bool(ENV.fullmatch(x))))
            require(len(set(env)) == len(env))
            # No shell or automatic package install; Windows .bat/.cmd can invoke shell implicitly.
            require(not command.lower().endswith((".bat", ".cmd", ".ps1")), "shell-command-not-supported")
            work = (p.parent / cwd).resolve()
            require(work.is_dir(), "invalid-working-directory")
            # Resolve explicitly relative executable paths against configured cwd.
            if command != "@python" and ("/" in command or "\\" in command):
                command = str((work / command).resolve())
            out[alias] = {"transport": transport, "command": command, "args": args,
                          "cwd": str(work), "env_allow": env}
        elif transport == "http":
            require(set(spec) <= {"transport", "url", "token_env"})
            url = spec.get("url")
            require(string(url, 2048) and all(33 <= ord(x) < 127 for x in url))
            try:
                u = urlsplit(url)
                host = u.hostname
                port = u.port
                require(u.scheme in ("http", "https") and bool(host) and not u.username and not u.password
                        and "@" not in u.netloc and not u.query and not u.fragment and not "\\" in url)
                try:
                    local = ipaddress.ip_address(host).is_loopback
                except ValueError:
                    local = False
                require(local or u.scheme == "https", "remote-requires-https")
                if port is not None:
                    require(1 <= port <= 65535)
            except ValueError:
                raise MCPError("invalid-config") from None
            token = spec.get("token_env")
            require(token is None or isinstance(token, str) and bool(ENV.fullmatch(token)))
            out[alias] = {"transport": transport, "url": url, "local": local, "token_env": token}
        else:
            raise MCPError("invalid-transport")
    return out


class Session:
    def __init__(self, transport, seconds):
        self.transport = transport
        self.deadline = time.monotonic() + seconds
        self.counter = 0

    def request(self, method, params=None):
        # Do not support tool execution, resource read, prompts/get, or arbitrary methods.
        require(method in ("initialize", "ping", "tools/list"), "method-not-supported")
        self.counter += 1
        msg = {"jsonrpc": "2.0", "id": self.counter, "method": method}
        if params is not None:
            msg["params"] = params
        return self.transport.exchange(msg, self.deadline)

    def initialize(self):
        result = self.request("initialize", {"protocolVersion": SUPPORTED[0],
                       "capabilities": {}, "clientInfo": {"name": "bhh-mcp-manager", "version": VERSION}})
        version = result.get("protocolVersion")
        require(version in SUPPORTED, "unsupported-protocol-version")
        capabilities = result.get("capabilities")
        info = result.get("serverInfo")
        require(isinstance(capabilities, dict) and isinstance(info, dict)
                and string(info.get("name")) and string(info.get("version")), "invalid-initialize")
        require(all(isinstance(capabilities[k], dict) for k in ("tools", "resources", "prompts") if k in capabilities), "invalid-initialize")
        self.transport.version = version
        self.transport.exchange({"jsonrpc": "2.0", "method": "notifications/initialized"}, self.deadline)
        return version, {k: k in capabilities for k in ("tools", "resources", "prompts")}

    def tools(self):
        tools, seen = [], set()
        cursor = None
        for page in range(1, MAX_PAGES + 1):
            result = self.request("tools/list", {} if cursor is None else {"cursor": cursor})
            require(isinstance(result.get("tools"), list), "invalid-tool-list")
            tools.extend(result["tools"])
            require(len(tools) <= inspector.MAX_TOOLS, "tool-limit")
            snapshot = {"tools": tools}
            # Bound combined pages to the Inspector's own file size.
            require(len(snapshot_bytes(snapshot)) <= inspector.MAX_BYTES, "snapshot-too-large")
            cursor = result.get("nextCursor")
            if "nextCursor" in result:
                require(isinstance(cursor, str) and len(cursor) <= 1024, "invalid-cursor")
            if not cursor:
                return snapshot, page
            require(cursor not in seen, "pagination-loop")
            seen.add(cursor)
        raise MCPError("page-limit")


def snapshot_bytes(snapshot):
    return json.dumps(snapshot, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode("ascii")


def write_snapshot(path, data):
    # Explicit, exclusive create: no overwrite, no follow existing symlinks.
    raw = snapshot_bytes(data)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
    except (OSError, ValueError):
        raise MCPError("snapshot-write-failed") from None


def probe(alias, config, seconds=15, allow_remote=False, baseline=None, snapshot_out=None):
    start = time.monotonic()
    stage = "connect"
    transport = None
    try:
        if config["transport"] == "http":
            require(config["local"] or allow_remote, "remote-not-approved")
            transport = HttpTransport(config)
        else:
            transport = StdioTransport(config)
        session = Session(transport, seconds)
        transport.start()
        stage = "initialize"
        version, caps = session.initialize()
        stage = "ping"
        session.request("ping")
        result = {"version": VERSION, "server": alias, "transport": config["transport"],
                  "connected": True, "protocol": version, "ping": True,
                  "capabilities": caps, "authorization": "not_granted"}
        if caps["tools"]:
            stage = "tools/list"
            snapshot, pages = session.tools()
            stage = "inspect"
            audit = inspector.report(snapshot, baseline)
            result.update(pages=pages, inspector=audit)
            if snapshot_out:
                stage = "export"
                write_snapshot(snapshot_out, snapshot)
                result["snapshot_written"] = True
            errors = any(f["severity"] == "error" for f in audit["findings"])
            review = bool(audit["findings"]) or bool(audit["drift"] and any(audit["drift"].values()))
            code = 2 if errors else int(review)
        else:
            require(baseline is None and snapshot_out is None, "tools-not-advertised")
            result["inspector"] = None
            code = 0
        result["elapsed_ms"] = round((time.monotonic() - start) * 1000)
        return result, code
    except (MCPError, OSError, ValueError, RecursionError, OverflowError) as exc:
        return {"version": VERSION, "server": alias, "status": "failed",
                "stage": stage, "error": str(exc) if isinstance(exc, MCPError) else "probe-failed",
                "authorization": "not_granted"}, 2
    finally:
        if transport:
            transport.close()


def cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, help="Explicit local configuration JSON")
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list", help="Validate and list aliases offline")
    check = sub.add_parser("probe", help="Open exactly one approved connection and inspect metadata")
    check.add_argument("server")
    check.add_argument("--timeout", type=float, default=15)
    check.add_argument("--allow-remote", action="store_true", help="Consent to the configured HTTPS endpoint")
    check.add_argument("--baseline", help="Previously approved redacted tools/list snapshot")
    check.add_argument("--same-server", action="store_true", help="Confirm same verified server and complete snapshots")
    check.add_argument("--snapshot-out", help="Exclusive new local raw snapshot file")
    check.add_argument("--allow-raw-snapshot", action="store_true", help="Acknowledge the raw file may contain secrets")
    args = parser.parse_args(argv)
    try:
        configs = read_config(args.config)
        if args.action == "list":
            result, code = {"version": VERSION, "servers": [
                {"alias": k, "transport": v["transport"]} for k, v in sorted(configs.items())],
                "connections_opened": 0}, 0
        else:
            require(args.server in configs, "unknown-server")
            require(math.isfinite(args.timeout) and 0.2 <= args.timeout <= 60, "invalid-timeout")
            require(bool(args.baseline) == args.same_server, "baseline-confirmation-required")
            require(bool(args.snapshot_out) == args.allow_raw_snapshot, "raw-snapshot-confirmation-required")
            baseline = None
            if args.baseline:
                try:
                    baseline = inspector.load(args.baseline)
                except (OSError, ValueError, UnicodeError, RecursionError, OverflowError):
                    raise MCPError("invalid-baseline") from None
                require(not baseline.get("nextCursor"), "incomplete-baseline")
            if args.snapshot_out:
                require(not os.path.lexists(args.snapshot_out), "snapshot-already-exists")
            result, code = probe(args.server, configs[args.server], args.timeout,
                                 args.allow_remote, baseline, args.snapshot_out)
    except (MCPError, OSError, ValueError, RuntimeError) as exc:
        error = str(exc) if isinstance(exc, MCPError) else "invalid-config"
        result, code = {"version": VERSION, "error": error, "authorization": "not_granted"}, 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(cli())
