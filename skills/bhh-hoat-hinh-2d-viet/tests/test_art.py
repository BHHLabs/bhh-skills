import copy,importlib.util,json,shutil,sys,tempfile,unittest
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import render as r
import voice
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
class TestArt(unittest.TestCase):
    def make(self,p):
        (p/"art").mkdir()
        Image.new("RGB",(180,320),"#4488aa").save(p/"art/bg.jpg")
        for name,col in [("idle","red"),("talk","green")]:
            im=Image.new("RGBA",(100,100),(0,0,0,0));ImageDraw.Draw(im).rectangle((20,10,80,99),fill=col);im.save(p/f"art/{name}.png")
        project={"title":"Mẫu ảnh", "visual_mode":"2.5d", "assets":{"bg":"art/bg.jpg","idle":"art/idle.png","talk":"art/talk.png"},
                 "actors":{"a":{"sprite":"idle","talk_sprite":"talk","sprite_height":200}},
                 "scenes":[{"setting":"custom","background_asset":"bg","seconds":2,"cast":[{"id":"a","x":180,"action":"idle"}],
                  "speech":[{"id":"a","start":0,"end":1}],"caption":"Xin chào"}]}
        (p/"p.json").write_text(json.dumps(project),encoding="utf-8")
        return project
    def test_load(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.make(p);x=r.load(p/"p.json");self.assertEqual(set(x.asset_images),{"bg","idle","talk"})
    def test_path_traversal(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);x=self.make(p);x["assets"]["bg"]="../bg.jpg"
            with self.assertRaises(ValueError):r.validate(x)
    def test_invalid_id(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);x=self.make(p);x["scenes"][0]["background_asset"]="unknown"
            with self.assertRaises(ValueError):r.validate(x)
    def test_opaque_sprite_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);x=self.make(p);Image.new("RGB",(100,100),"red").save(p/"art/idle.png")
            with self.assertRaises(ValueError):r.load(p/"p.json")
    def test_copy_assets(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.make(p);x=r.load(p/"p.json");dest=p/"output";dest.mkdir()
            r.copy_project_assets(x,dest)
            for path in x["assets"].values():self.assertEqual((p/path).read_bytes(),(dest/path).read_bytes())
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_native_size_and_mouth(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);self.make(p);x=r.load(p/"p.json");s=x["scenes"][0]
            a=r.frame(x,s,.5,FONT,(720,1280));self.assertEqual(a.size,(720,1280))
            q=copy.deepcopy(s);q["speech"]=[]
            b=r.frame(x,q,.5,FONT,(720,1280));self.assertNotEqual(a.tobytes(),b.tobytes())
    def test_layers(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t);x=self.make(p);x["scenes"][0]["layers"]=[{"asset":"idle","role":"front","x":10,"height":100,"opacity":.5}]
            self.assertEqual(r.validate(x),x)
