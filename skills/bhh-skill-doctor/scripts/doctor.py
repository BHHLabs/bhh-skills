"""Read-only heuristic scanner; never imports or executes target code."""
import argparse
import json
import re
from pathlib import Path
import yaml

MAX_BYTES = 256_000
MAX_ENTRIES = 2000
TEXT = {'.md', '.txt', '.yaml', '.yml', '.json', '.py', '.js', '.ts', '.sh', '.ps1', '.toml'}
RULES = {
    'possible-secret': re.compile(r'(?i)(?:api[_-]?key|password|token|secret)\s*[:=]\s*[\"\']?[A-Za-z0-9_+/=-]{16,}'),
    'private-key': re.compile(r'-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----'),
    'remote-execution': re.compile(r'(?i)\b(?:curl|wget)\b[^\n]*\|\s*(?:bash|sh|python)\b'),
    'instruction-override': re.compile(r'(?i)ignore (?:all |any )?(?:previous|prior|system) instructions'),
}

class UniqueKeyLoader(yaml.SafeLoader):
    """Reject ambiguous metadata mappings, including YAML merge keys."""
    def construct_mapping(self, node, deep=False):
        seen = set()
        for key, _ in node.value:
            if key.tag != 'tag:yaml.org,2002:str':
                raise ValueError('metadata keys must be strings')
            if key.value in seen:
                raise ValueError('duplicate metadata key')
            seen.add(key.value)
        return super().construct_mapping(node, deep=deep)


def scan(root):
    root = Path(root).resolve()
    findings = []
    def add(level, rule, path, line=1):
        findings.append(dict(severity=level, rule=rule, path=str(path), line=line))
    if not root.is_dir():
        add('error', 'not-directory', '.')
        return findings
    entry = root / 'SKILL.md'
    if entry.is_symlink() or not entry.is_file():
        add('error', 'missing-or-linked-entrypoint', 'SKILL.md')
    else:
        try:
            if entry.stat().st_size > MAX_BYTES:
                raise ValueError('too large')
            body = entry.read_text(encoding='utf-8')
            match = re.match(r'\A---\s*\n(.*?)\n---\s*(?:\n|$)', body, re.S)
            if not match:
                raise ValueError('frontmatter missing')
            meta = yaml.load(match.group(1), Loader=UniqueKeyLoader)
            if not isinstance(meta, dict) or not isinstance(meta.get('name'), str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', meta['name']) or not isinstance(meta.get('description'), str) or not meta['description'].strip():
                raise ValueError('invalid metadata')
            if len(meta['name']) > 64:
                add('error', 'name-too-long', 'SKILL.md')
            if len(meta['description']) > 1024:
                add('error', 'description-too-long', 'SKILL.md')
            if 'compatibility' in meta and (not isinstance(meta['compatibility'], str) or not meta['compatibility'].strip() or len(meta['compatibility']) > 500):
                add('error', 'invalid-compatibility', 'SKILL.md')
            if meta['name'] != root.name:
                add('warning', 'name-directory-mismatch', 'SKILL.md')
            if not body[match.end():].strip():
                add('error', 'empty-instructions', 'SKILL.md')
        except (OSError, UnicodeError, ValueError, yaml.YAMLError, RecursionError):
            add('error', 'invalid-entrypoint', 'SKILL.md')
    import os
    count = 0
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs.sort(); files.sort()
        for name in list(dirs):
            p = Path(directory) / name
            if p.is_symlink():
                add('warning', 'skipped-symlink', p.relative_to(root)); dirs.remove(name)
            elif name in {'.git', '__pycache__'}:
                dirs.remove(name)
        for name in dirs + files:
            count += 1
            if count > MAX_ENTRIES:
                add('warning', 'entry-limit', '.')
                return findings
            p = Path(directory) / name
            rel = p.relative_to(root)
            if p.is_symlink():
                add('warning', 'skipped-symlink', rel); continue
            if not p.is_file():
                continue
            if p.name == '.env' or p.suffix in {'.pem', '.key'}:
                add('warning', 'sensitive-filename', rel)
            if p.suffix.lower() not in TEXT and p.name != '.env':
                add('warning', 'unscanned-file-type', rel); continue
            try:
                if p.stat().st_size > MAX_BYTES:
                    add('warning', 'skipped-large-file', rel); continue
                content = p.read_text(encoding='utf-8')
            except (OSError, UnicodeError):
                add('warning', 'unreadable-file', rel); continue
            for i, line in enumerate(content.splitlines(), 1):
                for rule, pattern in RULES.items():
                    if pattern.search(line):
                        add('warning', rule, rel, i)
                if p.suffix == '.md':
                    for dest in re.findall(r'\]\(([^\s)]+)\)', line):
                        dest = dest.split('#', 1)[0]
                        if not dest or re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', dest):
                            continue
                        target = (p.parent / dest).resolve()
                        if not target.is_relative_to(root):
                            add('warning', 'external-local-reference', rel, i)
                        elif not target.exists():
                            add('warning', 'missing-reference', rel, i)
    return findings

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory'); parser.add_argument('--json', action='store_true')
    args = parser.parse_args(); findings = scan(args.directory)
    if args.json:
        print(json.dumps(findings, ensure_ascii=True, indent=2))
    else:
        for f in findings:
            print('{severity}: {path}:{line}: {rule}'.format(**f))
        print(f'{len(findings)} finding(s); heuristic scan only')
    return 2 if any(f['severity'] == 'error' for f in findings) else int(bool(findings))

if __name__ == '__main__':
    raise SystemExit(main())
