#!/usr/bin/env python3
"""Copy selected BHH skills to an explicit local destination; preview by default.

Python 3.10+, standard library only. This installer never executes skill code,
downloads dependencies, changes agent permissions, or replaces existing skills.
Use only on a trusted repository and a destination you control.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import sys

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "runtime", "logs", "data", ".local"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".db", ".sqlite", ".sqlite3", ".log", ".tmp", ".bak"}


class PackError(ValueError):
    """An invalid manifest, unsafe path, or installation conflict."""


def load_manifest(repo: Path) -> list[dict]:
    manifest = repo / "agent-chatbot-pack.json"
    if manifest.is_symlink():
        raise PackError("Manifest must not be a symlink.")
    try:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise PackError(f"Cannot read manifest: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("skills"), list) or not payload["skills"]:
        raise PackError("Manifest must contain a non-empty skills array.")
    seen = set()
    for entry in payload["skills"]:
        if not isinstance(entry, dict):
            raise PackError("Each manifest skill must be an object.")
        name = entry.get("name")
        if not isinstance(name, str) or not NAME.fullmatch(name) or len(name) > 64:
            raise PackError(f"Invalid skill name: {name!r}")
        if name in seen:
            raise PackError(f"Duplicate skill: {name}")
        seen.add(name)
        if entry.get("path") != f"skills/{name}":
            raise PackError(f"Skill path must be skills/{name}.")
    return payload["skills"]


def reject_symlink_ancestors(path: Path) -> None:
    """Reject existing links before resolving a caller-selected destination."""
    for part in (path, *path.parents):
        if part.is_symlink():
            raise PackError(f"Symlink path is not supported: {part}")


def inspect_source(source: Path, repo: Path) -> None:
    if not source.is_dir() or not (source / "SKILL.md").is_file():
        raise PackError(f"Missing skill directory or SKILL.md: {source}")
    for part in (source, source.parent):
        if part.is_symlink():
            raise PackError(f"Symlink source is not supported: {part}")
    try:
        source.resolve().relative_to(repo.resolve())
    except ValueError as exc:
        raise PackError(f"Source escapes repository: {source}") from exc
    for directory, dirs, files in os.walk(source, followlinks=False):
        for name in dirs + files:
            child = Path(directory) / name
            if child.is_symlink():
                raise PackError(f"Symlink inside skill is not supported: {child}")
            if not child.is_dir() and not child.is_file():
                raise PackError(f"Special files are not supported: {child}")


def excluded_files(directory: str, names: list[str]) -> set[str]:
    ignored = set()
    for name in names:
        item = Path(directory) / name
        if (item.is_dir() and name in SKIP_DIRS) or item.suffix.lower() in SKIP_SUFFIXES:
            ignored.add(name)
        elif name == ".env" or name.startswith(".env."):
            ignored.add(name)
        elif name.endswith((".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm", ".sqlite3-wal", ".sqlite3-shm")):
            ignored.add(name)
    return ignored


def make_plan(repo: Path, destination: Path, selected: list[str] | None = None) -> list[tuple[Path, Path]]:
    entries = load_manifest(repo)
    by_name = {entry["name"]: entry for entry in entries}
    names = list(dict.fromkeys(selected)) if selected else list(by_name)
    unknown = [name for name in names if name not in by_name]
    if unknown:
        raise PackError("Unknown skills: " + ", ".join(unknown))
    destination = destination.expanduser().absolute()
    reject_symlink_ancestors(destination)
    if destination.exists() and not destination.is_dir():
        raise PackError(f"Destination must be a directory: {destination}")
    result = []
    for name in names:
        source = repo / by_name[name]["path"]
        inspect_source(source, repo)
        target = destination / name
        if target.exists() or target.is_symlink():
            raise PackError(f"Destination already exists; nothing will be replaced: {target}")
        if destination.resolve() == source.resolve() or source.resolve() in destination.resolve().parents:
            raise PackError(f"Destination cannot be inside a source skill: {destination}")
        result.append((source, target))
    return result


def install(plan: list[tuple[Path, Path]]) -> None:
    """Reserve each target exclusively; remove only our copies on failure.

    Preflight is separate. No guarantee is made against hostile concurrent
    changes to the local filesystem; use a directory owned by the caller.
    """
    owned = []
    try:
        for source, target in plan:
            reject_symlink_ancestors(target.parent)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.mkdir()  # Exclusive: an existing target is never overwritten.
            owned.append(target)
            shutil.copytree(source, target, dirs_exist_ok=True, ignore=excluded_files)
    except (OSError, shutil.Error, PackError) as exc:
        for target in reversed(owned):
            if target.is_dir() and not target.is_symlink():
                shutil.rmtree(target)
        raise PackError(f"Installation failed; newly created skill copies were rolled back: {exc}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1], help="Repository containing agent-chatbot-pack.json")
    parser.add_argument("--list", action="store_true", help="List available skills without writing files")
    parser.add_argument("--skill", action="append", help="Skill name; repeat to select several (default: all)")
    parser.add_argument("--dest", type=Path, help="Explicit skill directory supported by your agent")
    parser.add_argument("--apply", action="store_true", help="Copy files after successful preflight; otherwise preview only")
    args = parser.parse_args(argv)
    try:
        repo = args.repo_root.expanduser().resolve(strict=True)
        if args.list:
            if args.apply:
                raise PackError("--list cannot be combined with --apply.")
            for entry in load_manifest(repo):
                print(f"{entry['name']}: {entry.get('summary', '')}")
            return 0
        if args.dest is None:
            raise PackError("--dest is required for a preview or installation.")
        plan = make_plan(repo, args.dest, args.skill)
        print("INSTALL" if args.apply else "PREVIEW — no files will be written")
        for source, target in plan:
            print(f"{source} -> {target}")
        if args.apply:
            install(plan)
            print(f"Copied {len(plan)} skill(s). Verify discovery in your agent; no runtime was started.")
        else:
            print("Add --apply to copy the listed skills. Existing targets are never replaced.")
        return 0
    except (PackError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
