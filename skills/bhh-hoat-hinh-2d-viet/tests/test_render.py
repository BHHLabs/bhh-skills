import copy,importlib.util,json,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("renderer",HERE/"scripts/render.py")
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
SAMPLE=json.loads((HERE/"assets/mau.json").read_text())
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
class TestRenderer(unittest.TestCase):
    def project(self):return copy.deepcopy(SAMPLE)
    def invalid(self,fn):
        p=self.project();fn(p)
        with self.assertRaises((ValueError,TypeError)):r.validate(p)
    def test_sample(self):self.assertEqual(len(r.validate(self.project())["scenes"]),3)
    def test_no_scenes(self):self.invalid(lambda p:p.update(scenes=[]))
    def test_invalid_time(self):self.invalid(lambda p:p["scenes"][0].update(seconds=float("nan")))
    def test_negative_time(self):self.invalid(lambda p:p["scenes"][0].update(seconds=-1))
    def test_invalid_scene(self):self.invalid(lambda p:p["scenes"][0].update(setting="moon"))
    def test_unknown_actor(self):self.invalid(lambda p:p["scenes"][0]["cast"][0].update(id="unknown"))
    def test_unknown_action(self):self.invalid(lambda p:p["scenes"][0]["cast"][0].update(action="fly"))
    def test_invalid_position(self):self.invalid(lambda p:p["scenes"][0]["cast"][0].update(x=-1))
    def test_cue_overlap(self):self.invalid(lambda p:p["scenes"][1]["cues"][1].update(start=1))
    def test_cue_outside(self):self.invalid(lambda p:p["scenes"][1]["cues"][1].update(end=4))
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_all_settings(self):
        p=self.project()
        for name in r.SCENES:
            s=copy.deepcopy(p["scenes"][0]);s["setting"]=name
            self.assertEqual(r.frame(p,s,1,FONT).size,(360,640))
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_determinism(self):
        p=self.project();s=p["scenes"][0]
        self.assertEqual(r.frame(p,s,1,FONT).tobytes(),r.frame(p,s,1,FONT).tobytes())
    @unittest.skipUnless(Path(FONT).is_file(),"cần font")
    def test_motion_and_cues(self):
        p=self.project();self.assertNotEqual(r.frame(p,p["scenes"][0],.2,FONT).tobytes(),r.frame(p,p["scenes"][0],2,FONT).tobytes())
        self.assertNotEqual(r.frame(p,p["scenes"][1],.8,FONT).tobytes(),r.frame(p,p["scenes"][1],2,FONT).tobytes())
if __name__=="__main__":unittest.main()
