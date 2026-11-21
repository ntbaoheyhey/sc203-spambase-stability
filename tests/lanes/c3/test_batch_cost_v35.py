import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.lanes.c3.batch_cost_v35 import main


class BatchCost(unittest.TestCase):
    def test_ref_time_resume_and_shared_outputs(self):
        jobs=[]
        for variant in ('prompt-vocal','no-prompt','no-vocal','D3'):
            prefix=dict(variant=variant,n_sources=2,source_commit='fixture',result_path='result.json')
            if variant=='prompt-vocal':
                jobs.append(dict(prefix,phase='TRAIN',ref='failed',status='ERROR_GPU_ALLOCATION',wall_s=5.,
                                 allocated_gpus=0,reported_gpu_hours=0,resume_refs=[],step_end=0))
            if variant=='no-prompt':
                jobs.append(dict(prefix,phase='TRAIN',ref='first',status='RESUME_REQUIRED',wall_s=1800.,
                                 allocated_gpus=2,reported_gpu_hours=1.,resume_refs=[],step_end=1978))
            if variant!='D3':
                jobs.append(dict(prefix,phase='TRAIN',ref=variant,status='COMPLETE',wall_s=90.,
                                 allocated_gpus=2,reported_gpu_hours=.05,resume_refs=['first'] if variant=='no-prompt' else [],
                                 step_end=2000))
            arms=['sep','vocal'] if variant=='D3' else ['w0','w25','w50','w75','w100']
            jobs.append(dict(prefix,phase='RENDER',ref=variant+'-render',status='COMPLETE',wall_s=120.,
                             allocated_gpus=2,reported_gpu_hours=.066667,arms=arms,n_pairs=2,n_outputs=2*len(arms),
                             clips=[['a','s1',12,42,arms],['b','s2',7,37,arms]]))
        with TemporaryDirectory() as folder:
            out=Path(folder)
            main(dict(jobs=jobs),out)
            with (out/'cost_attempts.csv').open() as stream:
                attempts={r['ref']:r for r in csv.DictReader(stream)}
            with (out/'cost_t4.csv').open() as stream:
                totals={r['variant']:r for r in csv.DictReader(stream)}
            self.assertEqual((attempts['no-prompt']['step_start'],attempts['no-prompt']['new_steps']),('1978','22'))
            self.assertEqual(float(attempts['failed']['gpu_hours']),0.)
            self.assertEqual(float(totals['no-prompt']['train_gpu_hours']),1.05)
            self.assertEqual(totals['prompt-vocal']['allocation_failures'],'1')
            self.assertEqual((totals['D3']['waveforms'],totals['no-vocal']['waveforms']),('4','10'))
            self.assertTrue(all(r['input_seconds']=='60' and r['wall_s_per_input_s']=='2.0'
                                and r['k4_status']=='MATCH' for r in totals.values()))
            jobs[-1]['reported_gpu_hours']=2.
            main(dict(jobs=jobs),out)
            with (out/'cost_t4.csv').open() as stream:
                self.assertEqual(next(r for r in csv.DictReader(stream) if r['variant']=='D3')['k4_status'],'REVIEW')
