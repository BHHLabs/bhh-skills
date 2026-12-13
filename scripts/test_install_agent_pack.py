"""Filesystem safety checks for the installer; no network or target execution."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import install_agent_pack as installer


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"
        self.repo.mkdir()
        self.dest = self.base / "destination"
        self.names = ["bhh-first", "bhh-second"]
        self.entries = [{"name": name, "path": f"skills/{name}"} for name in self.names]
        self.write_manifest()
        for name in self.names:
            source = self.repo / "skills" / name
            source.mkdir(parents=True)
            (source / "SKILL.md").write_text("test instructions", encoding="utf-8")

    def write_manifest(self):
        (self.repo / "agent-chatbot-pack.json").write_text(json.dumps({"skills": self.entries}), encoding="utf-8")

    def test_preview_does_not_create_destination(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = installer.main(["--repo-root", str(self.repo), "--dest", str(self.dest)])
        self.assertEqual(result, 0)
        self.assertFalse(self.dest.exists())

    def test_existing_target_prevents_entire_plan_and_preserves_content(self):
        existing = self.dest / self.names[1]
        existing.mkdir(parents=True)
        (existing / "keep.txt").write_text("unchanged", encoding="utf-8")
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, self.dest)
        self.assertFalse((self.dest / self.names[0]).exists())
        self.assertEqual((existing / "keep.txt").read_text(), "unchanged")

    def test_copy_excludes_runtime_and_preserves_templates(self):
        source = self.repo / "skills" / self.names[0]
        (source / "assets").mkdir()
        (source / "assets" / "example.json").write_text('{}', encoding="utf-8")
        (source / "memory.sqlite3").write_text("private", encoding="utf-8")
        (source / ".env").write_text("private", encoding="utf-8")
        (source / "__pycache__").mkdir()
        (source / "__pycache__" / "cache.pyc").write_bytes(b"cache")
        installer.install(installer.make_plan(self.repo, self.dest, [self.names[0]]))
        target = self.dest / self.names[0]
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertTrue((target / "assets" / "example.json").is_file())
        self.assertFalse((target / "memory.sqlite3").exists())
        self.assertFalse((target / ".env").exists())
        self.assertFalse((target / "__pycache__").exists())
        self.assertFalse((self.dest / self.names[1]).exists())

    def test_traversal_in_manifest_rejected(self):
        self.entries[0]["path"] = "../outside"
        self.write_manifest()
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, self.dest)

    def test_unknown_skill_rejected_without_writes(self):
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, self.dest, ["missing"])
        self.assertFalse(self.dest.exists())

    def test_destination_cannot_resolve_to_source(self):
        source = self.repo / "skills" / self.names[0]
        disguised_source = source / ".." / self.names[0]
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, disguised_source, [self.names[0]])

    def test_source_symlink_rejected(self):
        outside = self.base / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        link = self.repo / "skills" / self.names[0] / "linked.txt"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this host")
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, self.dest)

    def test_destination_symlink_rejected(self):
        outside = self.base / "outside"
        outside.mkdir()
        try:
            self.dest.symlink_to(outside, target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this host")
        with self.assertRaises(installer.PackError):
            installer.make_plan(self.repo, self.dest)
        self.assertEqual(list(outside.iterdir()), [])

    def test_failure_rolls_back_only_owned_directories(self):
        plan = installer.make_plan(self.repo, self.dest)
        self.dest.mkdir()
        unrelated = self.dest / "unrelated.txt"
        unrelated.write_text("keep", encoding="utf-8")
        real_copytree = installer.shutil.copytree
        calls = 0

        def fail_second(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated disk failure")
            return real_copytree(*args, **kwargs)

        with mock.patch.object(installer.shutil, "copytree", side_effect=fail_second):
            with self.assertRaises(installer.PackError):
                installer.install(plan)
        self.assertEqual(unrelated.read_text(), "keep")
        self.assertFalse(any((self.dest / name).exists() for name in self.names))


if __name__ == "__main__":
    unittest.main()
