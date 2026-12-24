import io
from pathlib import Path
import tempfile
import unittest
import warnings
from zipfile import ZipFile

from verify_public_library import checked_zip, exact_skill_zip, public_repo_target


def archive(entries):
    buffer = io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', UserWarning)
        with ZipFile(buffer, 'w') as z:
            for name, value in entries:
                z.writestr(name, value)
    buffer.seek(0)
    return buffer


class PublicLibraryTests(unittest.TestCase):
    def test_bad_archive_members(self):
        for entries in ([('../outside', 'x')], [('/absolute', 'x')], [('a\\b', 'x')],
                        [('C:/file', 'x')], [('a//b', 'x')], [('a/./b', 'x')], [('same', 'a'), ('same', 'b')]):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                checked_zip(archive(entries))

    def test_named_skill_directory_and_exact_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'demo'; root.mkdir()
            (root / 'SKILL.md').write_bytes(b'expected')
            with checked_zip(archive([('demo/SKILL.md', b'expected')])) as z:
                exact_skill_zip(z, root, 'demo')
            for entries in ([('SKILL.md', b'expected')], [('demo/SKILL.md', b'wrong')],
                            [('demo/SKILL.md', b'expected'), ('extra.txt', b'x')]):
                with self.subTest(entries=entries), checked_zip(archive(entries)) as z, self.assertRaises(ValueError):
                    exact_skill_zip(z, root, 'demo')

    def test_repository_links_only_expected_main_paths(self):
        self.assertEqual(public_repo_target('https://github.com/BHHLabs/bhh-skills/blob/main/education/README.md?raw=true'), 'education/README.md')
        self.assertEqual(public_repo_target('https://raw.githubusercontent.com/BHHLabs/bhh-skills/main/downloads/demo.zip'), 'downloads/demo.zip')
        self.assertIsNone(public_repo_target('https://example.org/BHHLabs/bhh-skills/blob/main/README.md'))
        self.assertIsNone(public_repo_target('https://github.com/BHHLabs/bhh-skills/blob/old/README.md'))

if __name__ == '__main__': unittest.main()
