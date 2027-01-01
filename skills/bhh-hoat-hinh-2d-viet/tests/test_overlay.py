import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import render as r
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
class TestOverlay(unittest.TestCase):
    def test_global_time(self):
        p={"title":"Mẫu","scenes":[{"seconds":1.5},{"seconds":3}]}
        self.assertTrue(r.title_visible(p,p["scenes"][1],.5))
        self.assertFalse(r.title_visible(p,p["scenes"][1],1.1))
        p["title_seconds"]=0;self.assertFalse(r.title_visible(p,p["scenes"][0],0))
    def test_invalid_duration(self):
        p=json.loads((ROOT/"assets/mau.json").read_text(encoding="utf-8"));p["title_seconds"]=10
        with self.assertRaises(ValueError):r.validate(p)
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_no_persistent_overlay(self):
        p={"title":"Tiêu đề","scenes":[{"setting":"tiem-tap-hoa","seconds":4,"cast":[]}]}
        s=p["scenes"][0];bg=r.background(s,3,lambda n:r.font(FONT,n));f=r.frame(p,s,3,FONT,elapsed=3)
        self.assertEqual(bg.tobytes(),f.tobytes())
        self.assertNotEqual(r.frame(p,s,0,FONT,elapsed=0).tobytes(),r.background(s,0,lambda n:r.font(FONT,n)).tobytes())
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_art_title_only_at_opening(self):
        p=r.load(ROOT/"assets/mau-art.json");s=copy.deepcopy(p["scenes"][0]);s["cast"]=[];s["dialogue"]=[]
        a=r.frame(p,s,0,FONT,(720,1280),elapsed=0)
        b=r.frame(p,s,0,FONT,(720,1280),elapsed=3)
        self.assertNotEqual(a.tobytes(),b.tobytes())
        self.assertEqual(a.crop((0,1100,720,1280)).tobytes(),b.crop((0,1100,720,1280)).tobytes())
    def test_subtitle_style_validation(self):
        p=json.loads((ROOT/"assets/mau.json").read_text(encoding="utf-8"));p["subtitle_style"]="outline";r.validate(p)
        p["subtitle_style"]="bad"
        with self.assertRaises(ValueError):r.validate(p)
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_outline_no_box(self):
        p={"title":"","subtitle_style":"outline","scenes":[{"setting":"tiem-tap-hoa","seconds":3,"cast":[],"caption":"Xin chào"}]}
        s=p["scenes"][0];a=r.frame(p,s,1,FONT,elapsed=1);p["subtitle_style"]="soft";b=r.frame(p,s,1,FONT,elapsed=1)
        self.assertNotEqual(a.tobytes(),b.tobytes())
