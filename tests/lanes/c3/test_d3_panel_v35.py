import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lanes.c3.d3_k4_v34 import join_outputs, verify
from src.lanes.c3.d3_mix_summary_v34 import summarize
from src.lanes.c3.d3_vocal_v34 import CANDIDATES, summarize_joint


def read_rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


class D3Panel(unittest.TestCase):
    def test_full_panel_pairs_seven_variants_and_checks_original_records(self):
        items, scores, reference, previous, mix_records, vocal_records = {}, {}, {}, {}, [], []
        for source in range(15):
            sid = f'source-{source:02d}'
            for variant in range(7):
                key = f'{sid}-variant-{variant}'
                pins = {a:{'sha256':a+key} for a in ('C','X','S',*CANDIDATES)}
                items[key] = dict(source_id=sid, arms=pins)
                base = 5. + variant/10.
                reference[key] = {'pq':base}
                previous[key] = {'S':{'pq':base}, **{arm:{} for arm in CANDIDATES}}
                for arm, change in zip(CANDIDATES, (0., -.10)):
                    mix_records.append(dict(row_id=key, source_id=sid, arm=arm, plan_id='plan',
                                            component='pq', values={'pq':base+change}))
                for arm, value in [('S', 1.), (CANDIDATES[0], 2.+source/100), (CANDIDATES[1], 2.)]:
                    scores[key,arm] = dict(value=value, clean_stem=sid)
                    vocal_records.append(dict(row_id=key, source_id=sid, arm=arm, audio_pins=pins,
                        score_support=[0,1320960], split_lock_sha256='lock',
                        vocal=dict(status='VALID', pin='extractor', clean_vocal_pcm_sha256=sid, mmsnr={'value':value})))
        members = {key:dict(source_id=i['source_id']) for key,i in items.items()}
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            mix, vocal = root/'mix'/'batch_v34', root/'vocal'/'d3_vocal'
            mix.mkdir(parents=True)
            vocal.mkdir(parents=True)
            (mix/'scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in mix_records))
            (mix/'result.json').write_text(json.dumps(dict(status='COMPLETE',split_lock='lock',plan_id='plan')))
            summarize(dict(previous=previous, membership=members, plan_id='plan', mix_metrics=['pq']),
                      mix/'scores.jsonl', mix)
            quality = read_rows(mix/'d3_mix_sources.csv')
            self.assertEqual(len(quality), 30)
            self.assertTrue(summarize_joint(items, scores, quality, vocal))
            reported = read_rows(vocal/'d3_joint.csv')
            self.assertEqual([(r['verdict'],r['n_sources'],r['n_pairs']) for r in reported],
                             [('GO','15','105'),('KILL','15','105')])
            self.assertEqual({r['panel_verdict'] for r in reported},{'GO'})
            self.assertAlmostEqual(float(reported[0]['vocal_mmsnr_delta']),1.07)
            (vocal/'component_rows.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in reversed(vocal_records)))
            (vocal/'result.json').write_text('{"status":"COMPLETE"}')
            spec = dict(items=items, reference=reference, mix='acct/mix', vocal='acct/vocal', lock='lock',
                        roster={k:i['source_id'] for k,i in items.items()}, vocal_pin='extractor')
            with (vocal/'d3_vocal_variants.csv').open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=['row_id','source_id','arm','vocal_mmsnr','clean_vocal_sha256'])
                writer.writeheader()
                for (key,arm),measure in scores.items():
                    writer.writerow(dict(row_id=key,source_id=items[key]['source_id'],arm=arm,
                                         vocal_mmsnr=measure['value'],clean_vocal_sha256=measure['clean_stem']))
            join_outputs(spec,root,root/'joint',summarize_joint)
            verify(spec,root,root/'joint',comparison_dir=root/'joint')
            self.assertEqual(read_rows(root/'joint/d3_joint.csv'),reported)
            self.assertEqual([r['k4_status'] for r in read_rows(root/'joint/d3_k4.csv')], ['MATCH']*4)
            verify(spec,root,root/'k4')
            self.assertEqual([r['k4_status'] for r in read_rows(root/'k4/d3_k4.csv')], ['MATCH']*4)
            saved = list(quality)
            saved[0] = dict(saved[0],delta=.2)
            summarize_joint(items,scores,saved,vocal)
            verify(spec,root,root/'k4')
            self.assertIn('REVIEW',{r['k4_status'] for r in read_rows(root/'k4/d3_k4.csv')})
            del scores[next(iter(items)), CANDIDATES[0]]
            self.assertFalse(summarize_joint(items,scores,quality,vocal))
            partial = read_rows(vocal/'d3_joint.csv')[0]
            self.assertEqual((partial['verdict'],partial['n_sources'],partial['draws'],partial['vocal_lo']),
                             ('PARTIAL','14','0',''))
            self.assertEqual(partial['panel_verdict'],'PARTIAL')
