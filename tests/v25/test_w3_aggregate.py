"""Known-answer coverage, repeat, missingness and paired-source fixtures."""
import copy
import unittest
import numpy as np
from w3_aggregate_stats import ARMS,validate_tables,interval,scalar_summary,summarize


def tables():
    sample=[dict(sample_id=str(i),source_id=str(i),cell='fixed') for i in range(3)]
    repeats=[dict(repeat_id='r0',sample_id='0')]
    tables=[]
    for times in [[None],list(range(0,30,5)),list(range(30))]:
        rows=[]
        for sid,rep in [('0',None),('1',None),('2',None),('0','r0')]:
            for arm in ARMS:
                for t in times:
                    row=dict(item_id=sid,source_id=sid,cell='fixed',arm=arm,repeat_id=rep,
                        valid_frames=1320960,trim_frames=2040,value=int(sid))
                    if t is not None:row['start_s']=t
                    rows.append(row)
        tables.append(rows)
    return tables,sample,repeats


class Aggregation(unittest.TestCase):
    def originals(self,vectors):
        return {str(i):{a:dict(values=dict(mel_ssim=1.,kl_x1000=0.,PQ=1.,PC=1.,CE=1.,CU=1.,
            visqol=4.,attributes={},clap=v.tolist())) for a in ARMS} for i,v in enumerate(vectors)}
    def test_coverage_and_repeat_exclusion(self):
        data,sample,repeats=tables();originals,n=validate_tables(*data,sample,repeats)
        self.assertEqual(len(originals),3);self.assertEqual(n,185)
    def test_missing_arm_fails(self):
        data,sample,repeats=tables();data[0].pop()
        with self.assertRaisesRegex(AssertionError,'Missing'):validate_tables(*data,sample,repeats)
    def test_duplicate_source_fails(self):
        data,sample,repeats=tables();sample[1]['source_id']='0'
        with self.assertRaisesRegex(AssertionError,'Duplicate source'):validate_tables(*data,sample,repeats)
    def test_repeat_drift_fails(self):
        data,sample,repeats=tables();data[2][-1]['value']=999
        with self.assertRaisesRegex(AssertionError,'repeat drift'):validate_tables(*data,sample,repeats)
    def test_missingness_is_not_zero(self):
        v=interval([None,2,2],100);self.assertEqual(v['n_valid'],2)
        self.assertEqual(v['n_missing'],1);self.assertEqual(v['ci95'],[2,2])
        self.assertIsNone(interval([None,None],100)['mean'])
    def test_paired_delta_cancels_source_noise(self):
        rows=[{a:{'score':float(i*100+(3 if a=='S' else 0))} for a in ARMS} for i in range(12)]
        result=scalar_summary(rows,200)
        self.assertEqual(result['contrasts_S_minus']['V']['score']['ci95'],[3,3])
    def test_pinned_rank_cutoff_is_preserved(self):
        vectors=np.zeros((3,512));vectors[:,0]=[-.001,0.,.001]
        data=self.originals(vectors)
        result=summarize(data,list(data),scalar_draws=20,fad_draws=4)
        self.assertAlmostEqual(result['absolute']['S']['fad']['mean'],2e-6,places=12)
        self.assertFalse(result['accelerated_fad_used'])
        self.assertEqual(result['contrasts_S_minus']['V']['fad']['ci95'],[0.,0.])
        self.assertGreater(result['accelerated_fad_parity']['S'],1e-6)
        with self.assertRaisesRegex(AssertionError,'FAD parity'):
            summarize(data,list(data),scalar_draws=20,fad_draws=4,fad_engine='thin_svd')
    def test_pinned_mean_shift_known_answer(self):
        data=self.originals(np.zeros((3,2)))
        for row in data.values():row['S']['values']['clap']=[1.,2.]
        result=summarize(data,list(data),scalar_draws=20,fad_draws=4)
        self.assertEqual(result['absolute']['S']['fad']['mean'],5.)
        self.assertEqual(result['absolute']['S']['fad']['ci95'],[5.,5.])


if __name__=='__main__':unittest.main()
