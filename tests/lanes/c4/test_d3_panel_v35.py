"""The new cohort, rendering loop, checkpoint and scorer handoff use metadata only."""
import ast
import copy
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'scripts/lanes/c4'),str(ROOT)]
from d3_panel_v35 import hand_off_completed_render, inputs, PILOT, prior_rows, RESULT, score_request
from package_c4 import unpack
from d3_verdict_v35 import decide


class FinalD3Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel,cls.manifest=inputs()

    def test_all_vocal_sources_and_original_rule(self):
        p=self.panel
        self.assertEqual(15,len(p['source_ids']))
        self.assertEqual(105,len(self.manifest['rows']))
        self.assertFalse(set(p['source_ids']).intersection(p['pilot_outside_primary']))
        self.assertEqual((10000,20261120),(p['bootstrap']['draws'],p['bootstrap']['seed']))
        self.assertEqual((0,-0.05),(p['rule']['vocal_ci95_lower_strictly_above'],p['rule']['mix_mean_delta_pq_at_least']))

    def test_original_per_pair_numerics(self):
        file='scripts/lanes/c4/v33_d3_worker.py'
        def loop(source,name):
            function=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==name)
            node,=[n for n in function.body if isinstance(n,ast.For) and isinstance(n.iter,ast.Name) and n.iter.id=='rows']
            return ast.dump(node)
        self.assertEqual(loop(unpack(PILOT/'run.py')['files'][file],'main'),
                         loop(Path(file).read_text(),'render_prepared'))

    def test_only_complete_ordered_panel_can_be_handed_off(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Path(temp)/'c4-v35-d3-vocal15-r1'
            p=f/'collected'/RESULT;p.parent.mkdir(parents=True)
            ref='fixture/sc203-'+f.name
            pin=dict(path='synthetic/item',frames=1320960,sha256='1'*64,pcm_float32_sha256='2'*64)
            outputs={a:pin for a in self.panel['arms']}
            rows=[dict(r,kernel_ref=ref,outputs=outputs) for r in self.panel['rows']]
            model=dict(status='COMPLETE_C4_D3_V35',all_pass=True,failures=[],kernel_ref=ref,rows=rows)
            p.write_text(json.dumps(model))
            req=score_request(f)
            self.assertEqual(req['candidate_arms'],['S','SEP_SM','SEP_SM_V'])
            self.assertEqual(req['vocal_metric_pin']['shifts'],0)
            self.assertEqual(req['n_sources'],15)
            self.assertEqual(req['items'][0]['row_id'],self.panel['rows'][0]['row_id'])
            model['rows']=rows[:-1]
            p.write_text(json.dumps(model))
            with self.assertRaises(ValueError):score_request(f)
            model.update(config_sha='original',status='PARTIAL_CHECKPOINT',all_pass=False)
            p.write_text(json.dumps(model))
            self.assertEqual(len(prior_rows(p,'original',self.panel)),104)
            with self.assertRaises(ValueError):prior_rows(p,'different',self.panel)
            model['rows']=[rows[0],copy.copy(rows[0])]
            p.write_text(json.dumps(model))
            with self.assertRaises(ValueError):prior_rows(p,'original',self.panel)

    def test_collector_hands_off_once_and_skips_a_partial(self):
        from d3_panel_v35 import REQUEST
        from record_run import record

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(home)
        out = Path('outputs/lanes/c4')
        REQUEST.parent.mkdir(parents=True)
        (out / 'inputs').symlink_to(ROOT / out / 'inputs', target_is_directory=True)
        Path('.qa/c4').mkdir(parents=True)
        inbox = home / 'Documents/ChatGPT/sc203-lanes/INBOX_C3.md'
        inbox.parent.mkdir(parents=True)

        folder = out / 'jobs/c4-v35-d3-vocal15-r2'
        path = folder / 'collected' / RESULT
        path.parent.mkdir(parents=True)
        ref = 'fixture/sc203-' + folder.name
        first_ref = 'fixture/sc203-c4-v35-d3-vocal15-r1'
        manifest = dict(status='COMPLETE', kernel_ref=ref, code_commit='fixture', result_path=RESULT)
        (folder / 'manifest.json').write_text(json.dumps(manifest))
        (folder / 'kernel-metadata.json').write_text(json.dumps({'enable_gpu': True}))
        pin = dict(path='fixture/output', sha256='1'*64, pcm_float32_sha256='2'*64)
        arms = {arm: pin for arm in self.panel['arms']}
        rows = [dict(row, kernel_ref=first_ref if i < 7 else ref, outputs=arms)
                for i, row in enumerate(self.panel['rows'])]
        result = dict(status='PARTIAL_CHECKPOINT', all_pass=False, kernel_ref=ref,
                      failures=[], rows=rows[:-1], gpu_h=1.5, allocated_gpus=2)
        ledger = out / 'RUNS.csv'
        with patch('notify_lane.Path.home', return_value=home):
            path.write_text(json.dumps(result))
            self.assertFalse(hand_off_completed_render(folder, manifest))
            self.assertFalse(any(p.exists() for p in (REQUEST, ledger, inbox)))
            result.update(status='COMPLETE_C4_D3_V35', all_pass=True, rows=rows)
            path.write_text(json.dumps(result))
            self.assertTrue(hand_off_completed_render(folder, manifest))
            with ledger.open(newline='') as stream:
                saved, = csv.DictReader(stream)
            reviewed = saved['key_result'] + ' Quyết định D3 đã được C3 kiểm độc lập.'
            record(folder, saved['purpose'], saved['configuration'], saved['dataset'],
                   reviewed, gpu_hours=saved['gpu_hours'])
            self.assertTrue(hand_off_completed_render(folder, manifest))

        request = json.loads(REQUEST.read_text())
        self.assertEqual(len(request['items']), 105)
        refs = [item['arms']['SEP_SM']['kernel_ref'] for item in request['items']]
        self.assertEqual(refs, [first_ref]*7 + [ref]*98)
        self.assertEqual(inbox.read_text().count('ID C4-v35-003 TYPE REQUEST'), 1)
        with ledger.open(newline='') as stream:
            run, = csv.DictReader(stream)
        self.assertEqual((run['kaggle_ref'], run['n_sources'], run['gpu_hours']), (ref, '14', '1.5'))
        self.assertIn('98 cặp mới', run['key_result'])
        self.assertEqual(run['key_result'], reviewed)

    def test_final_verdict_thresholds_and_incomplete_panels(self):
        per_source=[dict(arm=a,reference='S',source_id=s,n_vocal_pairs='7',
                         mix_pq_delta='-0.05',vocal_mmsnr_delta='0.3')
                    for a in self.panel['arms'] for s in self.panel['source_ids']]
        base=dict(reference='S',n_sources='15',target_sources='15',n_pairs='105',
                  draws='10000',seed='20261120',mix_pq_delta='-0.05',pq_lo='-0.1',pq_hi='0.1',
                  vocal_mmsnr_delta='0.3',vocal_lo='0.000001',vocal_hi='0.4')
        rows=[dict(base,arm='SEP_SM'),dict(base,arm='SEP_SM_V',vocal_lo='0')]
        verdict,arms=decide(self.panel,rows,per_source)
        self.assertEqual((verdict,arms['SEP_SM'][0],arms['SEP_SM_V'][0]),('GO','GO','KILL'))
        self.assertEqual(decide(self.panel,[dict(rows[0],mix_pq_delta='-0.050001'),rows[1]],per_source)[0],'KILL')
        for bad in (dict(rows[0],n_sources='2',n_pairs='14'),dict(rows[0],vocal_lo='NaN')):
            with self.assertRaises(ValueError):decide(self.panel,[bad,rows[1]],per_source)
        with self.assertRaises(ValueError):decide(self.panel,rows,per_source[:-1])


if __name__=='__main__':
    unittest.main()
