"""Paired FAD and matched-PQ controls for practical E3 on the fixed DEV_FIT panels."""
import csv
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src.lanes.c3 import devfit32_fad_v34 as fad


class StrengthMatch(unittest.TestCase):
    def test_correct_x_uses_the_ordered_iad_s_grid_and_never_bridges_missing_rows(self):
        members, data = {}, []
        strengths = (0,250,500,750,1000)
        curve = [(7,.45,9), (6,.61,11), (6,.65,10), (5,.4,12), (7,.8,16)]
        for i in range(32):
            for j in range(7):
                key = f'{i}-{j}'
                members[key] = dict(source_id=str(i), vocal_label='vocal' if i<17 else 'instrumental',
                                    types=['dark' if i<28 and j==0 else 'noise'], hidden_clipping=[False])
                for w,(pq,mel,snr) in zip(strengths,curve):
                    if (i,j,w) != (0,0,500):
                        data.append([key,f'IAD_S_SONIC_w{w:04d}',dict(pq=pq,mel_ssim=mel,mmsnr=snr)])
                for w,pq in [(250,6), (1000,8)]:
                    data.append([key,f'IAD_SONIC_w{w:04d}',dict(pq=pq,mel_ssim=.8,mmsnr=15.)])
        with patch.object(sys, 'path', [str(Path(fad.__file__).parent), *sys.path]), tempfile.TemporaryDirectory() as dest:
            import e3_comparisons_v34 as comparison
            with patch.object(comparison, 'draws', lambda n:np.random.default_rng(1).integers(n,size=(8,n))):
                comparison.summarize(dict(rows=members,data=data), Path(dest))
            with (Path(dest)/'e3_paired.csv').open() as fp:
                rows = [r for r in csv.DictReader(fp) if r['reference']=='IAD_S_AT_MATCHED_PQ']
        table = {(r['scope'],r['arm'],r['metric']):r for r in rows}
        self.assertEqual({r['scope'] for r in rows}, {'DEV_FIT32','FOCUS_union'})
        best_mel = table['DEV_FIT32','IAD_SONIC_w0250','mel_ssim']
        self.assertEqual((best_mel['n_sources'],best_mel['n_pairs']), ('31','217'))
        self.assertAlmostEqual(float(best_mel['mean_delta']), .15)
        self.assertAlmostEqual(float(table['FOCUS_union','IAD_SONIC_w0250','mmsnr']['mean_delta']), 1.)
        outside = table['DEV_FIT32','IAD_SONIC_w1000','mel_ssim']
        self.assertEqual((outside['status'],outside['supported_draws'],outside['undefined_draws']),
                         ('OUTSIDE_SUPPORT','0','8'))
        self.assertEqual((outside['lo'],outside['hi'],outside['mean_delta']), ('','',''))


@unittest.skipUnless(importlib.util.find_spec('threadpoolctl'), 'FAD runtime uses threadpoolctl')
class FADControl(unittest.TestCase):
    def test_vocal_interval_matches_direct_dense_paired_resampling(self):
        rng = np.random.default_rng(47)
        correct, shuffle = 'IAD_SONIC_w1000', 'IAD_SHUFFLE_SONIC_w1000'
        members, vecs = {}, {}
        for i in range(32):
            sid = f'{i:02d}'
            clean = rng.normal(size=3)
            for j in range(7):
                key = f'{sid}-{j}'
                members[key] = dict(source_id=sid, vocal_label='vocal' if i<17 else 'instrumental',
                                    types=['dark' if i<28 and j==0 else 'noise'], hidden_clipping=[False])
                vecs[key,'C'] = clean
                vecs[key,correct] = clean + rng.normal(size=3)*.1
                vecs[key,shuffle] = clean + rng.normal(size=3)*.3
                vecs[key,'IAD_SONIC_w0000'] = vecs[key,correct]
                vecs[key,'IAD_SHUFFLE_SONIC_w0000'] = vecs[key,correct]
        n_draws = 6
        with patch.object(sys, 'path', [str(Path(fad.__file__).parent), *sys.path]), \
             patch.object(fad, 'BOOTSTRAP_DRAWS', n_draws), tempfile.TemporaryDirectory() as dest:
            from fad_cutoff_diagnostic import point
            output = fad.summarize(vecs,members,Path(dest),point,keep_draws=True)
            prior = [Path(dest)/'fad_draws.npz']
            with patch.object(fad,'PairedFAD',side_effect=AssertionError('uncached vector matrix')):
                reused = fad.summarize(vecs,members,Path(dest)/'second',point,prior_draws=prior,keep_draws=True)
                self.assertEqual(output,reused)
                self.assertTrue((Path(dest)/'second/fad_draws.npz').is_file())
                changed = dict(vecs)
                changed['00-0',shuffle] = changed['00-0',shuffle] + .01
                with self.assertRaisesRegex(AssertionError,'uncached vector matrix'):
                    fad.summarize(changed,members,Path(dest)/'changed',point,prior_draws=prior)
            plan = np.random.default_rng(20261120).integers(17,size=(n_draws,17))
            differences = []
            for draw in plan:
                keys = [f'{i:02d}-{j}' for i in draw for j in range(7)]
                clean = np.asarray([vecs[k,'C'] for k in keys])
                values = [point(np.asarray([vecs[k,a] for k in keys]),clean)['value'] for a in (shuffle,correct)]
                differences.append(values[0]-values[1])
        table = {(r['scope'],r['arm'],r['reference']):r for r in output}
        row = table['vocal_panel',shuffle,correct]
        self.assertEqual((row['n_sources'],row['n_pairs'],row['draws']), (17,119,n_draws))
        np.testing.assert_allclose([row['lo'],row['hi']],np.quantile(differences,[.025,.975]),atol=1e-8)
        for scope in ('DEV_FIT32','FOCUS_union','vocal_panel'):
            off = table[scope,'IAD_SHUFFLE_SONIC_w0000','IAD_SONIC_w0000']
            self.assertEqual((off['mean'],off['lo'],off['hi']), (0.,0.,0.))
            self.assertEqual(table[scope,correct,'DFT0_SONIC']['n_sources'], 0)
