import copy, json, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import render as r
SAMPLE=json.loads((ROOT/"assets/mau-animation.json").read_text(encoding="utf-8"))
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
class TestAnimation(unittest.TestCase):
    def test_valid(self):self.assertEqual(r.validate(copy.deepcopy(SAMPLE)),SAMPLE)
    def test_cycle(self):
        a=SAMPLE["actors"]["nam"]
        self.assertEqual([r.sprite_at(a,"walk",i/8) for i in range(5)],["nam-walk-1","nam-walk-2","nam-walk-3","nam-walk-4","nam-walk-1"])
    def test_one_shot(self):
        a=copy.deepcopy(SAMPLE["actors"]["nam"]);a["animations"]["walk"]["loop"]=False
        self.assertEqual(r.sprite_at(a,"walk",100),"nam-walk-4")
    def test_action_track(self):
        a=SAMPLE["scenes"][0]["cast"][0];self.assertEqual(r.action_at(a,1),("walk",1));self.assertEqual(r.action_at(a,3.5)[0],"idle")
    def test_motion(self):
        a=SAMPLE["scenes"][0]["cast"][0];self.assertAlmostEqual(r.motion_at(a,1.6,"walk",4,440)[0],112.5);self.assertEqual(r.motion_at(a,4,"idle",4,440),(155,440,1,1))
    def test_invalid_frame(self):
        p=copy.deepcopy(SAMPLE);p["actors"]["nam"]["animations"]["walk"]["frames"]=["missing"]
        with self.assertRaises(ValueError):r.validate(p)
    def test_invalid_fps(self):
        p=copy.deepcopy(SAMPLE);p["actors"]["nam"]["animations"]["walk"]["fps"]=0
        with self.assertRaises(ValueError):r.validate(p)
    def test_track_overlap(self):
        p=copy.deepcopy(SAMPLE);p["scenes"][0]["cast"][0]["action_track"].append({"start":1,"end":2,"action":"idle"})
        with self.assertRaises(ValueError):r.validate(p)
    def test_keyframe_order(self):
        p=copy.deepcopy(SAMPLE);p["scenes"][0]["cast"][0]["keyframes"][1]["t"]=0
        with self.assertRaises(ValueError):r.validate(p)
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_different_pose_pixels_same_camera(self):
        p=r.load(ROOT/"assets/mau-animation.json");s=p["scenes"][0]
        # Hold camera and position constant; compare two distinct sprite frames.
        s=copy.deepcopy(s);s["visual_mode"]="2d";s["cast"]=s["cast"][:1];s["cast"][0]["keyframes"]=[{"t":0,"x":180,"y":440}]
        self.assertNotEqual(r.frame(p,s,0,FONT).tobytes(),r.frame(p,s,.125,FONT).tobytes())
