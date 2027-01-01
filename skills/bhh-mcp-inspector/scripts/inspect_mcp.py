"""Offline, bounded structural review of supplied MCP tool snapshots."""
import argparse
import hashlib
import json
import math
import os
import stat
from pathlib import Path

MAX_BYTES = 1024 * 1024
MAX_TOOLS = 1000
HINTS = {'readOnlyHint': False, 'destructiveHint': True,
         'idempotentHint': False, 'openWorldHint': True}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate key')
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError('nonfinite')


def finite_float(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('nonfinite')
    return number


def load(path):
    p = Path(path)
    if p.is_symlink() or not stat.S_ISREG(p.stat().st_mode):
        raise ValueError('not regular file')
    with p.open('rb') as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError('not regular file')
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('too large')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique,
                      parse_constant=reject_constant, parse_float=finite_float)
    if not isinstance(data, dict):
        raise ValueError('not object')
    if 'jsonrpc' in data:
        if (data.get('jsonrpc') != '2.0' or 'error' in data
                or type(data.get('id')) not in (str, int)):
            raise ValueError('invalid envelope')
        data = data.get('result')
    if not isinstance(data, dict) or not isinstance(data.get('tools'), list):
        raise ValueError('missing tools')
    if len(data['tools']) > MAX_TOOLS:
        raise ValueError('too many tools')
    if 'nextCursor' in data and not isinstance(data['nextCursor'], str):
        raise ValueError('invalid cursor')
    return data


def inspect(data):
    findings, index = [], {}
    def add(code, i=None, error=False):
        findings.append({'code': code, 'index': i, 'severity': 'error' if error else 'warning'})
    if data.get('nextCursor'):
        add('incomplete-pagination')
    for i, tool in enumerate(data['tools']):
        if not isinstance(tool, dict):
            add('invalid-tool', i, True); continue
        name = tool.get('name')
        if not isinstance(name, str) or not name.strip():
            add('invalid-name', i, True); continue
        if name in index:
            add('duplicate-name', i, True); continue
        try:
            digest = hashlib.sha256(json.dumps(tool, sort_keys=True, ensure_ascii=True, allow_nan=False, separators=(',', ':')).encode('ascii')).hexdigest()
        except (ValueError, RecursionError):
            add('invalid-tool-json', i, True); continue
        index[name] = (i, digest)
        for field in ('inputSchema', 'outputSchema'):
            if field == 'outputSchema' and field not in tool:
                continue
            schema = tool.get(field)
            if not isinstance(schema, dict) or schema.get('type') != 'object':
                add('invalid-' + field, i, True); continue
            if 'properties' in schema and not isinstance(schema['properties'], dict):
                add('invalid-properties', i, True)
            required = schema.get('required', [])
            if not isinstance(required, list) or not all(isinstance(x, str) for x in required) or len(set(required)) != len(required):
                add('invalid-required', i, True)
        hints = tool.get('annotations', {})
        if not isinstance(hints, dict) or any(k in hints and type(hints[k]) is not bool for k in HINTS):
            add('invalid-annotations', i, True); continue
        if any(k not in hints for k in HINTS):
            add('missing-risk-hints', i)
        if not hints.get('readOnlyHint', False):
            add('write-review', i)
            if hints.get('destructiveHint', True):
                add('destructive-review', i)
            if not hints.get('idempotentHint', False):
                add('retry-review', i)
        if hints.get('openWorldHint', True):
            add('external-access-review', i)
    return findings, index


def report(current, baseline=None):
    findings, index = inspect(current)
    drift = None
    if baseline is not None:
        previous_findings, previous = inspect(baseline)
        if current.get('nextCursor') or baseline.get('nextCursor') or any(f['severity'] == 'error' for f in findings + previous_findings):
            findings.append({'code': 'comparison-blocked', 'index': None, 'severity': 'error' if any(f['severity'] == 'error' for f in previous_findings) else 'warning'})
        else:
            drift = {'added': sorted(index[n][0] for n in index.keys() - previous.keys()),
                     'removed_baseline': sorted(previous[n][0] for n in previous.keys() - index.keys()),
                     'changed': sorted(index[n][0] for n in index.keys() & previous.keys() if index[n][1] != previous[n][1])}
    return {'version': 1, 'tool_count': len(current['tools']), 'findings': findings,
            'drift': drift, 'authorization': 'not_granted', 'manual_review_required': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot'); parser.add_argument('--baseline')
    args = parser.parse_args()
    try:
        result = report(load(args.snapshot), load(args.baseline) if args.baseline else None)
    except (OSError, ValueError, UnicodeError, RecursionError, OverflowError):
        result = {'version': 1, 'error': 'invalid-snapshot', 'authorization': 'not_granted'}
        print(json.dumps(result)); return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    if any(f['severity'] == 'error' for f in result['findings']):
        return 2
    return int(bool(result['findings']) or bool(result['drift'] and any(result['drift'].values())))


if __name__ == '__main__':
    raise SystemExit(main())
