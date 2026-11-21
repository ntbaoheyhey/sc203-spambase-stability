"""Check full-grid K4 with different strongest crossings and an unsupported PQ target."""
import csv
import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class PracticalBlendK4(unittest.TestCase):
    def test_original_records_control_the_two_endpoints_and_missingness(self):
        modules = Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            verifier = importlib.import_module('blend_k4_v34')
        targets = [1.,1.,1.,0.,3.]
        curve = [(0.,0.,4.),(2.,2.,0.),(0.,6.,0.)] + [(0.,0.,0.)]*8
        members, grid, original = {}, [], []
        for s in range(32):
            for v in range(7):
                key, sid = f'{s:02d}-{v}', f'{s:02d}'
                single = (17 <= s < 27 and v < 2) or (s == 27 and v == 0)
                members[key] = dict(source_id=sid,vocal_label='vocal' if s<17 else 'instrumental',
                                    types=['dark' if single else 'noise'],hidden_clipping=[False])
                for arm, (pq,mel,snr) in zip(verifier.GRID,curve):
                    fields = dict(pq=pq,mel_ssim=mel,mmsnr=snr)
                    if (key,arm) == ('00-0','BLEND_01'):
                        del fields['pq']
                    grid.append([key,arm,fields])
                for arm, target in zip(verifier.ARMS,targets):
                    for component, values in [('pq',dict(pq=target)),('fast',dict(mel_ssim=5.,mmsnr=4.))]:
                        original.append(dict(row_id=key,source_id=sid,arm=arm,component=component,
                                             plan_id='e3',values=values))
        spec = dict(lock='split',rows=members,blend_k4=dict(grid=grid,e3='owner/e3',blend_batches=['owner/blend']))
        with tempfile.TemporaryDirectory() as temp, patch.object(verifier,'DRAWS',32):
            root = Path(temp)
            for slug, rows in [('e3',original),('blend',[dict(row_id='00-0',source_id='00',arm='BLEND_01',
                                                            component='pq',plan_id='blend',values={'pq':2.})])]:
                path = root/slug/'batch_v34'
                path.mkdir(parents=True)
                (path/'scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
                (path/'result.json').write_text(json.dumps(dict(status='COMPLETE',failures=[],split_lock='split',
                                                                plan_id=slug,complete=len(rows),requested=len(rows))))
            primary = []
            for scope, n, pairs in [('DEV_FIT32',32,224),('FOCUS_union',28,140)]:
                for arm, target in zip(verifier.ARMS,targets):
                    # At PQ=1 the second crossing has the largest Mel, the first has the largest SNR.
                    deltas = {0.:(-1.,0.),1.:(1.,2.),3.:(None,None)}[target]
                    for metric, delta in zip(('mel_ssim','mmsnr'),deltas):
                        support = 32 if delta is not None else 0
                        primary.append(dict(scope=scope,label='',arm=arm,reference='BLEND_AT_MATCHED_PQ',metric=metric,
                                            n_sources=n,n_pairs=pairs,draws=32,seed=verifier.SEED,coverage='FULL',
                                            status='SUPPORTED' if support else 'OUTSIDE_SUPPORT',target_pq=target,
                                            min_grid_pq=0.,max_grid_pq=2.,mean_delta=delta,lo=delta,hi=delta,
                                            conditional_lo=delta,conditional_hi=delta,
                                            supported_draws=support,undefined_draws=32-support))
            primary[0]['conditional_hi'] = 9.0
            with (root/'e3_paired.csv').open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=primary[0])
                writer.writeheader()
                writer.writerows(primary)
            verifier.verify(spec, root, root)
            with (root/'e3_blend_k4.csv').open() as f:
                result=list(csv.DictReader(f))
            self.assertEqual([r['k4_status'] for r in result],['REVIEW'] + ['MATCH']*19)
            (root/'blend/batch_v34/scores.jsonl').write_text('')
            verifier.verify(spec, root, root)
            with (root/'e3_blend_k4.csv').open() as f:
                self.assertEqual(list(csv.DictReader(f)),[dict(k4_status='INCOMPLETE_GRID',
                                                               missing_pq_cells='1',affected_sources='1')])
