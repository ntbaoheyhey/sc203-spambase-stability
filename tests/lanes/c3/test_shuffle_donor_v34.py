import csv
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

from src.lanes.c3 import shuffle_donor_v34 as donor
from src.lanes.c3.refresh_devfit32_v34 import apply_pcm_aliases


class DonorComparison(unittest.TestCase):
    def test_identical_pcm_reuses_only_available_scores_from_the_same_row(self):
        aliases = {('a','shuffle'):'original', ('b','shuffle'):'original', ('c','shuffle'):'original'}
        scores = {('a','original'):{'pq':7.}, ('b','original'):{'mel_ssim':.8}}
        embeddings = {('b','original'):[1.,2.]}
        apply_pcm_aliases(aliases, scores, embeddings)
        self.assertEqual(scores['a','shuffle'], {'pq':7.})
        self.assertEqual(scores['b','shuffle'], {'mel_ssim':.8})
        self.assertNotIn(('c','shuffle'), scores)
        self.assertNotIn(('a','shuffle'), embeddings)
        self.assertEqual(embeddings['b','shuffle'], [1.,2.])

    def test_projection_uses_signed_stereo_and_both_mse_contrasts(self):
        target = np.zeros((5,2))
        other = np.tile([1., -1.], (5,1))
        clean = -other
        correct = other / 8
        direction = other - target
        for shift in (0., .3, -.5):
            shuffled = correct + shift*direction
            row = donor.measure(shuffled, correct, other, clean, direction, np.vdot(direction,direction))
            self.assertAlmostEqual(row['donor_projection'], shift)
            for field, ref in [('delta_mse_to_donor', other), ('delta_mse_to_clean', clean)]:
                expected = np.mean((shuffled-ref)**2) - np.mean((correct-ref)**2)
                self.assertAlmostEqual(row[field], expected)
        zero = donor.measure(correct, correct, target, clean, target, 0.)
        self.assertIsNone(zero['donor_projection'])
        self.assertEqual(zero['delta_mse_to_donor'], 0.)

    def test_undefined_projection_only_removes_its_source_for_that_metric(self):
        members, records = {}, {}
        for s in range(32):
            for v in range(7):
                key, sid = f'{s}-{v}', str(s)
                members[key] = dict(source_id=sid, vocal_label='vocal' if s<17 else 'instrumental',
                                    hidden_clipping=[False], types=['dark' if s<28 and v==0 else 'noise'])
                records[key,'arm'] = dict(donor_projection=None if key=='0-1' else float(s),
                                          delta_mse_to_donor=1., delta_mse_to_clean=-1.)
        old_path = list(sys.path)
        sys.path.insert(0, str(Path(donor.__file__).parent))
        try:
            with tempfile.TemporaryDirectory() as folder:
                dest = Path(folder)
                donor.summarize(records, members, ['arm'], dest)
                with (dest/'donor_summary.csv').open() as fp:
                    rows = {(r['scope'], r['metric']): r for r in csv.DictReader(fp)}
        finally:
            sys.path[:] = old_path
        primary = rows['DEV_FIT32','donor_projection']
        self.assertEqual((primary['n_sources'],primary['available_pairs'],primary['n_pairs']), ('31','223','217'))
        self.assertEqual(float(primary['mean']), 16.)
        self.assertEqual(rows['FOCUS_union','donor_projection']['n_sources'], '27')
        self.assertEqual(rows['vocal_panel','delta_mse_to_clean']['n_sources'], '17')
        self.assertEqual(rows['FOCUS_union','delta_mse_to_donor']['lo'], '1.0')
