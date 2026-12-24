import unittest
from contrast import contrast, evaluate, luminance

def pair(fg="#fff", bg="#000", kind="normal", name="text"):
    return {"name":name,"foreground":fg,"background":bg,"kind":kind}

class ContrastTests(unittest.TestCase):
    def test_black_white(self): self.assertAlmostEqual(contrast("#000","#fff"),21)
    def test_same(self): self.assertEqual(contrast("#123456","#123456"),1)
    def test_symmetry(self): self.assertEqual(contrast("#145a46","#fff"),contrast("#fff","#145a46"))
    def test_short_hex(self): self.assertAlmostEqual(luminance("#abc"),luminance("#aabbcc"))
    def test_normal_pass(self): self.assertTrue(evaluate({"pairs":[pair("#767676","#fff")]})[0]["pass"])
    def test_normal_fail(self): self.assertFalse(evaluate({"pairs":[pair("#777777","#fff")]})[0]["pass"])
    def test_large_pass(self): self.assertTrue(evaluate({"pairs":[pair("#888","#fff","large")]})[0]["pass"])
    def test_nontext_fail(self): self.assertFalse(evaluate({"pairs":[pair("#ccc","#fff","nontext")]})[0]["pass"])
    def test_bad_color(self): 
        for val in ("#ffff","transparent","rgb(0,0,0)",None,"#GGG"):
            with self.subTest(val=val), self.assertRaises(ValueError): luminance(val)
    def test_duplicate_name(self):
        with self.assertRaises(ValueError): evaluate({"pairs":[pair(),pair()]})
    def test_empty(self):
        with self.assertRaises(ValueError): evaluate({"pairs":[]})
    def test_unknown_kind(self):
        with self.assertRaises(ValueError): evaluate({"pairs":[pair(kind="maybe")]})
    def test_unhashable_kind(self):
        with self.assertRaises(ValueError): evaluate({"pairs":[pair(kind=[])]})
    def test_missing_background(self):
        with self.assertRaises(ValueError): evaluate({"pairs":[{"name":"a","kind":"normal","foreground":"#fff"}]})

if __name__ == "__main__": unittest.main()
