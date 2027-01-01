import json,tempfile,unittest
from pathlib import Path
from PIL import Image,ImageDraw
from prepare_animation_assets import prepare
class TestPack(unittest.TestCase):
    def sample(self,p):
        Image.new("RGB",(20,40),"blue").save(p/"bg.jpg")
        im=Image.new("RGBA",(20,20),(0,0,0,0));ImageDraw.Draw(im).rectangle((5,5,15,15),fill="red");im.save(p/"actor.png")
        d={"assets":[{"id":"bg","path":"bg.jpg","kind":"background","provenance":"own"},{"id":"actor","path":"actor.png","kind":"sprite","provenance":"own"}]};(p/"in.json").write_text(json.dumps(d))
        return d
    def test_pack(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.sample(p);a=prepare(p/"in.json",p/"pack")
            self.assertEqual(a["count"],2);d=json.loads((p/"pack/assets.json").read_text())
            self.assertEqual(d["assets"]["actor"],"art/actor.png")
            self.assertEqual((p/"pack/art/actor.png").read_bytes(),(p/"actor.png").read_bytes())
            with self.assertRaises(FileExistsError):prepare(p/"in.json",p/"pack")
    def invalid(self,change):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);d=self.sample(p);change(d);(p/"in.json").write_text(json.dumps(d))
            with self.assertRaises(ValueError):prepare(p/"in.json",p/"pack")
            self.assertFalse((p/"pack").exists())
    def test_duplicate(self):self.invalid(lambda d:d["assets"][1].update(id="bg"))
    def test_traversal(self):self.invalid(lambda d:d["assets"][0].update(path="../bg.jpg"))
    def test_opaque_sprite(self):self.invalid(lambda d:d["assets"][1].update(path="bg.jpg"))
    def test_no_provenance(self):self.invalid(lambda d:d["assets"][1].update(provenance=""))
