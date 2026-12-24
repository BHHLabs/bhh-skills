import tempfile,unittest
from pathlib import Path
from doctor import scan
class Regression(unittest.TestCase):
    def test_inline_missing(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'SKILL.md').write_text('---\nname: demo\ndescription: valid\n---\nRun python scripts/missing.py\n')
            self.assertIn('missing-reference',[x['rule'] for x in scan(p)])
    def test_length(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'SKILL.md').write_text('---\nname: '+('a'*65)+'\ndescription: valid\n---\ntext\n')
            self.assertIn('invalid-entrypoint',[x['rule'] for x in scan(p)])
    def test_reference_loop(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);(p/'SKILL.md').write_text('---\nname: demo\ndescription: valid\n---\n[link](loop)\n')
            try:(p/'loop').symlink_to('loop')
            except OSError:self.skipTest('symlinks unavailable')
            self.assertIn('unresolvable-reference',[x['rule'] for x in scan(p)])
if __name__=='__main__':unittest.main()
