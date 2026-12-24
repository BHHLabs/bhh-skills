import json,subprocess,sys,tempfile,unittest
from pathlib import Path
class StrictTest(unittest.TestCase):
    def test_review_requires_nonzero_if_opted_in(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'ledger.json').write_text(json.dumps({'schema_version':1,'entries':[],'warnings':['missing']}));(root/'candidate.txt').write_text('candidate')
            cmd=[sys.executable,str(Path(__file__).with_name('verify_constraints.py')),'--root',d,'--ledger','ledger.json','--candidate','candidate.txt']
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(subprocess.run(cmd+['--require-checked'],capture_output=True).returncode,1)
if __name__=='__main__':unittest.main()
