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
    def test_duplicate_yaml_keys(self):
        for extra in ('name: demo\n', 'metadata:\n  version: "1"\n  version: "2"\n'):
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as d:
                p=Path(d)/'demo';p.mkdir();(p/'SKILL.md').write_text('---\nname: demo\ndescription: valid\n'+extra+'---\ntext\n')
                self.assertIn('invalid-entrypoint',[f['rule'] for f in scan(p)])
    def test_metadata_map_values(self):
        for val,invalid in [('"1.3.1"',False),('1.2',True),('null',True),('[x]',True)]:
            with self.subTest(val=val), tempfile.TemporaryDirectory() as d:
                p=Path(d)/'demo';p.mkdir();(p/'SKILL.md').write_text('---\nname: demo\ndescription: valid\nmetadata:\n  version: '+val+'\n---\ntext\n')
                self.assertEqual('invalid-entrypoint' in [f['rule'] for f in scan(p)],invalid)
if __name__=='__main__':unittest.main()
