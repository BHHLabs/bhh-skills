"""Exercise persistence, isolation, conflicts, expiry and non-destructive errors."""
from pathlib import Path
from contextlib import closing
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("memory_store.py")


class MemoryStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "memory.sqlite3"

    def command(self, *args, namespace="demo", ok=True):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(self.db), "--namespace", namespace, *args],
            text=True, encoding="utf-8", capture_output=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 2, result.stdout + result.stderr)
        return json.loads(result.stdout if ok else result.stderr)

    def put(self, content="Dùng Python", *extra, namespace="demo", ok=True):
        return self.command("put", "--key", "runtime", "--kind", "decision", "--content", content,
                            "--source", "user:test", *extra, namespace=namespace, ok=ok)

    def test_persists_across_processes_with_provenance(self):
        self.assertEqual(self.put()["version"], 1)
        record = self.command("get", "--key", "runtime")["record"]
        self.assertEqual(record["content"], "Dùng Python")
        self.assertEqual(record["source"], "user:test")
        self.assertEqual(record["confidence"], "unverified")

    def test_namespace_isolation(self):
        self.put("Dự án A", namespace="a")
        self.put("Dự án B", namespace="b")
        self.assertEqual(self.command("list", namespace="a")["records"][0]["content"], "Dự án A")
        self.command("get", "--key", "runtime", namespace="c", ok=False)

    def test_stale_updates_and_accidental_overwrite_are_rejected(self):
        self.put()
        self.put("Ghi đè nhầm", ok=False)
        self.assertEqual(self.put("Termux", "--expected-version", "1")["version"], 2)
        self.put("Bản cũ", "--expected-version", "1", ok=False)
        self.assertEqual(self.command("get", "--key", "runtime")["record"]["content"], "Termux")

    def test_expired_records_require_explicit_review(self):
        self.put("Cũ", "--expires-at", "2000-01-01T00:00:00Z")
        self.assertEqual(self.command("list")["records"], [])
        self.command("get", "--key", "runtime", ok=False)
        self.assertTrue(self.command("get", "--key", "runtime", "--include-expired")["record"]["expired"])

    def test_get_missing_database_does_not_create_it(self):
        self.command("list", ok=False)
        self.assertFalse(self.db.exists())

    def test_forget_requires_current_version_and_preserves_other_namespaces(self):
        self.put(namespace="a")
        self.put(namespace="b")
        self.command("forget", "--key", "runtime", "--expected-version", "2", namespace="a", ok=False)
        self.command("forget", "--key", "runtime", "--expected-version", "1", namespace="a")
        self.command("get", "--key", "runtime", namespace="a", ok=False)
        self.assertEqual(len(self.command("list", namespace="b")["records"]), 1)

    def test_invalid_timestamp_does_not_create_database(self):
        self.put("X", "--expires-at", "2030-01-01", ok=False)
        self.assertFalse(self.db.exists())

    def test_old_version_cannot_modify_recreated_key(self):
        first = self.put()["version"]
        self.command("forget", "--key", "runtime", "--expected-version", str(first))
        second = self.put("Bản tạo lại")["version"]
        self.assertGreater(second, first)
        self.put("Ghi đè từ phiên cũ", "--expected-version", str(first), ok=False)
        self.command("forget", "--key", "runtime", "--expected-version", str(first), ok=False)
        self.assertEqual(self.command("get", "--key", "runtime")["record"]["content"], "Bản tạo lại")

    def test_foreign_database_is_preserved(self):
        # sqlite3.Connection.__exit__ commits but does not close the handle.
        # Close it explicitly so TemporaryDirectory can remove it on Windows.
        with closing(sqlite3.connect(self.db)) as db:
            with db:
                db.execute("CREATE TABLE original(value TEXT)")
                db.execute("INSERT INTO original VALUES ('untouched')")
        before = self.db.read_bytes()
        self.put(ok=False)
        self.assertEqual(self.db.read_bytes(), before)

    def test_utf8_file_and_source_revision(self):
        source = Path(self.tmp.name) / "content.txt"
        source.write_text("Quyết định\nDòng thứ hai", encoding="utf-8")
        self.command("put", "--key", "runtime", "--kind", "decision", "--content-file", str(source),
                     "--source", "user:test", "--source-revision", "session-2", "--confidence", "confirmed")
        record = self.command("get", "--key", "runtime")["record"]
        self.assertIn("Dòng thứ hai", record["content"])
        self.assertEqual(record["source_revision"], "session-2")
        self.assertEqual(record["confidence"], "confirmed")

    def test_pipe_encoding_does_not_break_vietnamese_output(self):
        self.put("Tiếng Việt có dấu")
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(self.db), "--namespace", "demo", "get", "--key", "runtime"],
            env=env, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout.decode("utf-8"))["record"]["content"], "Tiếng Việt có dấu")


if __name__ == "__main__":
    unittest.main()
