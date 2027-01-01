#!/usr/bin/env python3
"""Read-only audit of the public Community and Education files (no AI calls)."""
from __future__ import annotations

import argparse
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile, BadZipFile

from validate_agent_pack import validate_skill_header, local_link_errors, without_code_fences, LINK, REFERENCE

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 60 * 1024 * 1024


def checked_zip(data):
    """Validate archive names/limits/CRC before reading members; never extract."""
    z = ZipFile(data)
    try:
        seen = set()
        total = 0
        for info in z.infolist():
            name = info.filename
            pp = PurePosixPath(name)
            if (not name or name in seen or pp.is_absolute() or ".." in pp.parts or "\\" in name
                    or ":" in name or pp.as_posix() != name.rstrip("/") or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError(f"unsafe or duplicate ZIP member: {name!r}")
            seen.add(name)
            total += info.file_size
            if total > LIMIT or len(seen) > 2000:
                raise ValueError("ZIP exceeds audit size or entry limit")
        bad = z.testzip()
        if bad:
            raise ValueError(f"ZIP CRC failed: {bad}")
        return z
    except Exception:
        z.close()
        raise


def parse_release(root, prefix):
    catalog = (root / "education/README.md").read_text(encoding="utf-8")
    names = set(re.findall(r"\]\((" + re.escape(prefix) + r"[^/\s)]+)/", catalog))
    if len(names) != 1:
        raise ValueError(f"education catalog must select exactly one active {prefix} release")
    return root / "education" / names.pop()


def exact_skill_zip(z, source_dir, name):
    expected = {f"{name}/{f.relative_to(source_dir).as_posix()}": f.read_bytes()
                for f in source_dir.rglob("*") if f.is_file() and "__pycache__" not in f.parts}
    actual = {i.filename for i in z.infolist() if not i.is_dir()}
    if actual != set(expected):
        raise ValueError(f"ZIP paths differ for {name} (expected named skill directory)")
    if any(z.read(k) != v for k, v in expected.items()):
        raise ValueError(f"ZIP content differs from source for {name}")


class Hrefs(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []
    def handle_starttag(self, tag, attrs):
        self.links.extend(v for k, v in attrs if k in {"href", "src"} and v)
    handle_startendtag = handle_starttag


def public_repo_target(url):
    u = urlsplit(url)
    path = unquote(u.path)
    for prefix in ("/BHHLabs/bhh-skills/blob/main/", "/BHHLabs/bhh-skills/tree/main/",
                   "/BHHLabs/bhh-skills/raw/refs/heads/main/", "/BHHLabs/bhh-skills/raw/main/"):
        if u.netloc.lower() == "github.com" and path.startswith(prefix):
            return path[len(prefix):]
    prefix = "/BHHLabs/bhh-skills/main/"
    if u.netloc.lower() == "raw.githubusercontent.com" and path.startswith(prefix):
        return path[len(prefix):]
    return None


def audit(root):
    errors = []
    counts = dict(community=0, education=0, culture=0, digital_verification=0, digital_verification_zips=0, education_zips=0, community_zips=0, culture_zips=0, markdown=0, html_links=0, repository_links=0)
    def check(ok, msg):
        if not ok: errors.append(msg)
    def guard(label, func):
        try: func()
        except (ValueError, KeyError, OSError, BadZipFile, UnicodeError, RuntimeError) as exc:
            errors.append(f"{label}: {exc}")
    catalog = json.loads((root / "skills-catalog.json").read_text(encoding="utf-8"))
    entries = catalog["skills"]
    community = {root / a["entrypoint"] for a in entries}
    check(len(community) == len(entries) == catalog["count"], "Community catalog count or duplicate mismatch")
    check(community == set((root / "skills").glob("*/SKILL.md")), "Community source/catalog mismatch")
    for skill in community:
        counts["community"] += 1
        errors.extend(f"{skill.relative_to(root)}: {e}" for e in validate_skill_header(skill.read_text(encoding="utf-8"), skill.parent.name))
    for a in entries:
        name = a["id"]
        basename = f"{name}-v{a['version']}.zip" if name != "bhh-viet-nghiem-ngat" else f"BHH-Viet-Nhu-Nguoi-v{a['version']}.zip"
        zp = root / "downloads" / basename
        if not zp.exists():
            # Skills without standalone ZIPs are supplied via the complete source pack.
            if name in {"bhh-code-loop-community", "bhh-web-studio-community", "bhh-novel-creator-community", "bhh-stock-watch-community", "bhh-viet-nghiem-ngat", "bhh-logo-design-community", "bhh-minecraft-pack-bridge", "bhh-web-qa", "bhh-cloudflare-deploy", "bhh-game-asset-studio", "bhh-hoat-hinh-2d-viet", "bhh-voice-studio", "bhh-anime-studio"}:
                errors.append(f"missing active download {basename}")
            continue
        def one():
            with checked_zip(zp) as z: exact_skill_zip(z, root / "skills" / name, name)
            counts["community_zips"] += 1
        guard(basename, one)
    edu = parse_release(root, "bhh-giao-duc-v")
    manifest = json.loads((edu / "manifest.json").read_text(encoding="utf-8"))
    pairs = {(a["level"], a["role"]) for a in manifest}
    check(len(manifest) == len(pairs) == 8 and pairs == {(lv, role) for lv in ("tieu-hoc", "thcs", "thpt", "dai-hoc") for role in ("teacher", "student")}, "Education manifest must contain four levels × two roles")
    checksums = {}
    for line in (edu / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        digest, name = line.split(maxsplit=1)
        check(name not in checksums, f"duplicate checksum {name}")
        checksums[name] = digest
    check(set(checksums) == {a["filename"] for a in manifest}, "Education checksum filenames mismatch")
    active = set()
    for a in manifest:
        label = a["filename"]
        def one():
            if PurePosixPath(label).name != label: raise ValueError("invalid filename")
            data = (edu / label).read_bytes()
            digest = hashlib.sha256(data).hexdigest()
            check(len(data) == a["bytes"] and digest == a["sha256"] == checksums.get(label), f"{label}: size/SHA-256 mismatch")
            base = edu / a["level"] / a["role"]
            check(a["count"] == len(a["skills"]) == len(set(a["skills"])), f"{label}: skill count mismatch")
            check(a.get("version") == edu.name.split("-v", 1)[1] and label == f"BHH-{a['level']}-{a['role']}-v{a['version']}.zip", f"{label}: version mismatch")
            with checked_zip(io.BytesIO(data)) as z:
                allowed = {f"skills/{name}/SKILL.md" for name in a["skills"]}
                allowed |= {f"CHAT/{name}.txt" for name in a["skills"]}
                allowed |= {f"CLAUDE-WEB/{name}.zip" for name in a["skills"]}
                observed = {i.filename for i in z.infolist() if not i.is_dir() and i.filename.startswith(("skills/", "CHAT/", "CLAUDE-WEB/"))}
                check(observed == allowed, f"{label}: skill/TXT/nested ZIP entries differ from manifest")
                for name in a["skills"]:
                    file = base / "skills" / name / "SKILL.md"
                    active.add(file)
                    content = file.read_bytes()
                    errors.extend(f"{file.relative_to(root)}: {err}" for err in validate_skill_header(content.decode("utf-8"), name))
                    check(z.read(f"skills/{name}/SKILL.md") == content, f"{label}: SKILL source mismatch {name}")
                    check(z.read(f"CHAT/{name}.txt") == content, f"{label}: CHAT mismatch {name}")
                    with checked_zip(io.BytesIO(z.read(f"CLAUDE-WEB/{name}.zip"))) as nested:
                        entries = {i.filename for i in nested.infolist() if not i.is_dir()}
                        check(entries == {f"{name}/SKILL.md"} and nested.read(f"{name}/SKILL.md") == content, f"{label}: nested skill mismatch {name}")
                    counts["education"] += 1
                for name in ("README.md", "QUY-TAC-CHUNG.md", "QUY-TRINH-GIAO-DUC.md"):
                    check(z.read(name) == (base / name).read_bytes(), f"{label}: guide differs {name}")
            counts["education_zips"] += 1
        guard(label, one)
    check(active == set(edu.rglob("SKILL.md")), "Education source/manifest skill mismatch")
    culture = parse_release(root, "bhh-gia-tri-song-v")
    folder = culture / "bhh-gia-tri-song"
    version = culture.name.split("-v", 1)[1]
    def culture_check():
        errors.extend(validate_skill_header((folder / "SKILL.md").read_text(encoding="utf-8"), folder.name))
        counts["culture"] += 1
        with checked_zip(culture / f"BHH-Gia-Tri-Song-v{version}.zip") as z: exact_skill_zip(z, folder, folder.name)
        counts["culture_zips"] += 1
    guard("culture", culture_check)
    digital = parse_release(root, "bhh-kiem-chung-thong-tin-so-v")
    def digital_check():
        folder = digital / "bhh-kiem-chung-thong-tin-so"
        version = digital.name.split("-v", 1)[1]
        label = f"BHH-Kiem-Chung-Thong-Tin-So-v{version}.zip"
        errors.extend(validate_skill_header((folder / "SKILL.md").read_text(encoding="utf-8"), folder.name))
        check((folder / "references/CA-THU.md").is_file(), "digital verification practice cases missing")
        data = (digital / label).read_bytes()
        expected = f"{hashlib.sha256(data).hexdigest()}  {label}"
        check((digital / "SHA256SUMS.txt").read_text(encoding="utf-8").strip() == expected, "digital verification SHA-256 mismatch")
        with checked_zip(io.BytesIO(data)) as z: exact_skill_zip(z, folder, folder.name)
        counts["digital_verification"] += 1
        counts["digital_verification_zips"] += 1
    guard("digital verification", digital_check)
    active_dirs = {edu, culture, digital}
    for f in root.rglob("*.md"):
        if ".git" in f.parts or "__pycache__" in f.parts: continue
        # Skip archives of older staged releases; audit active files only.
        if f.is_relative_to(root / "education") and len(f.relative_to(root / "education").parts) > 1:
            if not any(f.is_relative_to(d) for d in active_dirs): continue
        counts["markdown"] += 1
        errors.extend(f"{f.relative_to(root)}: {err}" for err in local_link_errors(f, root))
    def check_repo_link(link, source):
        target = public_repo_target(link)
        if target:
            counts["repository_links"] += 1
            resolved = (root / target).resolve()
            check(resolved.is_relative_to(root.resolve()) and resolved.exists(), f"{source}: missing main repository path {target}")
    for f in [root / "README.md", root / "education/README.md", *(root / "docs").glob("*.html")]:
        if f.suffix == ".md":
            body = without_code_fences(f.read_text(encoding="utf-8"))
            targets = LINK.findall(body) + REFERENCE.findall(body)
            for link in targets: check_repo_link(link.strip(), f.relative_to(root))
        else:
            parser = Hrefs(); parser.feed(f.read_text(encoding="utf-8"))
            for link in parser.links:
                u = urlsplit(link)
                if u.scheme or u.netloc: check_repo_link(link, f.relative_to(root)); continue
                if not u.path: continue
                counts["html_links"] += 1
                resolved = (f.parent / unquote(u.path)).resolve()
                check(resolved.is_relative_to(root.resolve()) and resolved.exists(), f"{f.relative_to(root)}: missing local HTML target {u.path}")
    return {"ok": not errors, "counts": counts, "errors": errors, "scope": "static source, manifest, ZIP CRC/byte comparison and links; not model behavior or external runtime"}


def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument("--root", type=Path, default=ROOT); a = p.parse_args()
    try: result = audit(a.root.resolve())
    except (OSError, ValueError, KeyError, BadZipFile) as exc: result = {"ok": False, "errors": [str(exc)]}
    print(json.dumps(result, ensure_ascii=False, indent=2)); return 0 if result["ok"] else 1


if __name__ == "__main__": raise SystemExit(main())
