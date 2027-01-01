import copy,json,math,shutil,struct,sys,tempfile,unittest,wave
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import render as r
import voice as v
FONT="/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

class Improvements(unittest.TestCase):
    def test_format(self):
        self.assertEqual(r.output_size("9:16"),(720,1280))
        self.assertEqual(r.output_size("16:9",1920),(1920,1080))
        with self.assertRaises(ValueError):r.output_size("16:9",720)
        with self.assertRaises(ValueError):r.validate_output_layout({"scenes":[{"setting":"san-que"}]},1280,720)
    def test_dissolve_validation(self):
        p=json.loads((ROOT/"assets/mau.json").read_text())
        q=copy.deepcopy(p);q["scenes"][1]["transition"]={"type":"dissolve","seconds":.25};r.validate(q)
        for i,t in [(0,{"type":"dissolve","seconds":.25}),(1,{"type":"dissolve","seconds":1}),(1,{"type":"bad"})]:
            q=copy.deepcopy(p);q["scenes"][i]["transition"]=t
            with self.assertRaises(ValueError):r.validate(q)
    @unittest.skipUnless(Path(FONT).is_file(),"font")
    def test_dissolve_no_previous_subtitle(self):
        p={"title":"","scenes":[{"setting":"san-que","seconds":1,"caption":"Cũ","cast":[]},{"setting":"cho-noi","seconds":1,"caption":"Mới","cast":[],"transition":{"type":"dissolve","seconds":.4}}]}
        old=r.frame(p,p["scenes"][0],.95,FONT,overlay=False)
        expected=r.vector_overlay(p,p["scenes"][1],0,FONT,old.copy(),elapsed=1)
        actual=r.timeline_frame(p,1,0,FONT,(360,640),1,previous=old)
        self.assertEqual(expected.tobytes(),actual.tobytes())
        mid=r.timeline_frame(p,1,.2,FONT,(360,640),1.2,previous=old)
        final=r.timeline_frame(p,1,.4,FONT,(360,640),1.4,previous=old)
        self.assertNotEqual(mid.tobytes(),actual.tobytes());self.assertNotEqual(mid.tobytes(),final.tobytes())
    def test_audio_mouth_track(self):
        raw=b"".join(struct.pack("<h",int((0 if i<4000 else 3500 if i<8000 else 12000)*math.sin(i*.12))) for i in range(12000))
        rows=v.mouth_cues(raw,4800,"nam")
        self.assertEqual([x["state"] for x in rows],["closed","mid","open"])
        self.assertAlmostEqual(rows[0]["start"],.1)
        self.assertEqual(r.mouth_at({"mouth_track":rows},"mai",.25),"closed")
    def test_talk_closed_and_poses(self):
        a={"sprite":"idle","talk_sprite":"speak","animations":{"talk":{"frames":["speak"],"fps":8}}}
        self.assertEqual(r.sprite_at(a,"talk",.1,False),"idle")
        a["mouth_poses"]={"closed":"c","mid":"m","open":"o"}
        self.assertEqual(r.sprite_at(a,"talk",.1,True,"mid"),"m")
        self.assertEqual(r.sprite_at(a,"talk",.1,False,"closed"),"c")
    def test_prop_follow_and_transfer(self):
        s={"seconds":2,"cast":[{"id":"a","x":70,"target_x":110,"action":"walk"},{"id":"b","x":250,"action":"idle"}]}
        l={"x":100,"y":440,"height":20,"attachment_track":[{"start":0,"end":1,"actor":"a","offset_x":20,"offset_y":-40},{"start":1,"end":2,"actor":"b","offset_x":-20,"offset_y":-40}]}
        self.assertEqual(r.layer_pose(s,l,0)[:3],(90,400,20))
        self.assertEqual(r.layer_pose(s,l,1.5)[:3],(230,400,20))
    def test_motion_guard_not_camera_only(self):
        p={"title":"","require_motion":True,"visual_mode":"2.5d","scenes":[{"setting":"san-que","seconds":1,"camera":{"pan_start":0,"pan_end":25},"cast":[]}]}
        self.assertFalse(r.motion_report(p)["ok"])
        p["actors"]={"x":{"shirt":"red"}};p["scenes"][0]["cast"]=[{"id":"x","action":"wave","x":180}]
        self.assertTrue(r.motion_report(p)["ok"])
    def test_real_pose_evidence(self):
        p=r.load(ROOT/"assets/mau-animation.json");p["scenes"]=p["scenes"][:1]
        report=r.motion_report(p)
        self.assertIn("body_poses",report["scenes"][0]["evidence"])
        self.assertTrue(report["ok"])
    def test_bad_prop_actor(self):
        p=json.loads((ROOT/"assets/mau-art.json").read_text());p["scenes"][0]["layers"]=[{"asset":"nam","role":"front","attachment_track":[{"start":0,"end":1,"actor":"missing"}]}]
        with self.assertRaises(ValueError):r.validate(p)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and Path(FONT).is_file(),"ffmpeg/font")
    def test_landscape_actual_720p_60fps(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            # Layout fixture only: calibrated sprite against a plain wide plate.
            Image.new("RGB",(640,360),"#102a43").save(root/"bg.png")
            im=Image.new("RGBA",(40,80));ImageDraw.Draw(im).rectangle((5,5,34,74),fill="red");im.save(root/"actor.png")
            data={"title":"","assets":{"bg":"bg.png","actor":"actor.png"},"actors":{"a":{"sprite":"actor","sprite_height":120}},"scenes":[{"setting":"custom","background_asset":"bg","seconds":.5,"cast":[{"id":"a","x":80,"action":"walk","target_x":120}]}]}
            p=root/"project.json";p.write_text(json.dumps(data));proj=r.load(p)
            frames=r.render(proj,root/"landscape.mp4",FONT,1280,720,60)
            self.assertEqual((frames["width"],frames["height"],frames["frames"],frames["fps"]),(1280,720,30,60))
            img=r.frame(proj,proj["scenes"][0],0,FONT,(640,360))
            pixels=img.load();xs=[];ys=[]
            for y in range(img.height):
                for x in range(img.width):
                    rr,gg,bb=pixels[x,y]
                    if rr>180 and gg<50 and bb<50:xs.append(x);ys.append(y)
            self.assertTrue(xs);self.assertAlmostEqual((max(xs)-min(xs)+1)/(max(ys)-min(ys)+1),30/70,delta=.08)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and Path(FONT).is_file(),"ffmpeg/font")
    def test_audio_required_and_silent_rejected(self):
        d={"title":"","require_audio":True,"scenes":[{"setting":"san-que","seconds":.5,"cast":[]}]}
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with self.assertRaises(ValueError):r.render(d,root/"x.mp4",FONT,360,640,60)
            wav=root/"voice.wav"
            with wave.open(str(wav),"wb") as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(bytes(8000))
            with self.assertRaises(ValueError):r.render(d,root/"x.mp4",FONT,360,640,60,wav)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe") and Path(FONT).is_file(),"ffmpeg/font")
    def test_actual_120fps(self):
        p={"title":"","require_motion":True,"actors":{"a":{"shirt":"#ff8060"}},"scenes":[{"setting":"san-que","seconds":.5,"cast":[{"id":"a","action":"wave"}]}]}
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"120fps.mp4";report=r.render(p,out,FONT,360,640,120)
            self.assertEqual(report["frames"],60);self.assertEqual(report["fps"],120)
            vstream=next(s for s in r.ffprobe(out)["streams"] if s["codec_type"]=="video")
            self.assertEqual(vstream["avg_frame_rate"],"120/1")
    @unittest.skipUnless(shutil.which("ffmpeg"),"ffmpeg")
    def test_60fps_voice_timing(self):
        d=json.loads((ROOT/"assets/mau-giong.json").read_text())
        def fixture(text,name,path):
            with wave.open(str(path),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000)
                w.writeframes(b"".join(struct.pack("<h",int(3500*math.sin(i*.2))) for i in range(24000)))
        with tempfile.TemporaryDirectory() as td:
            out=Path(td)/"voice";report=v.make_voice(d,out,fixture,60)
            t=json.loads((out/"timeline.json").read_text())
            self.assertTrue(t["scenes"][0]["mouth_track"])
            with wave.open(str(out/"voice.wav"),"rb") as w:self.assertAlmostEqual(w.getnframes()/48000,report["duration"],places=8)

if __name__=="__main__":unittest.main()
