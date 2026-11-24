"""The separate C1-180 timing release checks allocation before entering the frozen PR5 worker."""
import ast
import base64
import hashlib
import json
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'src/lanes/c3'))
sys.path.insert(0,str(ROOT/'scripts/lanes/c3'))
from sonic_selector_timing_v35 import timed_render
from run_sonic_selector_v35 import record_pr5
from prepare_c2_selector_pr5_v35 import ORIGINAL_REF, ORIGINAL_SPEC_SHA, TARGET_REF, WORKER_SHA, write_package


class TimingAllocation(unittest.TestCase):
    def test_c2_runner_preserves_the_issued_workload(self):
        for target in (TARGET_REF, 'doanemily/sc203-c2-v35-selector-pr5-timing-r2'):
            with TemporaryDirectory() as temporary:
                out = Path(temporary) / target.rsplit('/', 1)[1]
                package = write_package(out, target)
                self.assertEqual(write_package(out, target), package)
                source = (out / 'run.py').read_bytes()
                self.assertEqual(hashlib.sha256(source).hexdigest(), package['source_sha256'])
                worker, entry = source.rsplit(b"\nif __name__ == '__main__':\n", 1)
                self.assertEqual(hashlib.sha256(worker).hexdigest(), WORKER_SHA)
                calls = [node for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Call)
                         and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode'
                         and isinstance(node.args[0], ast.Constant)]
                self.assertEqual(len(calls), 1)
                spec = json.loads(zlib.decompress(base64.b64decode(calls[0].args[0].value)))
                self.assertIn(b"main(spec, Path('selector_pr5'))", entry)
                self.assertEqual((spec['ref'], spec['offline_bootstrap']['account']), (target, 'doanemily'))
                self.assertEqual((len({r['row_id'] for r in spec['items']}), spec['previous']), (168, []))
                spec['ref'] = ORIGINAL_REF
                spec['offline_bootstrap']['account'] = 'vanthinhh'
                canonical = json.dumps(spec, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
                self.assertEqual(hashlib.sha256(canonical).hexdigest(), ORIGINAL_SPEC_SHA)
                (out / 'run.py').write_text('different package')
                with self.assertRaisesRegex(ValueError, 'different or incomplete'):
                    write_package(out, target)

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
