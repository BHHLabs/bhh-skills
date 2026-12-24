import shutil,subprocess,tempfile,unittest
from pathlib import Path
from assemble import assemble
from inspect_video import inspect
@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg missing')
class VideoTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.a=self.root/'a.mp4';self.b=self.root/'b.mp4';self.o=self.root/'out.mp4'
        self.make(self.a,'32x32');self.make(self.b,'32x32')
    def tearDown(self):self.tmp.cleanup()
    def make(self,p,size):
        subprocess.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=c=red:s='+size+':r=10:d=0.4','-an','-c:v','mpeg4',str(p)],check=True)
    def test_concat(self):
        assemble(self.o,[self.a,self.b]);r=inspect(self.o);self.assertTrue(r['decoded']);self.assertAlmostEqual(float(r['metadata']['format']['duration']),0.8,delta=0.15)
        with self.assertRaises(ValueError):assemble(self.o,[self.a])
    def test_mismatch(self):
        c=self.root/'c.mp4';self.make(c,'64x32')
        with self.assertRaises(ValueError):assemble(self.o,[self.a,c])
        self.assertFalse(self.o.exists())
    def test_no_remote(self):
        with self.assertRaises(ValueError):inspect('https://example.invalid/video.mp4')
if __name__=='__main__':unittest.main()
