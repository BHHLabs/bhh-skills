import unittest
from optimize import optimize
class Regression(unittest.TestCase):
    def test_preserves_revision(self):
        a={'role':'tool','source':'doc','content':'same','disposable':True,'revision':'1'}
        self.assertEqual(len(optimize([a,dict(a,revision='2')])[0]),2)
    def test_preserves_id_and_scope(self):
        a={'role':'tool','source':'doc','content':'same','disposable':True,'id':'one','scope':'public'}
        self.assertEqual(len(optimize([a,dict(a,id='two'),dict(a,scope='internal')])[0]),3)
    def test_structured_source(self):
        a={'role':'tool','source':{'ref':'doc'},'content':'same','disposable':True}
        self.assertEqual(len(optimize([a,dict(a)])[0]),1)
    def test_bad_input(self):
        for x in ({},[7],[{'role':'tool'}]):
            with self.assertRaises(ValueError):optimize(x)
    def test_malformed_pinned(self):
        a={'role':'tool','content':'x','disposable':True,'pinned':None}
        self.assertEqual(len(optimize([a,a])[0]),2)
if __name__=='__main__':unittest.main()
