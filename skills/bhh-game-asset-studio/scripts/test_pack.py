import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import json,copy,hashlib
from PIL import Image
from pack import export,compile_spec

ROOT=Path(__file__).resolve().parents[1]/"assets"
SPEC=json.loads((ROOT/"spec.example.json").read_text())

class Pack(unittest.TestCase):
    def test_export(self):
        with TemporaryDirectory() as d:
            out=Path(d)/"out"
            r=export(SPEC,ROOT,out)
            self.assertEqual(r["count"],1)
            self.assertEqual(r["assets"][0]["pivot_normalized"],[.5,.5])
            for scale,entry in enumerate(r["assets"][0]["files"],1):
                p=out/entry["path"]
                self.assertEqual(p.name,"1.png")
                self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),entry["sha256"])
                with Image.open(p) as im:
                    self.assertEqual(im.size,(scale*8,scale*8))
                    self.assertEqual(im.getpixel((0,0))[3],0)
            with self.assertRaises(FileExistsError):
                export(SPEC,ROOT,out)
    def test_invalid_fields(self):
        for k,v in [("file","../demo-gem.png"),("file","abs.png"),("group","../evil"),("group","con"),("id",True),("pivot",[33,0]),("mode","other")]:
            s=copy.deepcopy(SPEC);s["assets"][0][k]=v
            with self.subTest(k=k,v=v),self.assertRaises(ValueError):
                compile_spec(s,ROOT)
    def test_duplicate(self):
        s=copy.deepcopy(SPEC);s["assets"]*=2
        with self.assertRaises(ValueError):compile_spec(s,ROOT)
    def test_canvas_and_alpha(self):
        with TemporaryDirectory() as d:
            root=Path(d)
            s=copy.deepcopy(SPEC)
            for size,c in [((31,32),(255,0,0,255)),((32,32),(0,0,0,0))]:
                Image.new("RGBA",size,c).save(root/"demo-gem.png")
                with self.assertRaises(ValueError):compile_spec(s,root)
