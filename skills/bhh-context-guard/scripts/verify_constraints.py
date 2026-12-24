"""Check exact literals, not semantic compliance or authorization."""
import argparse
import json
import sys
from guard_common import dump, read_text, validate_entry


def verify(ledger, candidate):
    if not isinstance(ledger, dict) or ledger.get('schema_version') != 1 or not isinstance(ledger.get('entries'), list):
        raise ValueError('invalid ledger schema')
    findings, checked, unchecked, ids = [], 0, [], set()
    for entry in ledger['entries']:
        e = validate_entry(entry)
        i = entry.get('id')
        if not isinstance(i, str) or not i or i in ids:
            raise ValueError('missing or duplicate entry id')
        ids.add(i)
        required = e.get('must_include', [e['text']] if e['kind'] in ('rule','decision','entity') else [])
        forbidden = e.get('must_not_include', [])
        if not required and not forbidden:
            unchecked.append(i)
        for literal in required:
            checked += 1
            if literal not in candidate:
                findings.append({'id':i,'type':'missing_literal','literal':literal})
        for literal in forbidden:
            checked += 1
            if literal in candidate:
                findings.append({'id':i,'type':'forbidden_literal','literal':literal})
    status = 'WARN' if findings else 'REVIEW_REQUIRED' if not checked or unchecked or ledger.get('warnings') else 'PASS_LITERAL_ONLY'
    return {'status':status,'checks':checked,'findings':findings,'unchecked_entries':unchecked,'semantic_review_required':True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True)
    p.add_argument('--ledger', required=True)
    p.add_argument('--candidate', required=True)
    p.add_argument('--require-checked', action='store_true', help='exit 1 when literal coverage is incomplete')
    a = p.parse_args()
    try:
        ledger, _ = read_text(a.root, a.ledger)
        candidate, _ = read_text(a.root, a.candidate)
        result = verify(json.loads(ledger), candidate)
        print(dump(result), end='')
        return 1 if result['findings'] or (a.require_checked and result['status']!='PASS_LITERAL_ONLY') else 0
    except (OSError, ValueError) as e:
        print(f'{type(e).__name__}: {e}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    sys.exit(main())
