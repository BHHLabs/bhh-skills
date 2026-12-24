import json,tempfile,unittest,zipfile,io
from pathlib import Path
from PIL import Image,ImageDraw
from export_sprites import export
from inspect_image import inspect
class SpriteTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.sheet=self.root/'sheet.png';self.man=self.root/'sprites.json';self.out=self.root/'result.zip'
        im=Image.new('RGBA',(48,24));d=ImageDraw.Draw(im);d.rectangle((4,4,15,15),fill=(255,0,0,255));d.rectangle((28,4,39,15),fill=(0,255,0,255));im.save(self.sheet)
        self.rows=[{'name':'part1','box':[0,0,22,22]},{'name':'part2','box':[24,0,46,22]}];self.write()
    def tearDown(self):self.tmp.cleanup()
    def write(self):self.man.write_text(json.dumps({'sprites':self.rows}))
    def test_export(self):
        self.assertEqual(export(self.sheet,self.man,self.out)['png_files'],8)
        with zipfile.ZipFile(self.out) as z:
            self.assertIsNone(z.testzip())
            for scale in (4,3,2,1):
                with Image.open(io.BytesIO(z.read(f'x{scale}/part1.png'))) as p:self.assertEqual(p.size,(6*scale,6*scale));self.assertIn('A',p.getbands())
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
    def test_bad_name(self):
        self.rows[1]['name']='../bad';self.write()
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
        self.assertFalse(self.out.exists())
    def test_overlap(self):
        self.rows[1]['box']=[20,0,46,22];self.write()
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
    def test_crop_edge(self):
        self.rows[0]['box']=[4,4,22,22];self.write()
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
    def test_blank(self):
        self.rows=[{'name':'blank','box':[0,0,4,4]}];self.write()
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
    def test_inspect_alpha(self):self.assertTrue(inspect(self.sheet)['has_transparency'])
    def test_opaque(self):
        Image.new('RGB',(48,24)).save(self.sheet)
        self.assertFalse(inspect(self.sheet)['has_transparency'])
        with self.assertRaises(ValueError):export(self.sheet,self.man,self.out)
if __name__=='__main__':unittest.main()
