import copy, json, math, shutil, struct, sys, tempfile, unittest, wave
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import anime_motion as m
import anime_frames as f

class MotionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.r=Path(self.tmp.name)
        # Non-art test fixture; never present it as an anime character.
        Image.new("RGB",(360,640),"#173349").save(self.r/"bg.png")
        for name,size,color in [("body",(60,90),"orange"),("head",(44,44),"yellow"),("arm",(18,50),"green")]:
            Image.new("RGBA",size,color).save(self.r/f"{name}.png")
        for name,height in [("closed",1),("mid",4),("open",9)]:
            im=Image.new("RGBA",(20,12));ImageDraw.Draw(im).ellipse((2,6-height//2,18,6+height//2),fill="black");im.save(self.r/f"{name}.png")
        with wave.open(str(self.r/"voice.wav"),"wb") as w:
            w.setnchannels(1);w.setsampwidth(2);w.setframerate(12000)
            # Timing fixture: silence, lower peak, higher peak. Not TTS.
            w.writeframes(b"".join(struct.pack("<h",int((0 if i<4000 else 2500 if i<8000 else 9000)*math.sin(i*.21))) for i in range(12000)))
        self.d={"size":[360,640],"fps":30,"drawing_fps":12,"seconds":1,"background":"bg.png","audio":"voice.wav","require_audio":True,"parts":[
            {"id":"body","anchor":[180,320],"pivot":[30,45],"z":1,"image":"body.png","keyframes":[{"t":0,"x":0},{"t":1,"x":20,"angle":12,"ease":"smooth"}]},
            {"id":"head","parent":"body","anchor":[0,-65],"pivot":[22,22],"z":3,"image":"head.png","keyframes":[{"t":0,"angle":0},{"t":1,"angle":-10}]},
            {"id":"arm","parent":"body","anchor":[30,-30],"pivot":[9,5],"z":2,"image":"arm.png","keyframes":[{"t":0,"angle":0},{"t":.5,"angle":75},{"t":1,"angle":0}]},
            {"id":"mouth","parent":"head","anchor":[0,10],"pivot":[10,6],"z":4,"mouth":{"mode":"audio","states":{k:f"{k}.png" for k in ["closed","mid","open"]}}}
        ]}
        self.path=self.r/"rig.json"
    def tearDown(self):self.tmp.cleanup()
    def write(self,d=None):
        self.path.write_text(json.dumps(self.d if d is None else d));return self.path
    def test_parent_transform(self):
        a=m.matrix({"angle":90,"scale":1,"tx":100,"ty":100})
        b=m.matrix({"angle":0,"scale":1,"tx":10,"ty":0},a)
        self.assertAlmostEqual(b[4],100);self.assertAlmostEqual(b[5],110)
        inv=m.inverse_affine(b,(5,7));self.assertAlmostEqual(inv[0]*100+inv[1]*110+inv[2],5)
    def test_actual_body_and_mouth(self):
        rig=m.prepare(self.write())
        states=rig["objects"]["mouth"]["states"]
        self.assertEqual(states[:4],["closed"]*4)
        self.assertEqual(states[4:8],["mid"]*4)
        self.assertEqual(states[8:],["open"]*4)
        imgs=[m.frame(rig,i).tobytes() for i in [0,4,8,11]]
        self.assertEqual(len(set(imgs)),4)
        self.assertEqual(m.describe(rig)["mouth_changes"],{"mouth":2})
    def test_cues_and_speaker_windows(self):
        d=copy.deepcopy(self.d);d["parts"][-1]["mouth"]["speaker_windows"]=[{"start":.66,"end":1}]
        rig=m.prepare(self.write(d));self.assertEqual(rig["objects"]["mouth"]["states"][:8],["closed"]*8)
        d["parts"][-1]["mouth"]["mode"]="cues";d["parts"][-1]["mouth"]["cues"]=[{"start":.25,"end":.5,"state":"mid"}]
        rig=m.prepare(self.write(d));self.assertEqual(rig["objects"]["mouth"]["states"][3:6],["mid"]*3)
    def test_hierarchy_validation(self):
        for parent in ["mouth","missing"]:
            d=copy.deepcopy(self.d);d["parts"][0]["parent"]=parent
            with self.assertRaises(ValueError):m.prepare(self.write(d))
    def test_missing_wav_invalid_asset_and_duplicate_key(self):
        for change in [lambda d:d.pop("audio"),lambda d:d["parts"][0].update(image="../outside.png"),lambda d:d["parts"][0]["keyframes"].append({"t":1,"angle":5})]:
            d=copy.deepcopy(self.d);change(d)
            with self.assertRaises(ValueError):m.prepare(self.write(d))
    def test_multiple_mouth_requires_windows(self):
        d=copy.deepcopy(self.d);part=copy.deepcopy(d["parts"][-1]);part["id"]="mouth2";d["parts"].append(part)
        with self.assertRaises(ValueError):m.prepare(self.write(d))
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_landscape_720p_1080p(self):
        for size,fps in [([1280,720],30),([1920,1080],60)]:
            d=copy.deepcopy(self.d);d["size"]=size;d["fps"]=fps
            d["parts"][0]["anchor"]=[size[0]//2,size[1]//2+20]
            Image.new("RGB",tuple(size),"#173349").save(self.r/"bg.png")
            out=self.r/f"sequence-{fps}"
            m.build(self.write(d),out)
            r=f.render(out/"project.json",self.r/f"landscape-{fps}.mp4")
            self.assertEqual((r["width"],r["height"]),tuple(size))
            self.assertEqual(r["output_frames"],fps)
            self.assertTrue(r["audio_stream"])
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),"FFmpeg required")
    def test_build_and_render_real_frames(self):
        out=self.r/"sequence";r=m.build(self.write(),out)
        self.assertEqual(r["drawing_frames"],12)
        self.assertEqual(len(list((out/"frames").glob("*.png"))),12)
        manifest=out/"project.json"
        report=f.render(manifest,self.r/"clip.mp4")
        self.assertEqual(report["output_frames"],30);self.assertTrue(report["audio_stream"])
        self.assertGreater(report["unique_drawings"],4)
        with self.assertRaises(FileExistsError):m.build(self.path,out)

if __name__=="__main__":unittest.main()
