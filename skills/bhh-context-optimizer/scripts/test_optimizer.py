import unittest
from optimize import optimize,count
class Tests(unittest.TestCase):
 def test_duplicate(self):
  r={'role':'tool','content':'abc','disposable':True,'source':'a'}
  k,o=optimize([r,r]); self.assertEqual(len(k),1); self.assertEqual(o[0]['index'],1)
 def test_protected(self):
  for r in [{'role':'user','content':'a'},{'role':'tool','content':'a','pinned':True,'disposable':True},{'role':'tool','content':'a'}]:
   self.assertEqual(len(optimize([r,r])[0]),2)
 def test_unicode(self): self.assertEqual(count('é'),2)
 def test_source(self):
  r={'role':'tool','content':'abc','disposable':True,'source':'a'}
  self.assertEqual(len(optimize([r,dict(r,source='b')])[0]),2)
