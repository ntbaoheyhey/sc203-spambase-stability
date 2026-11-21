"""A missing variant removes its source only from that POST metric's paired summary."""
import csv
import json
import tempfile
import unittest
from pathlib import Path

from src.lanes.c3.post4_summary_v34 import summarize


class PostPilot(unittest.TestCase):
    def test_partial_source_is_retained_for_resume_and_excluded_from_its_interval(self):
        spec = dict(plan_id='plan', panel='POST_DEV_FIT_E2_4', rows={}, membership={}, reference_s={})
        scores = []
        for s in range(4):
            for v in range(7):
                key, sid = f'{s}-{v}', str(s)
                spec['rows'][key] = dict(clean={'sha256': sid}, arms={'POST': {'sha256': key}})
                spec['membership'][key] = dict(source_id=sid)
                spec['reference_s'][key] = {'pq': 2.0, 'visqol': 1.0}
                for metric in ('pq','visqol'):
                    if (s, v, metric) == (3, 6, 'visqol'):
                        continue
                    scores.append(dict(row_id=key, source_id=sid, arm='POST', plan_id='plan',
                                       component=metric, values={metric: float(s + 2)}))
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            path = out/'scores.jsonl'
            path.write_text(''.join(json.dumps(r)+'\n' for r in scores))
            (out/'result.json').write_text(json.dumps({'complete': len(scores)}))
            summarize(spec, path, out)
            with (out/'post_summary.csv').open() as f:
                table = {(r['metric'],r['reference']): r for r in csv.DictReader(f)}
            self.assertEqual((table['pq','S']['n_sources'], table['pq','S']['n_pairs']), ('4','28'))
            self.assertEqual(float(table['pq','S']['mean']), 1.5)
            self.assertEqual((table['visqol','S']['n_sources'], table['visqol','S']['n_pairs']), ('3','21'))
            self.assertEqual(float(table['visqol','S']['mean']), 2.0)
            stored = json.loads((out/'result.json').read_text())['post_scores']
            self.assertEqual(stored['3-6'], dict(source_id='3', candidate_sha256='3-6',
                                                 clean_sha256='3', values={'pq': 5.0}))
