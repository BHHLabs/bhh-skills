"""Local scope and schema helpers. Not a sandbox or secret scanner."""
import json
import re
from pathlib import Path

MAX_BYTES = 2_000_000
KINDS = ('rule', 'decision', 'entity', 'state', 'next')


def safe_path(root, value):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('workspace must be a directory')
    raw = Path(value)
    p = raw if raw.is_absolute() else root / raw
    # Reject traversal even if it would resolve inside the root.
    if '..' in p.parts:
        raise ValueError('parent traversal refused')
    try:
        relative = p.relative_to(root)
    except ValueError:
        raise ValueError('path outside workspace') from None
    if not relative.parts:
        raise ValueError('file path required')
    cur = root
    for part in relative.parts:
        name = part.lower()
        if (name == '.env' or name.startswith('.env.') or name in {'.git', '.ssh', '.aws', '.gnupg', 'id_rsa', 'id_ed25519', 'credentials', 'secrets', 'tokens'} or name.endswith(('.pem', '.key', '.p12', '.pfx', '.crt', '.cer', '.kdbx')) or re.search(r'(secret|token|credential|api[-_]?key|password)', name)):
            raise ValueError('sensitive path refused')
        cur = cur / part
        if cur.is_symlink() or getattr(cur, 'is_junction', lambda: False)():
            raise ValueError('symlink or junction refused')
    if not cur.resolve().is_relative_to(root):
        raise ValueError('resolved path outside workspace')
    return cur


def read_text(root, value):
    p = safe_path(root, value)
    if not p.is_file():
        raise FileNotFoundError(str(p))
    with p.open('rb') as f:
        raw = f.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('input too large')
    return raw.decode('utf-8-sig'), p.relative_to(Path(root).resolve()).as_posix()


def write_new(root, value, content):
    p = safe_path(root, value)
    if p.exists():
        raise FileExistsError(f'refusing to overwrite: {p}')
    p.parent.mkdir(parents=True, exist_ok=True)
    p = safe_path(root, value)
    with p.open('x', encoding='utf-8', newline='\n') as f:
        f.write(content)
    return p.relative_to(Path(root).resolve()).as_posix()


def validate_entry(entry):
    if not isinstance(entry, dict) or entry.get('kind') not in KINDS:
        raise ValueError('invalid entry kind')
    if not isinstance(entry.get('text'), str) or not entry['text'].strip():
        raise ValueError('entry text required')
    for key in ('must_include', 'must_not_include'):
        v = entry.get(key, [])
        if not isinstance(v, list) or not all(isinstance(x, str) and x.strip() for x in v):
            raise ValueError(f'invalid {key}')
    if set(entry.get('must_include', [])) & set(entry.get('must_not_include', [])):
        raise ValueError('contradictory literal checks')
    return {k: entry[k] for k in ('kind', 'text', 'must_include', 'must_not_include') if k in entry}


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'
