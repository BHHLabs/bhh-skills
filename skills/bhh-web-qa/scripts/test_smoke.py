import copy
import unittest
from smoke import origin, config, same_origin

BASE = {"url": "http://127.0.0.1:8765/", "viewports": [320,390], "visible": ["h1"], "timeout_ms": 3000}

class Validation(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(config(BASE), BASE)
    def test_remote_and_credentials(self):
        for url in ("https://example.com", "file:///tmp/x", "http://localhost.evil.test", "http://u:p@localhost", "http://127.0.0.1:bad"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                origin(url)
    def test_same_origin(self):
        o = origin(BASE["url"])
        self.assertTrue(same_origin("http://127.0.0.1:8765/foo", o))
        self.assertFalse(same_origin("http://127.0.0.1:8766", o))
        self.assertFalse(same_origin("https://example.org", o))
    def test_bounds(self):
        for key, val in (("viewports", [True]), ("viewports", [320,320]), ("viewports",[2000]), ("visible", []), ("visible", [1]), ("timeout_ms", 999), ("timeout_ms", True), ("url", "http://localhost/?token=x")):
            case = copy.deepcopy(BASE)
            case[key] = val
            with self.subTest(key=key,val=val), self.assertRaises(ValueError):
                config(case)
