import csv
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class FocusEqPanel(unittest.TestCase):
    def test_repeated_variant_partial_reference_and_matching(self):
        with patch.object(sys, 'path', [str(Path(__file__).resolve().parents[3]/'src/lanes/c3'), *sys.path]):
            import focus_eq_v34 as eq
        members, scores, vectors = {}, {}, {}
        grid = eq.blend_grid({})
        for sid in range(16):
            label = 'dark' if sid < 8 else 'xband'
            for v in range(2 if sid == 15 else 1):
                k = f'{sid}-{v}'
                members[k] = dict(source_id=str(sid),types=[label],hidden_clipping=[False])
                vectors[k,'C'] = [sid, 1.]
                for j, arm in enumerate(grid):
                    scores[k,arm] = dict(pq=j/10,mel_ssim=0.,mmsnr=0.,lsd=0.,kl=0.,visqol=0.)
                    vectors[k,arm] = [sid+j/10, 2.]
                if v == 0:
                    scores[k,'M1'] = scores[k,'S']
                    vectors[k,'M1'] = vectors[k,'S']
                scores[k,eq.ARM] = dict(scores[k,'S'],pq=.25,mel_ssim=16. if sid==15 else 0.)
                vectors[k,eq.ARM] = [sid+.5, 1.]
        members['hidden'] = dict(source_id='excluded',types=['dark'],hidden_clipping=[True])
        spec = dict(rows=members,focus_pin='0096927e2665a03bf21786d93b3a0c1c21c72ce6')
        def short_draws(n):
            return np.random.default_rng(20261120).integers(n,size=(5,n))
        with TemporaryDirectory() as temp, patch.object(eq,'draws',short_draws):
            out = Path(temp)
            eq.summarize(spec,scores,vectors,out)
            def table(name):
                with (out/name).open() as f:
                    return {(r['scope'],r['reference'],r['metric']): r for r in csv.DictReader(f)}
            scalar = table('focus_eq_summary.csv')
            absolute = scalar['dark_xband','absolute','mel_ssim']
            self.assertEqual((absolute['n_sources'],absolute['n_pairs'],float(absolute['mean'])),('16','17',1.))
            paired = scalar['dark_xband','M1','mel_ssim']
            self.assertEqual((paired['n_sources'],paired['n_pairs'],paired['status']),('15','15','PARTIAL'))
            matched = scalar['dark_xband','BLEND_AT_MATCHED_PQ','mel_ssim']
            self.assertEqual((matched['supported_draws'],matched['grid_points'],float(matched['mean'])),('5','11',1.))
            fad = table('focus_eq_fad.csv')
            self.assertEqual(fad['dark_xband','M1','FAD_CLAP']['n_sources'],'15')
            self.assertEqual(fad['dark_xband','M1','FAD_CLAP']['status'],'PARTIAL')
            self.assertTrue(np.isfinite(float(fad['dark_xband','M1','FAD_CLAP']['lo'])))
