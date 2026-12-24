#!/usr/bin/env python3
"""Statically validate BHH pack metadata and bundled references.

Requires Python 3.10+ and PyYAML. This checks structure, not model behavior,
security certification, compatibility with every agent, or real tool execution.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from install_agent_pack import PackError, load_manifest

try:
    import yaml
except ImportError:
    yaml = None

FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", re.DOTALL)
LINK = re.compile(r"\[[^\]\n]*\]\(([^)\n]+)\)")
REFERENCE = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(\S+)", re.MULTILINE)
FENCES = re.compile(r"^\s*(`{3,}|~{3,}).*$")


def yaml_mapping(text: str) -> dict:
    if yaml is None:
        raise ValueError("PyYAML is required; install the repository's development requirements.")

    class UniqueLoader(yaml.SafeLoader):
        pass

    def mapping(loader, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = loader.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError("YAML contains a non-string or duplicate mapping key.")
            result[key] = loader.construct_object(value_node, deep=deep)
        return result

    UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, mapping)
    try:
        parsed = yaml.load(text, Loader=UniqueLoader)
    except yaml.YAMLError as exc:
        raise ValueError("Malformed YAML.") from exc
    if not isinstance(parsed, dict):
        raise ValueError("YAML document must be a mapping.")
    return parsed


def without_code_fences(text: str) -> str:
    result = []
    active = None
    for line in text.splitlines():
        match = FENCES.match(line)
        if match:
            marker = match.group(1)
            if active is None:
                active = marker
            elif marker[0] == active[0] and len(marker) >= len(active):
                active = None
            continue
        if active is None:
            result.append(line)
    return "\n".join(result)


def local_link_errors(markdown: Path, skill: Path) -> list[str]:
    errors = []
    text = without_code_fences(markdown.read_text(encoding="utf-8"))
    targets = LINK.findall(text) + REFERENCE.findall(text)
    for raw in targets:
        raw = raw.strip()
        target = raw[1:raw.find(">")] if raw.startswith("<") and ">" in raw else raw.split()[0] if raw else ""
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        path_text = unquote(parsed.path)
        if "\\" in path_text:
            errors.append(f"{markdown.name}: use portable forward slashes in local reference {target!r}")
            continue
        reference = markdown.parent / path_text
        try:
            reference.resolve().relative_to(skill.resolve())
        except ValueError:
            errors.append(f"{markdown.name}: local reference escapes the skill: {target!r}")
            continue
        if not reference.exists():
            errors.append(f"{markdown.name}: missing local reference: {target!r}")
    return errors


def unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key.")
        result[key] = value
    return result


def validate_skill_header(text: str, expected_name: str) -> list[str]:
    """Validate the portable name/description/metadata subset of Agent Skills."""
    match = FRONTMATTER.match(text)
    if not match:
        return ["SKILL.md must begin with YAML frontmatter."]
    try:
        data = yaml_mapping(match.group(1))
    except ValueError as exc:
        return [f"SKILL.md: {exc}"]
    errors = []
    if not {"name", "description"} <= set(data) or set(data) - {"name", "description", "metadata"}:
        errors.append("Frontmatter requires name and description; only optional metadata is supported by this pack.")
    name = data.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != expected_name:
        errors.append("Frontmatter name must be a valid skill name matching the directory/manifest.")
    description = data.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        errors.append("Description must contain 1–1024 characters.")
    if "metadata" in data:
        metadata = data["metadata"]
        if not isinstance(metadata, dict) or any(not isinstance(k, str) or not isinstance(v, str) for k, v in metadata.items()):
            errors.append("Optional metadata must be a mapping of string keys to string values.")
    return errors


def validate_skill(skill: Path, expected_name: str) -> list[str]:
    errors = []
    skill_md = skill / "SKILL.md"
    if not skill.is_dir() or not skill_md.is_file():
        return ["Missing skill directory or SKILL.md."]
    try:
        text = skill_md.read_text(encoding="utf-8")
        errors.extend(validate_skill_header(text, expected_name))
        if len(text.splitlines()) >= 500:
            errors.append("SKILL.md must be shorter than 500 lines.")
        if re.search(r"\bTODO\b|\[Describe\b|\[Add instructions", text):
            errors.append("SKILL.md contains unfinished initializer placeholders.")

        ui_path = skill / "agents" / "openai.yaml"
        if not ui_path.is_file():
            errors.append("Missing agents/openai.yaml.")
        else:
            try:
                metadata = yaml_mapping(ui_path.read_text(encoding="utf-8"))
                interface = metadata.get("interface")
                if not isinstance(interface, dict):
                    errors.append("openai.yaml must contain an interface mapping.")
                else:
                    title = interface.get("display_name")
                    if not isinstance(title, str) or not title.strip():
                        errors.append("UI display_name is required.")
                    short = interface.get("short_description")
                    if not isinstance(short, str) or not 25 <= len(short) <= 64:
                        errors.append("UI short_description must be 25–64 characters.")
                    prompt = interface.get("default_prompt")
                    pattern = r"\$" + re.escape(expected_name) + r"(?![a-z0-9-])"
                    if not isinstance(prompt, str) or not re.search(pattern, prompt):
                        errors.append("UI default_prompt must mention $" + expected_name + ".")
            except ValueError as exc:
                errors.append(f"openai.yaml: {exc}")

        for item in skill.rglob("*"):
            if item.is_symlink():
                errors.append(f"Symlink is not a portable bundled resource: {item.relative_to(skill)}")
                continue
            if item.is_file() and item.suffix.lower() == ".md":
                errors.extend(local_link_errors(item, skill))
            elif item.is_file() and item.suffix.lower() == ".json":
                try:
                    json.loads(item.read_text(encoding="utf-8"), object_pairs_hook=unique_json)
                except (ValueError, UnicodeError):
                    errors.append(f"Invalid or duplicate-key JSON: {item.relative_to(skill)}")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"Cannot validate files: {exc}")
    return errors


def validate_pack(repo: Path, skills_root: Path | None = None) -> dict[str, list[str]]:
    entries = load_manifest(repo)
    result = {}
    for entry in entries:
        skill = skills_root / entry["name"] if skills_root else repo / entry["path"]
        result[entry["name"]] = validate_skill(skill, entry["name"])
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--skills-root", type=Path, help="Override source skill parent; use canonical skills while authoring")
    args = parser.parse_args(argv)
    if yaml is None:
        print("ERROR: PyYAML is required. Install the repository's development requirements.", file=sys.stderr)
        return 2
    try:
        results = validate_pack(args.repo_root, args.skills_root)
    except (PackError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for name, errors in results.items():
        print(("FAIL " if errors else "PASS ") + name)
        for error in errors:
            print("  - " + error)
    count = sum(bool(errors) for errors in results.values())
    print(f"Static structure validation: {len(results) - count}/{len(results)} passed. Behavioral evaluations are separate.")
    return 1 if count else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
