import copy,hashlib,tempfile,unittest
from pathlib import Path
from plan import preflight
class PlanTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.m={'schema_version':'1.0','currency':'VND','budget':10,'duration_ms':100,'scenes':[{'id':'s1','duration_ms':100,'state':'planned','estimate':0,'actual_cost':None,'input_version':'v1'}]}
    def tearDown(self):self.tmp.cleanup()
    def test_free_plan(self):self.assertTrue(preflight(self.m,self.root)['ok'])
    def test_budget(self):
        self.m['scenes'][0]['estimate']=11;self.assertFalse(preflight(self.m,self.root)['ok'])
    def test_pending_blocks(self):
        self.m['scenes'][0].update(state='unknown',job_id='a',estimate=3)
        r=preflight(self.m,self.root);self.assertEqual(r['reserved'],3);self.assertFalse(r['ok'])
    def test_bad_timeline(self):
        self.m['duration_ms']=101
        with self.assertRaises(ValueError):preflight(self.m,self.root)
    def test_duplicate(self):
        self.m['scenes'].append(copy.deepcopy(self.m['scenes'][0]))
        with self.assertRaises(ValueError):preflight(self.m,self.root)
    def test_hash_and_version(self):
        p=self.root/'clip.bin';p.write_bytes(b'test')
        self.m['scenes'][0].update(state='verified',actual_cost=0,artifact='clip.bin',sha256=hashlib.sha256(b'test').hexdigest(),artifact_input_version='v1',qa_reviewed=True)
        self.assertEqual(preflight(self.m,self.root)['hash_verified_count'],1)
        self.m['scenes'][0]['artifact_input_version']='v0'
        with self.assertRaises(ValueError):preflight(self.m,self.root)
        self.m['scenes'][0]['artifact_input_version']='v1';p.write_bytes(b'wrong')
        with self.assertRaises(ValueError):preflight(self.m,self.root)
    def test_traversal(self):
        self.m['scenes'][0].update(state='verified',actual_cost=0,artifact='../fake',sha256='0'*64,artifact_input_version='v1',qa_reviewed=True)
        with self.assertRaises(ValueError):preflight(self.m,self.root)
    def test_unknown_cost(self):
        self.m['scenes'][0].update(state='rendered',actual_cost=None)
        with self.assertRaises(ValueError):preflight(self.m,self.root)
if __name__=='__main__':unittest.main()
