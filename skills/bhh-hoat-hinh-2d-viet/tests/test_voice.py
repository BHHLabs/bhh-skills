import copy, json, math, shutil, struct, sys, tempfile, unittest, wave
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/"scripts"))
import voice
SAMPLE=json.loads((ROOT/"assets/mau-giong.json").read_text(encoding="utf-8"))

def fixture(text, name, path):
    # Synthetic tone ONLY as a timing fixture, not actual speech or TTS evidence.
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000)
        w.writeframes(b"".join(struct.pack("<h",int(3000*math.sin(i/20))) for i in range(144000)))

@unittest.skipUnless(shutil.which("ffmpeg"),"cần ffmpeg")
class TestVoice(unittest.TestCase):
    def test_timing(self):
        p=copy.deepcopy(SAMPLE)
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"new"
            res=voice.make_voice(p,out,fixture)
            new=json.loads((out/"timeline.json").read_text())
            with wave.open(str(out/"voice.wav")) as w:
                self.assertEqual(w.getnframes(),round(res["duration"]*48000))
                self.assertEqual(w.getframerate(),48000)
            self.assertEqual(res["lines"],2)
            for s,original in zip(new["scenes"],p["scenes"]):
                self.assertGreaterEqual(s["seconds"],3.45)
                self.assertEqual(s["cues"][0]["text"],original["dialogue"][0]["text"])
                self.assertEqual(s["cues"][0]["end"],3)
                self.assertEqual(s["speech"][0]["id"],original["dialogue"][0]["speaker"])
            self.assertEqual(p,SAMPLE)
            with self.assertRaises(FileExistsError):voice.make_voice(p,out,fixture)
    def test_multiple_lines(self):
        p=copy.deepcopy(SAMPLE)
        p["scenes"][0]["dialogue"].append({"speaker":"mai","text":"Vâng ạ!"})
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"new"
            voice.make_voice(p,out,fixture)
            cues=json.loads((out/"timeline.json").read_text())["scenes"][0]["cues"]
            self.assertAlmostEqual(cues[1]["start"],3.2)
            self.assertAlmostEqual(cues[1]["end"],6.2)
            speech=json.loads((out/"timeline.json").read_text())["scenes"][0]["speech"]
            self.assertEqual([x["id"] for x in speech],["nam"]) # Mai not on-screen
    def test_no_speech(self):
        p=copy.deepcopy(SAMPLE)
        for s in p["scenes"]:s["dialogue"]=[]
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):voice.make_voice(p,Path(tmp)/"new",fixture)
    def test_silent_rejected(self):
        def silent(text,name,path):
            with wave.open(str(path),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(bytes(96000))
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"new"
            with self.assertRaises(ValueError):voice.make_voice(SAMPLE,out,silent)
            self.assertFalse(out.exists())
    def test_unknown_speaker(self):
        p=copy.deepcopy(SAMPLE);p["scenes"][0]["dialogue"][0]["speaker"]="unknown"
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):voice.make_voice(p,Path(tmp)/"new",fixture)
    def test_voice_mapping(self):
        self.assertEqual(voice.dialogue(SAMPLE["scenes"][1],SAMPLE["voices"],"default")[0][1],"Trúc Ly")
    def test_legacy_caption(self):
        self.assertEqual(voice.dialogue({"caption":"Xin chào"},{}, "Thiện Minh"),[("Xin chào","Thiện Minh",None)])
    def test_explicit_silent(self):
        self.assertEqual(voice.dialogue({"caption":"Xin chào","dialogue":[]},{}, "Thiện Minh"),[])

    def test_narrator_no_mouth_motion(self):
        p=copy.deepcopy(SAMPLE)
        p["scenes"][0]["dialogue"]=[{"text":"Trời sáng."}]
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"new";voice.make_voice(p,out,fixture)
            s=json.loads((out/"timeline.json").read_text())["scenes"][0]
            self.assertEqual(s["speech"],[])
    def test_talk_timing_validation(self):
        p=copy.deepcopy(SAMPLE)
        p["scenes"][0]["speech"]=[{"id":"mai","start":0,"end":1}]
        with self.assertRaises(ValueError):voice.validate(p)
