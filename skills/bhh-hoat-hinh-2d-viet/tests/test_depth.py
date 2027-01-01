import copy,importlib.util,json,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("depth_renderer",ROOT/"scripts/render.py")
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
SAMPLE=json.loads((ROOT/"assets/mau-25d.json").read_text(encoding="utf-8"))
BASE=json.loads((ROOT/"assets/mau.json").read_text(encoding="utf-8"))
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
class TestDepth(unittest.TestCase):
    def test_validate(self):self.assertEqual(r.validate(copy.deepcopy(SAMPLE))["visual_mode"],"2.5d")
    def test_invalid_camera(self):
        p=copy.deepcopy(SAMPLE);p["scenes"][0]["camera"]["zoom_end"]=2
        with self.assertRaises(ValueError):r.validate(p)
    def test_invalid_depth(self):
        p=copy.deepcopy(SAMPLE);p["scenes"][0]["cast"][0]["depth"]=2
        with self.assertRaises(ValueError):r.validate(p)
    def test_camera_interpolation(self):
        s=SAMPLE["scenes"][0]
        self.assertEqual(r.camera_state(s,0),(-12,1.02))
        self.assertAlmostEqual(r.camera_state(s,3)[0],12)
        self.assertAlmostEqual(r.camera_state(s,1.5)[1],1.07)
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_2d_default(self):
        p=copy.deepcopy(BASE);q=copy.deepcopy(BASE);q["visual_mode"]="2d"
        self.assertEqual(r.frame(p,p["scenes"][0],1,FONT).tobytes(),r.frame(q,q["scenes"][0],1,FONT).tobytes())
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_depth_changes_frame(self):
        p=copy.deepcopy(SAMPLE);q=copy.deepcopy(SAMPLE);q["visual_mode"]="2d"
        self.assertNotEqual(r.frame(p,p["scenes"][0],1,FONT).tobytes(),r.frame(q,q["scenes"][0],1,FONT).tobytes())
        self.assertEqual(r.frame(p,p["scenes"][0],1,FONT).size,(360,640))
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_camera_motion_static_scene(self):
        p=copy.deepcopy(SAMPLE);s=p["scenes"][0];s["setting"]="tiem-tap-hoa";s["cast"]=[]
        self.assertNotEqual(r.frame(p,s,0,FONT).tobytes(),r.frame(p,s,2,FONT).tobytes())
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_speech_changes_mouth_only_when_active(self):
        p=copy.deepcopy(BASE);s=p["scenes"][0]
        s["cast"][0]["action"]="idle";s["cast"][0]["expression"]="thuong"
        s["speech"]=[{"id":"nam","start":0,"end":1}]
        q=copy.deepcopy(p);q["scenes"][0]["speech"]=[]
        self.assertNotEqual(r.frame(p,s,.5,FONT).tobytes(),r.frame(q,q["scenes"][0],.5,FONT).tobytes())
        self.assertEqual(r.frame(p,s,1.5,FONT).tobytes(),r.frame(q,q["scenes"][0],1.5,FONT).tobytes())
