import json,math,shutil,struct,subprocess,sys,tempfile,unittest,wave
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import voice_studio as v

def fixture(text,voice,path):
    # Pure tone fixture: validates actual WAV timing, not speech synthesis.
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000)
        w.writeframes(b"".join(struct.pack("<h",int(2500*math.sin(i*.17))) for i in range(8000)))

class VoiceTest(unittest.TestCase):
    def test_default_and_alias(self):
        self.assertEqual(v.validate_lines([{"text":"Chào!"}], "vieneu-turbo")[0]["voice"],"Thiện Minh")
        self.assertEqual(v.validate_lines([{"text":"Chào!","voice":"Anh Khôi"}], "vieneu-turbo")[0]["voice"],"Thiện Minh")
    def test_unknown(self):
        for rows in [[{"text":"Chào!","voice":"Thiện Minh"}], [{"text":""}],[{"text":"a"*151}],[{"text":"a","extra":2}]]:
            with self.assertRaises(ValueError):v.validate_lines(rows,"korva")
    def test_preflight_no_model(self):
        self.assertFalse(v.preflight("vieneu-turbo")["model_cache_verified"])
    def test_srt(self):
        self.assertEqual(v.format_srt(61.123),"00:01:01,123")
    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg needed")
    def test_batch_timing(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)/"out"
            result=v.build([{"text":"Xin chào","voice":"gia_bao"},{"text":"Tạm biệt","voice":"khanh_vy"}],"korva",target,fixture)
            self.assertAlmostEqual(result["seconds"],1.2)
            with wave.open(str(target/"voice.wav"),"rb") as w:self.assertEqual(w.getnframes(),57600);self.assertEqual(w.getframerate(),48000)
            self.assertAlmostEqual(result["lines"][1]["start"],.7)
            self.assertIn("00:00:00,700 --> 00:00:01,200",(target/"subtitles.srt").read_text())
            with self.assertRaises(FileExistsError):v.build([{"text":"a"}],"korva",target,fixture)
    @unittest.skipUnless(shutil.which("ffmpeg"),"FFmpeg needed")
    def test_silence_is_error_not_success(self):
        def silent(text,voice,path):
            with wave.open(str(path),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(bytes(16000))
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"out"
            with self.assertRaises(ValueError):v.build([{"text":"a"}],"korva",out,silent)
            self.assertFalse(out.exists())

if __name__=="__main__":unittest.main()
