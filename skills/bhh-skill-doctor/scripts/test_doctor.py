import tempfile
import unittest
from pathlib import Path
from doctor import scan

class DoctorTests(unittest.TestCase):
    def test_clean_and_findings(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'demo'; root.mkdir()
            entry = root / 'SKILL.md'
            entry.write_text('---\nname: demo\ndescription: Demo audit\n---\nRead input.\n', encoding='utf-8')
            self.assertEqual(scan(root), [])
            with entry.open('a') as f:
                f.write('[missing](no.md)\n')
            (root / 'config.txt').write_text('token = ' + 'A'*20)
            result = scan(root)
            self.assertEqual({x['rule'] for x in result}, {'missing-reference', 'possible-secret'})
            self.assertNotIn('A'*20, str(result))
    def test_bad_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); (root/'SKILL.md').write_text('bad')
            self.assertIn('invalid-entrypoint', [f['rule'] for f in scan(root)])
    def test_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(scan(d)[0]['rule'], 'missing-or-linked-entrypoint')
    def test_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); target=root/'fixture.txt'; target.write_text('dummy')
            try:(root/'SKILL.md').symlink_to(target)
            except OSError:self.skipTest('symlink unavailable')
            self.assertIn('missing-or-linked-entrypoint', [f['rule'] for f in scan(root)])

if __name__ == '__main__':
    unittest.main()
