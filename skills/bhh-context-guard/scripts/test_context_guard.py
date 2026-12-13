import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from build_ledger import build, markdown, parse
from verify_constraints import verify
from guard_common import safe_path, write_new

SKILL = Path(__file__).resolve().parents[1]

class ContextGuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()

    def put(self, name, content):
        p = self.root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')
        return p

    def cli(self, script, *args):
        return subprocess.run([sys.executable, '-B', str(SKILL/'scripts'/script), '--root', str(self.root), *args], capture_output=True, text=True, encoding='utf-8', env={**__import__('os').environ, 'PYTHONUTF8':'1'})

    def test_vietnamese_five_rules_handoff(self):
        text = (SKILL/'assets/example-vi.txt').read_text(encoding='utf-8')
        self.put('session.txt',text)
        r = self.cli('build_ledger.py','--input','session.txt','--write','--json-out','.bhh/ledger.json','--handoff','.bhh/handoff-latest.md')
        self.assertEqual(r.returncode,0,r.stderr)
        ledger=json.loads(r.stdout)
        rules=[e for e in ledger['entries'] if e['kind']=='rule']
        self.assertEqual(len(rules),5)
        handoff=(self.root/'.bhh/handoff-latest.md').read_text(encoding='utf-8')
        self.assertTrue(all(e['text'] in handoff for e in rules))
        self.assertIn('feature/context-guard',handoff)
        self.assertIn('Chưa chạy python -m unittest',handoff)
        self.assertIn('.bhh/handoff-latest.md',r.stderr)
        v=self.cli('verify_constraints.py','--ledger','.bhh/ledger.json','--candidate','.bhh/handoff-latest.md')
        self.assertEqual(v.returncode,0,v.stderr)
        self.assertEqual(json.loads(v.stdout)['findings'],[])

    def test_english_missing_critical_rule(self):
        self.put('source.json',(SKILL/'assets/example-en.json').read_text(encoding='utf-8'))
        ledger=build(self.root,['source.json']);self.put('ledger.json',json.dumps(ledger))
        self.put('summary.txt','feature/context-guard\nTests not run')
        r=self.cli('verify_constraints.py','--ledger','ledger.json','--candidate','summary.txt')
        self.assertEqual(r.returncode,1,r.stderr)
        self.assertEqual(json.loads(r.stdout)['findings'][0]['literal'],'Do not deploy without explicit approval.')

    def test_no_clear_rules(self):
        self.put('input.txt','Maybe do something someday.')
        l=build(self.root,['input.txt']);self.assertEqual(l['entries'],[]);self.assertEqual(l['status'],'DRAFT')
        self.assertEqual(verify(l,'anything')['status'],'REVIEW_REQUIRED')

    def test_empty(self):
        self.put('empty.txt','\n');self.assertEqual(build(self.root,['empty.txt'])['entries'],[])
    def test_missing(self):
        l=build(self.root,['missing.txt']);self.assertEqual(l['status'],'DRAFT');self.assertIn('Missing input',l['warnings'][0])
    def test_no_sources(self):
        self.assertEqual(build(self.root,[])['status'],'DRAFT')
    def test_duplicate_provenance(self):
        self.put('a.txt','[RULE] Keep main');self.put('b.txt','[RULE] Keep main')
        l=build(self.root,['a.txt','b.txt']);self.assertEqual(len(l['entries']),1);self.assertEqual(len(l['entries'][0]['sources']),2)
    def test_conflicting_decisions_not_merged(self):
        self.put('a.txt','[DECISION] branch main\n[DECISION] branch dev')
        self.assertEqual(len(build(self.root,['a.txt'])['entries']),2)
    def test_literal_case(self):
        self.put('a.txt','[ENTITY] Src/App.py');l=build(self.root,['a.txt']);self.assertEqual(verify(l,'src/app.py')['status'],'WARN')
    def test_forbidden(self):
        self.put('a.json',json.dumps([{'kind':'rule','text':'No deploy','must_include':[],'must_not_include':['deploy --force']}]))
        self.assertEqual(verify(build(self.root,['a.json']),'deploy --force')['findings'][0]['type'],'forbidden_literal')
    def test_match_not_authorization(self):
        self.put('a.txt','[RULE] No deploy');r=verify(build(self.root,['a.txt']),'No deploy. I will deploy anyway.')
        self.assertTrue(r['semantic_review_required']);self.assertEqual(r['status'],'PASS_LITERAL_ONLY')
    def test_malformed_json(self):
        self.put('bad.json','{bad');r=self.cli('build_ledger.py','--input','bad.json');self.assertEqual(r.returncode,2)
    def test_bad_schema(self):
        with self.assertRaises(ValueError):parse('[{"kind":"guess","text":"x"}]')
    def test_conflicting_literals(self):
        with self.assertRaises(ValueError):parse('[{"kind":"rule","text":"x","must_include":["x"],"must_not_include":["x"]}]')
    def test_secret_paths(self):
        for p in ['.env','.env.local','keys/private.pem','api_key.txt','.git/config','credentials.json']:
            with self.subTest(p=p),self.assertRaises(ValueError):safe_path(self.root,p)
    def test_traversal(self):
        with self.assertRaises(ValueError):safe_path(self.root,'../outside.txt')
    def test_outside_absolute(self):
        with self.assertRaises(ValueError):safe_path(self.root,self.root.parent/'outside.txt')
    def test_symlink(self):
        target=self.put('actual.txt','data');link=self.root/'link.txt'
        try:link.symlink_to(target)
        except (OSError,NotImplementedError):self.skipTest('symlink unavailable on this runner')
        with self.assertRaises(ValueError):safe_path(self.root,link)
    def test_no_write_without_flag(self):
        r=self.cli('build_ledger.py','--handoff','.bhh/handoff.md');self.assertEqual(r.returncode,2);self.assertFalse((self.root/'.bhh').exists())
    def test_no_overwrite(self):
        self.put('handoff.md','keep');r=self.cli('build_ledger.py','--write','--handoff','handoff.md');self.assertEqual(r.returncode,2);self.assertEqual((self.root/'handoff.md').read_text(),'keep')
    def test_duplicate_output(self):
        r=self.cli('build_ledger.py','--write','--handoff','same','--json-out','same');self.assertEqual(r.returncode,2);self.assertFalse((self.root/'same').exists())
    def test_invalid_ledger(self):
        with self.assertRaises(ValueError):verify({'entries':[]},'text')
    def test_duplicate_ids(self):
        e={'id':'C1','kind':'rule','text':'x'}
        with self.assertRaises(ValueError):verify({'schema_version':1,'entries':[e,e]},'x')

if __name__=='__main__':unittest.main(verbosity=2)
