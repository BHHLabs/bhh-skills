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
            root = Path(d); (root/'SKILL.md').symlink_to('/etc/passwd')
            self.assertIn('missing-or-linked-entrypoint', [f['rule'] for f in scan(root)])

    def check_metadata(self, frontmatter, name='demo'):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / name; root.mkdir()
            (root / 'SKILL.md').write_text('---\n' + frontmatter + '\n---\nRead input.\n', encoding='utf-8')
            return {f['rule'] for f in scan(root)}

    def test_metadata_boundaries(self):
        for n, size, compat in [(64, 1024, 500), (1, 1, 1)]:
            with self.subTest(n=n, size=size, compat=compat):
                name = 'a' * n
                self.assertEqual(self.check_metadata('name: ' + name + '\ndescription: ' + 'x'*size + '\ncompatibility: ' + 'x'*compat, name), set())

    def test_overlong_name(self):
        name = 'a' * 65
        self.assertEqual(self.check_metadata('name: ' + name + '\ndescription: Demo', name), {'name-too-long'})

    def test_overlong_description(self):
        self.assertEqual(self.check_metadata('name: demo\ndescription: ' + 'x'*1025), {'description-too-long'})

    def test_compatibility(self):
        for value in ['x'*501, '""', '123', 'null']:
            with self.subTest(value=value):
                self.assertEqual(self.check_metadata('name: demo\ndescription: Demo\ncompatibility: ' + value), {'invalid-compatibility'})

    def test_duplicate_metadata(self):
        for extra in ['name: demo', 'description: Other', 'metadata:\n  version: "1"\n  version: "2"', '"name": demo']:
            with self.subTest(extra=extra):
                self.assertEqual(self.check_metadata('name: demo\ndescription: Demo\n' + extra), {'invalid-entrypoint'})

    def test_merge_key_rejected(self):
        self.assertEqual(self.check_metadata('name: demo\ndescription: Demo\n<<: {description: Other}'), {'invalid-entrypoint'})

    def test_yaml_unsafe_tag_rejected(self):
        self.assertEqual(self.check_metadata('name: demo\ndescription: !!python/object/apply:builtins.str [x]'), {'invalid-entrypoint'})

    def test_vietnamese_and_optional_metadata(self):
        self.assertEqual(self.check_metadata('name: demo\ndescription: Kiểm tra kỹ năng tiếng Việt\nmetadata:\n  version: "1.0"'), set())

if __name__ == '__main__':
    unittest.main()
