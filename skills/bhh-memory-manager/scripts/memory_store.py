#!/usr/bin/env python3
"""Small, local, versioned project memory. No network and no third-party packages."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from datetime import datetime, timezone

APPLICATION_ID = 0x42484831
SCHEMA_VERSION = 1
KINDS = ("fact", "decision", "preference", "task")
CONFIDENCE = ("unverified", "confirmed")
SCHEMA = """
CREATE TABLE memory (
    namespace TEXT NOT NULL,
    key TEXT NOT NULL,
    kind TEXT NOT NULL,
    content TEXT NOT NULL,
    source TEXT NOT NULL,
    source_revision TEXT NOT NULL,
    confidence TEXT NOT NULL,
    version INTEGER NOT NULL CHECK(version > 0),
    updated_at TEXT NOT NULL,
    expires_at TEXT,
    PRIMARY KEY(namespace, key)
);
CREATE TABLE revision_clock (
    singleton INTEGER PRIMARY KEY CHECK(singleton = 1),
    last_version INTEGER NOT NULL
);
INSERT INTO revision_clock(singleton, last_version) VALUES (1, 0);
"""


class MemoryError(ValueError):
    """Expected input, conflict, or storage error."""


def timestamp(value: str) -> str:
    try:
        result = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError as exc:
        raise MemoryError("expires-at must be an ISO 8601 timestamp with timezone") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise MemoryError("expires-at must include a timezone")
    try:
        return result.astimezone(timezone.utc).isoformat()
    except (ValueError, OverflowError) as exc:
        raise MemoryError("expires-at is outside the supported timestamp range") from exc


def identifier(value: str, field: str, limit: int) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1," + str(limit) + r"}", value):
        raise MemoryError(field + " must be a short identifier using letters, numbers, . _ : -")
    return value


def text_value(value: str, field: str, limit: int, allow_empty: bool = False) -> str:
    if not isinstance(value, str) or (not value.strip() and not allow_empty) or len(value) > limit:
        raise MemoryError(field + " is empty or too long")
    if "\x00" in value:
        raise MemoryError(field + " contains a NUL character")
    return value


def connect(path: Path, *, write: bool, create: bool = False) -> sqlite3.Connection:
    if path.is_symlink():
        raise MemoryError("database path must not be a symlink")
    created = False
    if create:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            created = True
        except FileExistsError:
            pass
    if not path.is_file():
        raise MemoryError("database does not exist; put creates it in an existing parent directory")
    uri = path.resolve().as_uri() + ("?mode=rw" if write else "?mode=ro")
    db = sqlite3.connect(uri, uri=True, timeout=5)
    db.row_factory = sqlite3.Row
    try:
        if created:
            db.executescript(
                "BEGIN IMMEDIATE;" + SCHEMA
                + f"PRAGMA application_id={APPLICATION_ID};"
                + f"PRAGMA user_version={SCHEMA_VERSION};COMMIT;"
            )
        app_id = db.execute("PRAGMA application_id").fetchone()[0]
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if app_id != APPLICATION_ID or version != SCHEMA_VERSION:
            raise MemoryError("file is not a supported BHH memory database")
        if write:
            db.execute("PRAGMA journal_mode=WAL")
        return db
    except Exception:
        db.close()
        raise


def as_record(row: sqlite3.Row, now: datetime) -> dict:
    record = dict(row)
    expiry = record["expires_at"]
    record["expired"] = bool(expiry and datetime.fromisoformat(expiry) <= now)
    return record


def execute(args: argparse.Namespace) -> dict:
    namespace = identifier(args.namespace, "namespace", 80)
    if hasattr(args, "key"):
        identifier(args.key, "key", 120)
    expected = getattr(args, "expected_version", None)
    if expected is not None and expected < 1:
        raise MemoryError("expected-version must be positive")
    now = datetime.now(timezone.utc)
    now_text = now.isoformat()
    payload = None
    if args.command == "put":
        if args.content_file:
            with Path(args.content_file).open("rb") as handle:
                raw = handle.read(80001)
            if len(raw) > 80000:
                raise MemoryError("content-file is too large")
            content = raw.decode("utf-8")
        else:
            content = args.content
        payload = (
            args.kind,
            text_value(content, "content", 20000),
            text_value(args.source, "source", 2048),
            text_value(args.source_revision, "source-revision", 512, True),
            args.confidence,
            now_text,
            timestamp(args.expires_at) if args.expires_at else None,
        )
    db = connect(Path(args.db).expanduser(), write=args.command in ("put", "forget"), create=args.command == "put")
    try:
        if args.command in ("put", "forget"):
            db.execute("BEGIN IMMEDIATE")
            old = db.execute(
                "SELECT version FROM memory WHERE namespace=? AND key=?", (namespace, args.key)
            ).fetchone()
            if old is None and expected is not None:
                raise MemoryError("record not found at the expected version")
            if old is not None and expected != old["version"]:
                raise MemoryError("version conflict; read current record before retrying")
            if args.command == "forget":
                if old is None:
                    raise MemoryError("record not found")
                db.execute("DELETE FROM memory WHERE namespace=? AND key=?", (namespace, args.key))
                db.commit()
                return {"status": "forgotten", "namespace": namespace, "key": args.key, "deleted_version": expected}
            kind, content, source, source_revision, confidence, updated, expiry = payload
            # A global persistent counter prevents a stale token becoming valid
            # again after a key is forgotten and later recreated (the ABA case).
            next_version = db.execute("SELECT last_version FROM revision_clock WHERE singleton=1").fetchone()[0] + 1
            db.execute("UPDATE revision_clock SET last_version=? WHERE singleton=1", (next_version,))
            db.execute(
                "INSERT INTO memory(namespace,key,kind,content,source,source_revision,confidence,version,updated_at,expires_at) "
                "VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(namespace,key) DO UPDATE SET "
                "kind=excluded.kind,content=excluded.content,source=excluded.source,source_revision=excluded.source_revision,"
                "confidence=excluded.confidence,version=excluded.version,updated_at=excluded.updated_at,expires_at=excluded.expires_at",
                (namespace, args.key, kind, content, source, source_revision, confidence, next_version, updated, expiry),
            )
            db.commit()
            return {"status": "saved", "namespace": namespace, "key": args.key, "version": next_version}
        if args.command == "get":
            row = db.execute("SELECT * FROM memory WHERE namespace=? AND key=?", (namespace, args.key)).fetchone()
            if row is None:
                raise MemoryError("record not found")
            record = as_record(row, now)
            if record["expired"] and not args.include_expired:
                raise MemoryError("record expired; use include-expired only for review")
            return {"record": record}
        rows = db.execute("SELECT * FROM memory WHERE namespace=? ORDER BY key", (namespace,)).fetchall()
        records = [as_record(row, now) for row in rows]
        if not args.include_expired:
            records = [record for record in records if not record["expired"]]
        return {"namespace": namespace, "records": records}
    except Exception:
        if db.in_transaction:
            db.rollback()
        raise
    finally:
        db.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, help="Explicit database path; parent directory must already exist")
    parser.add_argument("--namespace", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    put = commands.add_parser("put", help="Create a record or update the expected version")
    put.add_argument("--key", required=True)
    put.add_argument("--kind", choices=KINDS, required=True)
    body = put.add_mutually_exclusive_group(required=True)
    body.add_argument("--content")
    body.add_argument("--content-file")
    put.add_argument("--source", required=True)
    put.add_argument("--source-revision", default="")
    put.add_argument("--confidence", choices=CONFIDENCE, default="unverified")
    put.add_argument("--expires-at")
    put.add_argument("--expected-version", type=int)
    get = commands.add_parser("get")
    get.add_argument("--key", required=True)
    get.add_argument("--include-expired", action="store_true")
    listing = commands.add_parser("list")
    listing.add_argument("--include-expired", action="store_true")
    forget = commands.add_parser("forget")
    forget.add_argument("--key", required=True)
    forget.add_argument("--expected-version", type=int, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = execute(args)
    except (MemoryError, OSError, sqlite3.Error, UnicodeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
