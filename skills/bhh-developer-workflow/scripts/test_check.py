import unittest
from check import validate

CASES = [({'files': ['src/a.py'], 'acceptance': ['works'], 'checks': ['test']}, True), ({'files': ['../a'], 'acceptance': ['works'], 'checks': ['test']}, False), ({'files': ['C:/a'], 'acceptance': ['works'], 'checks': ['test']}, False), ({'files': ['a'], 'acceptance': [], 'checks': ['test']}, False)]

class Checks(unittest.TestCase):
    def test_cases(self):
        for data, expected in CASES:
            with self.subTest(data=data):
                self.assertEqual(not validate(data), expected)

if __name__ == "__main__":
    unittest.main()
