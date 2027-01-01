import tempfile,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"tools/animation-universal"))
from install import install,NAMES
class TestInstall(unittest.TestCase):
    def make(self,p):
        source=p/"src";source.mkdir();project=p/"project";project.mkdir()
        for n in NAMES:
            d=source/n;d.mkdir();(d/"SKILL.md").write_text(f"---\nname: {n}\ndescription: Test\n---\n")
        return source,project
    def test_targets(self):
        for target in ("agents","claude","gemini"):
            with tempfile.TemporaryDirectory() as t:
                s,p=self.make(Path(t));result=install(p,target,s)
                self.assertEqual(len(result["installed"]),2);self.assertTrue(all((Path(x)/"SKILL.md").exists() for x in result["installed"]))
                self.assertFalse(result["network"])
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as t:
            s,p=self.make(Path(t));install(p,"agents",s)
            with self.assertRaises(FileExistsError):install(p,"agents",s)
    def test_backup(self):
        with tempfile.TemporaryDirectory() as t:
            s,p=self.make(Path(t));r=install(p,"claude",s);old=Path(r["installed"][0])/"custom.txt";old.write_text("keep")
            r=install(p,"claude",s,True)
            self.assertEqual((Path(r["backup"])/NAMES[0]/"custom.txt").read_text(),"keep")
    def test_missing_source(self):
        with tempfile.TemporaryDirectory() as t:
            s,p=self.make(Path(t));(s/NAMES[0]/"SKILL.md").unlink()
            with self.assertRaises(ValueError):install(p,"agents",s)
if __name__=="__main__":unittest.main()
