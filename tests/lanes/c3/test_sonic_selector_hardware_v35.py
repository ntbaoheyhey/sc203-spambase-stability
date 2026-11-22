"""The separate C1-180 timing release checks allocation before entering the frozen PR5 worker."""
import json
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/lanes/c3'))
sys.path.insert(0,str(ROOT/'scripts/lanes/c3'))
from sonic_selector_timing_v35 import timed_render
from run_sonic_selector_v35 import record_pr5


class TimingAllocation(unittest.TestCase):
    def test_allocation_is_observed_before_render(self):
        spec=dict(ref='owner/timing',role='separator_selection',image='pinned',items=list(range(168)))
        for driver,visible,allowed in [(['Tesla T4']*2,['Tesla T4']*2,True),
                                       (['Tesla T4'],['Tesla T4'],False),
                                       (['Tesla T4']*2,['Tesla T4'],False),
                                       (['Tesla T4','P100'],['Tesla T4','P100'],False)]:
            with self.subTest(driver=driver,visible=visible), TemporaryDirectory() as folder:
                dest=Path(folder)/'selector_pr5'
                render=Mock()
                timed_render(spec,dest,render,lambda:(driver,visible))
                self.assertEqual(render.called,allowed)
                check=json.loads((dest/'hardware_check.json').read_bytes())
                self.assertEqual(check['started_pr5'],allowed)
                self.assertEqual((check['driver_devices'],check['cuda_devices']),(driver,visible))
                self.assertEqual(check['requested_rows'],168)

    def test_unreadable_driver_never_starts_model(self):
        with TemporaryDirectory() as folder:
            dest=Path(folder)/'selector_pr5'
            render=Mock()
            timed_render(dict(ref='owner/r2',role='separator_selection',image='pin',items=[]),
                         dest,render,Mock(side_effect=FileNotFoundError))
            render.assert_not_called()
            self.assertEqual(json.loads((dest/'hardware_check.json').read_bytes())['status'],'UNVERIFIED')

    def test_zero_row_allocation_and_finished_eval_are_each_recorded_once(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            directory=root/'outputs/lanes/c3/sonic'
            name='job-r2'
            target=directory/name
            target.mkdir(parents=True)
            ledger=directory.parent/'RUNS.csv'
            ledger.write_text('id,purpose,configuration,commit,dataset,key_result,gpu_hours,claim_id,n_sources,kaggle_ref,result_path\n')
            check=dict(ref='o/'+name,version=1,image='frozen',status='ALLOCATION_MISMATCH',started_pr5=False,
                       n_rendered=0,allocation_check_s=.5,allocation_check_gpu_hours=.5/3600)
            (target/'hardware_check.json').write_text(json.dumps(check))
            other=directory/'eval'
            other.mkdir()
            manifest=dict(ref='o/eval',version=1,role='held_out_for_design',recipe='recipe',status='FINAL',
                          n_sources_ready=2,n_ready=3,n_requested=3,n_new=3,n_reused=0,gpu_hours=.1,pr5_worker_wall_s=360.)
            (other/'manifest.json').write_text(json.dumps(manifest))
            (other/'codec.json').write_text(json.dumps(dict(ref='o/eval',recipe='recipe',n_ready=2,n_requested=2)))
            with patch('guard_c3.ROOT',root),patch('guard_c3.guard'):
                for _ in range(2):
                    record_pr5(directory,'o',name,allocation_only=True)
                    record_pr5(directory,'o','eval')
            with ledger.open() as stream:
                rows=list(csv.DictReader(stream))
            self.assertEqual([(r['kaggle_ref'],r['n_sources']) for r in rows],[('o/job-r2','0'),('o/eval','2')])
            self.assertIn('Cv 2/2',rows[1]['key_result'])
            self.assertTrue(all(not Path(r['result_path']).is_absolute() for r in rows))
