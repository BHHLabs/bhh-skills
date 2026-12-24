import unittest
from check import validate
class Regression(unittest.TestCase):
    def test_duplicate(self):self.assertIn('duplicate_path',validate({'files':['src/a.py','src\\a.py'],'acceptance':['ok'],'checks':['test']}))
    def test_unsafe_controls(self):
        for p in ['bad\nfile','bad\x00file','src/.. /file','file.']:
            self.assertIn('unsafe_path',validate({'files':[p],'acceptance':['ok'],'checks':['test']}))
    def test_valid(self):self.assertEqual(validate({'files':['src/a.py','src/b.py'],'acceptance':['ok'],'checks':['test']}),[])
if __name__=='__main__':unittest.main()
