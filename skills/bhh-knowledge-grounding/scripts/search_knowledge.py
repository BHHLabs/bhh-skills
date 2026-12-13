#!/usr/bin/env python3
"""Read-only keyword search for explicit, caller-authorized JSON records.

This CLI is not an authentication boundary. A server must supply scopes from its
trusted authorization context, never from an end user's prompt.
"""

from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import unicodedata

MAX_BYTES = 5 * 1024 * 1024
MAX_RECORDS = 10_000
SCOPE_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9:._-]{0,127}\Z")
TOKEN_RE = re.compile(r"[^\W_]+", flags=re.UNICODE)
REQUIRED = {"id", "source", "content", "updated_at", "access_scope"}
OPTIONAL = {"title", "version", "section"}
LIMITS = {"id": 128, "source": 2048, "content": 50_000, "updated_at": 64,
          "access_scope": 128, "title": 256, "version": 128, "section": 256}


def _reject_constant(value: str) -> None:
    raise ValueError("JSON contains a non-finite number")


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("JSON contains duplicate object keys")
        result[key] = value
    return result


def load_knowledge(path: Path) -> list[dict]:
    """Validate the complete file without opening any referenced source."""
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Knowledge file exceeds 5 MiB")
    data = json.loads(raw.decode("utf-8-sig"), parse_constant=_reject_constant,
                      object_pairs_hook=_unique_object)
    if not isinstance(data, dict) or data.get("schema_version") != "1.0":
        raise ValueError("Expected object with schema_version '1.0'")
    if set(data) - {"schema_version", "records", "example_only"}:
        raise ValueError("Unknown top-level fields")
    if "example_only" in data and not isinstance(data["example_only"], bool):
        raise ValueError("example_only must be boolean")
    records = data.get("records")
    if not isinstance(records, list) or len(records) > MAX_RECORDS:
        raise ValueError("records must be an array with at most 10000 records")
    ids = set()
    for index, record in enumerate(records):
        prefix = f"Record {index}"
        if not isinstance(record, dict) or not REQUIRED <= set(record):
            raise ValueError(prefix + " is missing required fields")
        if set(record) - REQUIRED - OPTIONAL:
            raise ValueError(prefix + " contains unsupported fields")
        for field, value in record.items():
            if not isinstance(value, str) or not value.strip() or len(value) > LIMITS[field]:
                raise ValueError(prefix + f" has invalid {field}")
        if record["id"] != record["id"].strip() or record["id"] in ids:
            raise ValueError(prefix + " has a duplicate or padded id")
        ids.add(record["id"])
        if not SCOPE_RE.fullmatch(record["access_scope"]):
            raise ValueError(prefix + " has invalid access_scope")
        try:
            updated = datetime.fromisoformat(record["updated_at"].replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(prefix + " has invalid updated_at") from None
        if updated.tzinfo is None or updated.utcoffset() is None:
            raise ValueError(prefix + " updated_at requires a timezone")
    return records


def tokens(text: str) -> set[str]:
    return set(TOKEN_RE.findall(unicodedata.normalize("NFC", text).casefold()))


def excerpt(content: str, query_tokens: set[str]) -> tuple[str, bool]:
    """Return an unchanged NFC excerpt centered near its first matching token."""
    normalized = unicodedata.normalize("NFC", content)
    first = next((m.start() for m in TOKEN_RE.finditer(normalized)
                  if m.group().casefold() in query_tokens), 0)
    start = max(0, first - 80)
    end = min(len(normalized), start + 600)
    return normalized[start:end], start > 0 or end < len(normalized)


def search_records(records: list[dict], query: str,
                   scopes: list[str] | None = None, limit: int = 5) -> dict:
    if not isinstance(query, str) or not query.strip() or len(query) > 1000:
        raise ValueError("query must contain 1-1000 characters")
    query_tokens = tokens(query)
    if not query_tokens:
        raise ValueError("query must contain letters or numbers")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 50:
        raise ValueError("limit must be between 1 and 50")
    allowed = {"public"}
    for scope in scopes or []:
        if not isinstance(scope, str) or not SCOPE_RE.fullmatch(scope):
            raise ValueError("Invalid scope; exact labels are required")
        allowed.add(scope)
    ranked = []
    for record in records:
        # Filter before scoring or returning any document fields.
        if record["access_scope"] not in allowed:
            continue
        matched = query_tokens & tokens(record.get("title", "") + " " + record["content"])
        if not matched:
            continue
        text, truncated = excerpt(record["content"], query_tokens)
        match = {key: record[key] for key in
                 ("id", "source", "updated_at", "access_scope", "title", "version", "section")
                 if key in record}
        match.update(excerpt=text, excerpt_truncated=truncated,
                     matched_terms=sorted(matched), match_ratio=len(matched) / len(query_tokens))
        ranked.append(match)
    ranked.sort(key=lambda item: (-item["match_ratio"], item["id"]))
    matches = ranked[:limit]
    return {"query": query, "allowed_scopes": sorted(allowed),
            "count": len(matches), "matches": matches}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("knowledge", type=Path, help="Authorized UTF-8 JSON file")
    parser.add_argument("--query", required=True, help="Keyword query; Vietnamese accents are retained")
    parser.add_argument("--scope", action="append", default=[], help="Additional caller-authorized exact scope")
    parser.add_argument("--limit", type=int, default=5, help="Maximum returned matches, 1-50")
    args = parser.parse_args(argv)
    try:
        result = search_records(load_knowledge(args.knowledge), args.query, args.scope, args.limit)
    except (OSError, UnicodeError, ValueError, RecursionError):
        # Do not echo document content, paths or parser excerpts in a shared log.
        print("Invalid knowledge input or query. Check the documented schema, file access and arguments.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
