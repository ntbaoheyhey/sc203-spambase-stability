"""Planted gate and source-isolation checks, without audio or real scores."""
import copy
import unittest
from dev_analysis import gate, check_records


def records(delta=.04):
    result = []
    for i in range(10):
        for j in range(2):
            scores = {b:dict(ssim=.5,pq=7.,volume=1.) for b in ('input','sonicmaster','B1-0','M1')}
            scores['M1'].update(ssim=.5+delta, pq=6.95, volume=.5)
            result.append(dict(sample_id=f'{i}-{j}',source_id=str(i),attributes=['volume'],
                official_split='train',fit=dict(fitted=True),scores=scores))
    return result


class Gates(unittest.TestCase):
    def test_pass(self):
        r=gate(records(),learned=True)
        self.assertEqual(r['status'],'PASS_G2');self.assertEqual(r['sources'],10)
    def test_futility(self):
        self.assertEqual(gate(records(.01))['status'],'STOP_FUTILITY')
    def test_pq(self):
        r=records()
        for row in r:row['scores']['M1']['pq']=6.8
        self.assertEqual(gate(r,True)['checks']['pq'],'FAIL')
    def test_target(self):
        r=records()
        for row in r:row['scores']['M1']['volume']=1.06
        self.assertEqual(gate(r,True)['checks']['targets'],'FAIL')
    def test_test_split_refused(self):
        r=records();r[0]['official_split']='test'
        with self.assertRaises(AssertionError):gate(r)
    def test_no_drop_or_duplicate(self):
        r=records();ids=[v['sample_id'] for v in r]
        check_records(r,ids)
        with self.assertRaises(AssertionError):check_records(r[:-1],ids)
        with self.assertRaises(AssertionError):check_records(r+[r[0]],ids)


if __name__ == '__main__':unittest.main()
