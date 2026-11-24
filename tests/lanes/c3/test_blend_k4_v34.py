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
                for arm, (pq,mel,snr) in zip(verifier.blend_grid({}),curve):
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
            portable = dict(spec,transported_scores={'owner/blend':(root/'blend/batch_v34/scores.jsonl').read_text()})
            verifier.verify(portable,root,root)
            with (root/'e3_blend_k4.csv').open() as f:
                self.assertEqual(list(csv.DictReader(f)),result)
            paper=root/'paper/devfit32'
            paper.mkdir(parents=True)
            (paper/'e3_paired.csv').write_bytes((root/'e3_paired.csv').read_bytes())
            published=[]
            for scope in ('DEV_FIT32','FOCUS_union'):
                for alpha,mel,snr in [(.05,1.,2.),(.15,4.,0.)]:
                    published.append(dict(scope=scope,label='',arm='IAD_SONIC_w0250',alpha_lo=alpha,alpha_hi=alpha,
                                          strongest_mel_ssim=mel==4.,strongest_mmsnr=snr==2.,mel_ssim_at_lo=mel,
                                          mel_ssim_at_hi=mel,mmsnr_at_lo=snr,mmsnr_at_hi=snr))
            targeted=dict(portable,blend_k4=dict(spec['blend_k4'],published='owner/paper',selected_arm='IAD_SONIC_w0250'))
            for first_alpha,expected in [(.05,'MATCH'),(.06,'REVIEW')]:
                published[0].update(alpha_lo=first_alpha,alpha_hi=first_alpha)
                with (paper/'e3_blend_crossings.csv').open('w',newline='') as f:
                    writer=csv.DictWriter(f,fieldnames=published[0])
                    writer.writeheader()
                    writer.writerows(published)
                verifier.verify(targeted,root,root)
                with (root/'e3_blend_k4.csv').open() as f:
                    checks=list(csv.DictReader(f))
                self.assertEqual([r['k4_status'] for r in checks],[expected,expected,'MATCH','MATCH'])
                self.assertAlmostEqual(json.loads(checks[0]['strongest_alpha_intervals'])[0][0],.15)
                self.assertAlmostEqual(json.loads(checks[1]['strongest_alpha_intervals'])[0][0],.05)
            repeat = root/'repeat/batch_v34'
            repeat.mkdir(parents=True)
            spec['blend_k4']['blend_batches'].append('owner/repeat')
            row = dict(row_id='00-0',source_id='00',arm='BLEND_01',component='pq',plan_id='repeat')
            for pq in (2.+1e-14, 2.01):
                (repeat/'scores.jsonl').write_text(json.dumps(dict(row,values={'pq':pq}))+'\n')
                verifier.verify(spec,root,root)
                with (root/'e3_blend_k4.csv').open() as f:
                    repeated=list(csv.DictReader(f))
                if pq < 2.001:
                    self.assertEqual(repeated,result)
                else:
                    self.assertEqual(repeated[0]['k4_status'],'REVIEW_CONFLICTING_ORIGINAL')
                    self.assertEqual(repeated[0]['example_metric'],'pq')
                    self.assertEqual(repeated[0]['example_row'],'00-0')
            spec['blend_k4']['blend_batches'].pop()
            (root/'blend/batch_v34/scores.jsonl').write_text('')
            verifier.verify(spec, root, root)
            with (root/'e3_blend_k4.csv').open() as f:
                self.assertEqual(list(csv.DictReader(f)),[dict(k4_status='INCOMPLETE_GRID',
                                                               missing_pq_cells='1',missing_fidelity_cells='0',
                                                               affected_sources='1',grid_points='11')])
            # Midpoint PQ alone cannot complete K4. Each new knot also needs both original fidelities.
            spec['grid_points']=16
            midpoint=[]
            for key, member in members.items():
                for i in range(5):
                    arm=f'BLEND_A{5+10*i:03d}'
                    pq,mel,snr=[(a+b)/2 for a,b in zip(curve[i],curve[i+1])]
                    for component, values in [('pq',dict(pq=pq)),('fast',dict(mel_ssim=mel,mmsnr=snr))]:
                        midpoint.append(dict(row_id=key,source_id=member['source_id'],arm=arm,component=component,
                                             plan_id='blend',values=values))
            midpoint.append(dict(row_id='00-0',source_id='00',arm='BLEND_01',component='pq',plan_id='blend',values={'pq':2.}))
            last_fast=midpoint.pop(-2)
            path=root/'blend/batch_v34/scores.jsonl'
            path.write_text(''.join(json.dumps(r)+'\n' for r in midpoint))
            verifier.verify(spec,root,root)
            with (root/'e3_blend_k4.csv').open() as f:
                partial,=csv.DictReader(f)
            self.assertEqual((partial['grid_points'],partial['missing_fidelity_cells'],partial['missing_pq_cells']),('16','2','0'))
            with path.open('a') as f:
                f.write(json.dumps(last_fast)+'\n')
            with (root/'e3_paired.csv').open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=[*primary[0],'grid_points'])
                writer.writeheader()
                writer.writerows(dict(r,grid_points=16) for r in primary)
            verifier.verify(spec,root,root)
            with (root/'e3_blend_k4.csv').open() as f:
                self.assertEqual([r['k4_status'] for r in csv.DictReader(f)],['REVIEW']+['MATCH']*19)
