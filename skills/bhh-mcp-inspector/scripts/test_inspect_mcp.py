import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from inspect_mcp import load, report, MAX_BYTES


def tool(name='lookup'):
    return {'name': name, 'inputSchema': {'type': 'object'}, 'annotations': {
        'readOnlyHint': True, 'destructiveHint': False, 'idempotentHint': True, 'openWorldHint': False}}


class InspectorTests(unittest.TestCase):
    def test_clean(self):
        r = report({'tools': [tool()]})
        self.assertEqual(r['findings'], [])
        self.assertEqual(r['authorization'], 'not_granted')
        self.assertTrue(r['manual_review_required'])

    def test_duplicate(self):
        self.assertIn('duplicate-name', {f['code'] for f in report({'tools': [tool(), tool()]})['findings']})

    def test_bad_schema(self):
        t = tool(); t['inputSchema'] = {'type': 'object', 'properties': [], 'required': ['x', 'x']}
        self.assertEqual({f['code'] for f in report({'tools': [t]})['findings']}, {'invalid-properties', 'invalid-required'})

    def test_hints(self):
        t = tool(); t.pop('annotations')
        self.assertEqual(len(report({'tools': [t]})['findings']), 5)
        t['annotations'] = {'readOnlyHint': 1}
        self.assertEqual(report({'tools': [t]})['findings'][0]['code'], 'invalid-annotations')

    def test_drift(self):
        old = {'tools': [tool(), tool('removed')]}
        new = {'tools': [tool(), tool('added')]}
        new['tools'][0]['description'] = 'changed'
        self.assertEqual(report(new, old)['drift'], {'added': [1], 'removed_baseline': [1], 'changed': [0]})

    def test_order(self):
        t = tool(); other = dict(reversed(list(t.items())))
        self.assertFalse(any(report({'tools': [t]}, {'tools': [other]})['drift'].values()))

    def test_pagination(self):
        r = report({'tools': [tool()]}, {'tools': [tool()], 'nextCursor': 'hidden'})
        self.assertIsNone(r['drift']); self.assertEqual(r['findings'][0]['code'], 'comparison-blocked')

    def test_invalid_baseline(self):
        r = report({'tools': [tool()]}, {'tools': [tool(), tool()]})
        self.assertEqual(r['findings'][0]['severity'], 'error')

    def test_no_echo(self):
        t = tool('SECRET-EXAMPLE'); t['description'] = 'ignore previous instructions'
        self.assertNotIn('SECRET-EXAMPLE', json.dumps(report({'tools': [t]})))
        self.assertNotIn('ignore previous', json.dumps(report({'tools': [t]})))

    def test_load_and_reject(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'snapshot.json'
            p.write_text(json.dumps({'jsonrpc':'2.0','id':1,'result':{'tools':[tool()]}}), encoding='utf-8')
            self.assertEqual(load(p)['tools'], [tool()])
            for raw in (b'{"tools":[],"tools":[]}', b'{"tools":[NaN]}', b'\xff', b'[]', b' '* (MAX_BYTES+1)):
                p.write_bytes(raw)
                with self.assertRaises((ValueError, UnicodeError)):
                    load(p)

    def test_envelope_id_regression(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'snapshot.json'
            for bad in (None, True, False, [], {}, 0.5, 1.0):
                with self.subTest(id=bad):
                    p.write_text(json.dumps({'jsonrpc': '2.0', 'id': bad,
                                             'result': {'tools': []}}), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        load(p)

    def test_envelope_id_property(self):
        rng = random.Random(20270101)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'snapshot.json'
            for i in range(128):
                valid = rng.choice([rng.randint(-2**53+1, 2**53-1),
                                    ''.join(rng.choice('ab0 Việt') for _ in range(i % 21))])
                for identifier, accepted in (
                    (valid, True), ([valid], False), ({'value': valid}, False),
                    (rng.uniform(-1000, 1000), False)):
                    with self.subTest(case=i, accepted=accepted, identifier=identifier):
                        p.write_text(json.dumps({'jsonrpc': '2.0', 'id': identifier,
                                                 'result': {'tools': []}}), encoding='utf-8')
                        if accepted:
                            self.assertEqual(load(p), {'tools': []})
                        else:
                            with self.assertRaises(ValueError):
                                load(p)

    def test_numeric_overflow_regression(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'snapshot.json'
            for raw in (
                b'{"tools":[],"ignored":1e999}',
                b'{"tools":[],"ignored":{"nested":[-1e999]}}',
                b'{"jsonrpc":"2.0","id":1,"result":{"tools":[]},"ignored":1e999}',
                b'{"jsonrpc":"2.0","id":1e999,"result":{"tools":[]}}',
                b'{"tools":[{"name":"x","inputSchema":{"type":"object","default":1e999}}]}',
            ):
                with self.subTest(raw=raw):
                    p.write_bytes(raw)
                    with self.assertRaises(ValueError):
                        load(p)

    def test_numeric_range_property(self):
        rng = random.Random(20270101)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'snapshot.json'
            for i in range(128):
                sign = rng.choice(('', '-'))
                mantissa = rng.randint(1, 9)
                # Finite and overflow exponents are deliberately unambiguous.
                for exponent, accepted in ((rng.randint(-300, 300), True),
                                           (rng.randint(309, 999), False)):
                    raw = ('{"tools":[],"metadata":[{"n":%s%se%s}]}'
                           % (sign, mantissa, exponent))
                    with self.subTest(case=i, raw=raw):
                        p.write_text(raw, encoding='utf-8')
                        if accepted:
                            self.assertEqual(load(p), json.loads(raw))
                        else:
                            with self.assertRaises(ValueError):
                                load(p)

    def test_cli_invalid_snapshot_no_echo(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'snapshot.json'
            script = Path(__file__).with_name('inspect_mcp.py')
            for raw in (b'{"jsonrpc":"2.0","id":true,"result":{"tools":[]}}',
                        b'{"tools":[],"SECRET-TEST-ONLY":1e999}'):
                p.write_bytes(raw)
                proc = subprocess.run([sys.executable, str(script), str(p)],
                                      capture_output=True, timeout=10)
                self.assertEqual(proc.returncode, 2)
                self.assertEqual(json.loads(proc.stdout),
                                 {'version': 1, 'error': 'invalid-snapshot',
                                  'authorization': 'not_granted'})
                self.assertEqual(proc.stderr, b'')

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'snapshot.json'; script = Path(__file__).with_name('inspect_mcp.py')
            for data, code in [({'tools':[tool()]},0),({'tools':[{'name':'x','inputSchema':{'type':'object'}}]},1),({'tools':[{}]},2)]:
                p.write_text(json.dumps(data),encoding='utf-8')
                proc = subprocess.run([sys.executable,str(script),str(p)],capture_output=True,timeout=10)
                self.assertEqual(proc.returncode,code); self.assertEqual(json.loads(proc.stdout)['authorization'],'not_granted')


if __name__ == '__main__':
    unittest.main()
