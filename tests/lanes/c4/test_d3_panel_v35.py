"""The new cohort, rendering loop, checkpoint and scorer handoff use metadata only."""
import ast
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'scripts/lanes/c4'),str(ROOT)]
from d3_panel_v35 import inputs, PILOT, prior_rows, RESULT, score_request
from package_c4 import unpack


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


if __name__=='__main__':
    unittest.main()
