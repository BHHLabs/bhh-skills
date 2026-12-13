import unittest
from check import validate

CASES = [({'duration_ms': 10000, 'aspect': '9:16', 'shots': [{'start_ms': 0, 'end_ms': 5000, 'visual': 'Original illustration', 'rights': 'original'}, {'start_ms': 5000, 'end_ms': 10000, 'visual': 'Original title card', 'rights': 'original'}]}, True), ({'duration_ms': 10000, 'aspect': '9:16', 'shots': [{'start_ms': 1, 'end_ms': 5000, 'visual': 'Original illustration', 'rights': 'original'}, {'start_ms': 5000, 'end_ms': 10000, 'visual': 'Original title card', 'rights': 'original'}]}, False), ({'duration_ms': 10000, 'aspect': '9:16', 'shots': [{'start_ms': 0, 'end_ms': 6000, 'visual': 'Original illustration', 'rights': 'original'}, {'start_ms': 5000, 'end_ms': 10000, 'visual': 'Original title card', 'rights': 'original'}]}, False), ({'duration_ms': 10000, 'aspect': '9:16', 'shots': [{'start_ms': 0, 'end_ms': 5000, 'visual': 'Original illustration', 'rights': 'unknown'}, {'start_ms': 5000, 'end_ms': 10000, 'visual': 'Original title card', 'rights': 'original'}]}, False), ({'duration_ms': 11000, 'aspect': '9:16', 'shots': [{'start_ms': 0, 'end_ms': 5000, 'visual': 'Original illustration', 'rights': 'original'}, {'start_ms': 5000, 'end_ms': 10000, 'visual': 'Original title card', 'rights': 'original'}]}, False)]

class Checks(unittest.TestCase):
    def test_cases(self):
        for data, expected in CASES:
            with self.subTest(data=data):
                self.assertEqual(not validate(data), expected)

if __name__ == "__main__":
    unittest.main()
