import json, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import voice_catalog

class VoiceCatalogTest(unittest.TestCase):
    def test_counts_and_safe_metadata(self):
        data = voice_catalog.load_catalog()
        self.assertEqual({k:len(v["voices"]) for k,v in data["engines"].items()},
                         {"vieneu-turbo":25,"vieneu-nano":11,"korva":10})
        for eng, info in data["engines"].items():
            ids = [r["id"] for r in info["voices"]]
            self.assertEqual(len(ids),len(set(ids)))
            self.assertIn(info["default"],ids)
            for r in info["voices"]:
                self.assertEqual(set(r),{"id","name","gender","region","character","aliases"})
    def test_role_presets(self):
        data = voice_catalog.load_catalog()
        for eng, roles in data["suggested_roles"].items():
            for voice in roles.values():
                self.assertEqual(voice_catalog.resolve(eng, voice),voice)
    def test_alias(self):
        self.assertEqual(voice_catalog.resolve("vieneu-turbo","Anh Khôi"),"Thiện Minh")
        self.assertEqual(voice_catalog.resolve("vieneu-nano","Anh Khôi"),"Anh Khôi")
    def test_unknown_is_not_substituted(self):
        for engine, voice in [("korva","Trúc Ly"),("vieneu-nano","Thiện Minh"),("bad","gia_bao")]:
            with self.assertRaises(ValueError): voice_catalog.resolve(engine,voice)
    def test_read_catalog_without_site_packages(self):
        output=subprocess.check_output([sys.executable,"-S",str(ROOT/"scripts/voice_catalog.py"),"--engine","korva","--role","narrator_female"],text=True)
        self.assertEqual(json.loads(output),{"engine":"korva","voice":"khanh_vy","runtime_tested":False})
