import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from preflight import audit,MAX_ASSET,sensitive

class Preflight(unittest.TestCase):
    def test_good(self):
        with TemporaryDirectory() as d:
            p=Path(d); (p/"index.html").write_text("hello")
            a=audit(p,"pages-dashboard")
            self.assertTrue(a["ok"]);self.assertEqual(a["files"],1)
    def test_sensitive_names(self):
        for name in (".env.local",".dev.vars","id_rsa","secret.PEM","a.sqlite","node_modules","wrangler.jsonc"):
            self.assertTrue(sensitive(name))
        self.assertFalse(sensitive("style.css"))
    def test_failures(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/"index.html").write_text("hello");(p/".env").write_text("not a real secret")
            with (p/"asset.png").open("wb") as f:f.truncate(MAX_ASSET+1)
            a=audit(p,"pages-dashboard")
            self.assertFalse(a["ok"])
            self.assertEqual({x["code"] for x in a["issues"]},{"potential-sensitive-or-development-file","asset-too-large"})
    def test_no_index(self):
        with TemporaryDirectory() as d:
            self.assertIn({"code":"missing-root-index"},audit(Path(d),"pages-dashboard")["issues"])
    def test_count_limit(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/"index.html").touch()
            for x in range(1000):(p/f"{x}.png").touch()
            self.assertIn({"code":"file-limit-exceeded"},audit(p,"pages-dashboard")["issues"])
    def test_symlink(self):
        with TemporaryDirectory() as d:
            p=Path(d);(p/"index.html").touch()
            try:(p/"alias.html").symlink_to(p/"index.html")
            except (OSError,NotImplementedError):self.skipTest("symlink not supported")
            self.assertIn("symlink",[x["code"] for x in audit(p,"pages-dashboard")["issues"]])
