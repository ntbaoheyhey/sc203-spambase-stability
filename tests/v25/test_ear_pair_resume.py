import copy,hashlib,json,tempfile,unittest
from pathlib import Path
from ear_pair_resume import key,load_resume,retained_matches


class EarResumeTests(unittest.TestCase):
    def setUp(self):self.spec=json.loads(Path('e2m-resume-fixture.json').read_text())

    def test_exact_checkpoint(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows,index,completed,timings=load_resume(self.spec,Path(tmp))
            self.assertEqual((len(rows),len(index),len(completed)),(113,113,1))
            self.assertIsNone(timings[0]['wall_s'])
            self.assertEqual(hashlib.sha256((Path(tmp)/'records.jsonl').read_bytes()).hexdigest(),self.spec['resume']['file_hashes']['records.jsonl'])

    def test_bad_hash(self):
        self.spec['resume']['files']['records.jsonl']+=' '
        with tempfile.TemporaryDirectory() as tmp,self.assertRaises(AssertionError):load_resume(self.spec,Path(tmp))

    def test_duplicate_rejected(self):
        rows=self.spec['resume']['files']['records.jsonl'].splitlines();rows[-1]=rows[0]
        body='\n'.join(rows)+'\n';self.spec['resume']['files']['records.jsonl']=body
        self.spec['resume']['file_hashes']['records.jsonl']=hashlib.sha256(body.encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp,self.assertRaises(AssertionError):load_resume(self.spec,Path(tmp))

    def test_complete_source_coverage(self):
        cp=json.loads(self.spec['resume']['files']['checkpoint.json']);cp['completed_sources']=['112198']
        body=json.dumps(cp);self.spec['resume']['files']['checkpoint.json']=body
        self.spec['resume']['file_hashes']['checkpoint.json']=hashlib.sha256(body.encode()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp,self.assertRaises(AssertionError):load_resume(self.spec,Path(tmp))

    def test_slot_frames_transport(self):
        row=json.loads(self.spec['resume']['files']['records.jsonl'].splitlines()[0]);before=copy.deepcopy(row)
        self.assertTrue(retained_matches(row,row['candidate_slot'],row['common_frames'],row['transport']))
        self.assertEqual(row,before)
        for slot,frames,transport in [('invalid',row['common_frames'],row['transport']),
            (row['candidate_slot'],row['common_frames']-1,row['transport']),
            (row['candidate_slot'],row['common_frames'],{'changed':True})]:
            with self.assertRaises(AssertionError):retained_matches(row,slot,frames,transport)


if __name__=='__main__':unittest.main()
