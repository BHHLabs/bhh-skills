import unittest
from check import validate
class Regression(unittest.TestCase):
    def test_chain(self):
        rows=[{'id':str(i),'depends_on':[str(i-1)] if i else [],'cost':0,'effect':'read','approval':False} for i in range(10000)]
        d={'budget':0,'currency':'VND','steps':rows}
        self.assertEqual(validate(d),[])
        rows[0]['depends_on']=['9999'];self.assertEqual(validate(d),['dependency_cycle'])
    def test_unknown(self):
        self.assertEqual(validate({'budget':0,'currency':'VND','steps':[{'id':'a','depends_on':['b'],'cost':0,'effect':'read','approval':False}]}),['unknown_dependency'])
if __name__=='__main__':unittest.main()
