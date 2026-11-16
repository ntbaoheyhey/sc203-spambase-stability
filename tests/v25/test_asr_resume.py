import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from asr_resume import key,load_resume,reference_key


class ResumeTests(unittest.TestCase):
    def setUp(self):self.spec=json.loads(Path('asr-resume-fixture.json').read_text())

    def test_exact_real_checkpoint(self):
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp);rows,mapping,timings,refs,languages=load_resume(self.spec,out)
            self.assertEqual((len(rows),len(mapping),len(timings)),(121,121,2))
            self.assertEqual(hashlib.sha256((out/'records.jsonl').read_bytes()).hexdigest(),self.spec['resume']['file_hashes']['records.jsonl'])
            self.assertEqual(len(languages),3);self.assertTrue(refs)

    def test_corrupt_checkpoint_rejected(self):
        self.spec['resume']['files']['records.jsonl']+=' '
        with tempfile.TemporaryDirectory() as temp,self.assertRaises(AssertionError):load_resume(self.spec,Path(temp))

    def test_duplicate_identity_rejected(self):
        rows=self.spec['resume']['files']['records.jsonl'].splitlines();rows[-1]=rows[0]
        body='\n'.join(rows)+'\n';self.spec['resume']['files']['records.jsonl']=body
        self.spec['resume']['file_hashes']['records.jsonl']=hashlib.sha256(body.encode()).hexdigest()
        with tempfile.TemporaryDirectory() as temp,self.assertRaises(AssertionError):load_resume(self.spec,Path(temp))

    def test_order_and_reference_scope(self):
        row=json.loads(self.spec['resume']['files']['records.jsonl'].splitlines()[0]);other=copy.deepcopy(row)
        other['swapped']=not other['swapped'];self.assertNotEqual(key(row),key(other))
        other.update(substrate='Cv',case='injected');self.assertEqual(reference_key(other)[1],'C')
        other['case']='identical';self.assertEqual(reference_key(other)[1],'Cv')


if __name__=='__main__':unittest.main()
