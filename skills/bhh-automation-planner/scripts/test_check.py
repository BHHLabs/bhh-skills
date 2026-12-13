import unittest
from check import validate

CASES = [({'currency': 'VND', 'budget': 0, 'steps': [{'id': 'read', 'depends_on': [], 'effect': 'read', 'approval': False, 'cost': 0}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, True), ({'currency': 'VND', 'budget': -1, 'steps': [{'id': 'read', 'depends_on': [], 'effect': 'read', 'approval': False, 'cost': 0}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, False), ({'currency': 'VND', 'budget': 0, 'steps': []}, False), ({'currency': 'VND', 'budget': 0, 'steps': [{'id': 'read', 'depends_on': ['draft'], 'effect': 'read', 'approval': False, 'cost': 0}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, False), ({'currency': 'VND', 'budget': 0, 'steps': [{'id': 'read', 'depends_on': [], 'effect': 'write', 'approval': False, 'cost': 0}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, False), ({'currency': 'VND', 'budget': 0, 'steps': [{'id': 'read', 'depends_on': [], 'effect': 'read', 'approval': False, 'cost': 1}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, False), ({'currency': 'VND', 'budget': 0, 'steps': [{'id': 'read', 'depends_on': ['unknown'], 'effect': 'read', 'approval': False, 'cost': 0}, {'id': 'draft', 'depends_on': ['read'], 'effect': 'read', 'approval': False, 'cost': 0}]}, False)]

class Checks(unittest.TestCase):
    def test_cases(self):
        for data, expected in CASES:
            with self.subTest(data=data):
                self.assertEqual(not validate(data), expected)

if __name__ == "__main__":
    unittest.main()
