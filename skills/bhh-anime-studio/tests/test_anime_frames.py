import copy, json, math, shutil, struct, subprocess, sys, tempfile, unittest, wave
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import anime_frames as a

class TestFrames(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        # Pure geometry fixture for frame timing only, not anime artwork.
        for i in range(3):
            im=Image.new("RGB",(360,640),(20,40,60));draw=ImageDraw.Draw(im)
            draw.ellipse((20+i*80,200,80+i*80,260),fill=(255,180,40));im.save(self.root/f"p{i}.png")
        self.doc={"fps":60,"size":[360,640],"require_audio":False,
                  "shots":[{"id":"s1","drawing_fps":12,"frames":[{"file":"p0.png","exposure":2},{"file":"p1.png","exposure":2},{"file":"p2.png","exposure":2}]}]}
        self.path=self.root/"project.json"
    def tearDown(self):self.tmp.cleanup()
    def write(self,doc=None):self.path.write_text(json.dumps(self.doc if doc is None else doc));return self.path
    def test_60fps_distinct_drawings(self):
        _,_,_,r=a.load_project(self.write())
        self.assertEqual(r["output_frames"],30)
        self.assertEqual(r["unique_drawings"],3)
        self.assertEqual(r["drawing_changes"],2)
        self.assertEqual(r["duration"],.5)
    def test_30fps_noninteger_hold_exact_total(self):
        doc=copy.deepcopy(self.doc);doc["fps"]=30
        _,entries,_,r=a.load_project(self.write(doc));self.assertEqual(len(entries),15)
    def test_no_audio_when_required(self):
        doc=copy.deepcopy(self.doc);doc["require_audio"]=True
        with self.assertRaises(ValueError):a.load_project(self.write(doc))
    def test_path_and_static_rejected(self):
        for change in [lambda d:d["shots"][0]["frames"][0].update(file="../p0.png"),lambda d:d["shots"][0].update(frames=[{"file":"p0.png","exposure":6}]),lambda d:d["shots"][0]["frames"][0].update(exposure=0)]:
            doc=copy.deepcopy(self.doc);change(doc)
            with self.assertRaises(ValueError):a.load_project(self.write(doc))
    def test_transparency_rejected(self):
        Image.new("RGBA",(360,640),(20,40,60,0)).save(self.root/"p1.png")
        with self.assertRaises(ValueError):a.load_project(self.write())
    def test_srt_validation(self):
        sub=self.root/"test.srt";sub.write_text("1\n00:00:00,000 --> 00:00:00,450\nXin chào!\n",encoding="utf-8")
        self.assertEqual(a.validate_srt(sub,.5),1)
        with self.assertRaises(ValueError):a.validate_srt(sub,.2)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_actual_mp4_60fps(self):
        out=self.root/"demo.mp4";r=a.render(self.write(),out)
        self.assertEqual(r["output_frames"],30);self.assertFalse(r["audio_stream"])
        self.assertEqual(r["codec"],"h264")
        with self.assertRaises(FileExistsError):a.render(self.path,out)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_subtitle_burn_in(self):
        filters=subprocess.check_output(["ffmpeg","-hide_banner","-filters"],stderr=subprocess.STDOUT,text=True)
        if " subtitles " not in filters:self.skipTest("libass required")
        doc=copy.deepcopy(self.doc);doc["subtitles"]="subs.srt"
        (self.root/"subs.srt").write_text("1\n00:00:00,000 --> 00:00:00,450\nXin chào!\n",encoding="utf-8")
        r=a.render(self.write(doc),self.root/"subs.mp4")
        self.assertEqual(r["subtitle_cues"],1)
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_audio_mux_and_silence(self):
        doc=copy.deepcopy(self.doc);doc["fps"]=30;doc["audio"]="voice.wav";doc["require_audio"]=True
        def audio(silent):
            with wave.open(str(self.root/"voice.wav"),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
                w.writeframes(bytes(16000) if silent else b"".join(struct.pack("<h",int(3000*math.sin(i*.12))) for i in range(8000)))
        audio(True)
        with self.assertRaises(ValueError):a.render(self.write(doc),self.root/"bad.mp4")
        audio(False)
        r=a.render(self.write(doc),self.root/"audio.mp4");self.assertTrue(r["audio_stream"]);self.assertEqual(r["output_frames"],15)

if __name__=="__main__":unittest.main()
