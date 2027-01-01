import sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"scripts"))
from preflight import report
class TestPreflight(unittest.TestCase):
    def test_read_only_missing_engine(self):
        with patch("preflight.importlib.util.find_spec",return_value=None),patch("preflight.shutil.which",return_value=None):
            r=report("/missing/font.ttf")
            self.assertFalse(r["can_render_preflight"]);self.assertFalse(r["tts_packages"]["vieneu"])
    def test_report_fields(self):
        r=report();self.assertIn("can_render_preflight",r);self.assertIn("ffprobe",r)
