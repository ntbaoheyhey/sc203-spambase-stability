"""Check empirical song counts, source resampling and metric-specific panel roots on small fixtures."""
import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
with patch.object(sys, 'path', [str(ROOT / 'scripts/lanes/c2'), *sys.path]):
    import vocal_mix_sources_v35 as worker


def csv_text(header, rows):
    stream = io.StringIO()
    writer = csv.writer(stream)
    writer.writerow(header)
    writer.writerows(rows)
    return stream.getvalue()


class VocalMixSourceCounts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ('matched_power_v34.py', 'e0_focus_v34.py'):
                code = subprocess.check_output(['git', 'show', '7160e132b4:src/lanes/c3/' + name], cwd=ROOT)
                (Path(tmp) / name).write_bytes(code)
            with patch.object(sys, 'path', [tmp, *sys.path]):
                from matched_power_v34 import crossing_fractions
        cls.crossings = staticmethod(crossing_fractions)

    def test_common_panel_counts_include_repeated_songs_and_require_both_crossings(self):
        grids = {name: [f'{name}_w{w:04}' for w in (0, 500, 1000)] for name in ('no-vocal', 'no-prompt')}
        spec = dict(members={'a': 1, 'b': 1}, selected_arm='full_w0500', selected_w=.5, control_grids=grids, seed=1)
        mix, full, controls = [], [], []
        for i, sid in enumerate(('a', 'b')):
            for label, grid in [('full', [spec['selected_arm']]), *grids.items()]:
                for j, arm in enumerate(grid):
                    if label == 'full':
                        pq, mel, distance = .5 + i, 4., 4.
                    elif label == 'no-vocal':
                        # The panel means improve on all five. No individual song improves on all five.
                        pq, mel, distance = .5 * j, (2., 5.)[i], (3., 6.)[i]
                    else:
                        pq, mel, distance = 1 + .5 * j, (3., 5.)[i], (5., 3.)[i]
                    for metric, value in [('pq', pq), ('mel_ssim', mel), ('mmsnr', mel)]:
                        mix.append(['vocal_panel', sid, arm, metric, 1, 1, True, value])
                    for model in worker.MODELS:
                        (full if label == 'full' else controls).append([sid, model, arm, 1, 1, distance])
        header = ['source_id', 'model', 'arm', 'n_variants', 'n_scored', 'd_arm']
        files = {'mix.csv': csv_text(['scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'complete', 'value'], mix),
                 'full.csv': csv_text(header, full), 'ablations.csv': csv_text(header, controls)}
        sources, arms, scores = worker.source_scores(spec, files)
        draws = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        summary, songs = worker.analyze(sources, arms, scores, spec, draws, self.crossings)
        lookup = {(r['control'], r['comparison'], r['outcome']): r for r in summary}
        for name, support, expected in [('no-vocal', 3, 0), ('no-prompt', 3, 1), ('both', 2, 0)]:
            row = lookup[name, 'matched_pq', 'all_five']
            self.assertEqual((row['n_sources'], row['supported_draws'], row['missing_draws'], row['observed_sources']),
                             (2, support, 4 - support, expected))
            self.assertEqual(lookup[name, 'same_w', 'all_five']['supported_draws'], 4)
        stem = lookup['no-vocal', 'matched_pq', 'all_stems']
        self.assertEqual(stem['observed_sources'], 1)
        self.assertAlmostEqual(stem['conditional_lo'], .025)
        self.assertEqual(stem['conditional_hi'], .5)
        self.assertEqual(len(songs), 8)
        matched_a, = [r for r in songs if r['control'] == 'no-vocal' and r['source_id'] == 'a' and r['comparison'] == 'matched_pq']
        self.assertEqual((matched_a['both_mix'], matched_a['all_stems'], matched_a['control_w_htdemucs']), (True, False, 1.))
        with self.assertRaisesRegex(ValueError, 'complete mixture and three-separator grids'):
            worker.source_scores(spec, dict(files, **{'ablations.csv': csv_text(header, controls[:-1])}))

    def test_flat_panel_chooses_each_extremum_and_preserves_source_contrasts(self):
        strengths = np.linspace(0, 1, 5)
        target = np.array([[1., 10., 10.], [1., 10., 10.]])
        curve = np.array([[[0., 0., 0.], [1., 2., 9.], [1., 12., 2.], [1., 3., 9.], [0., 0., 0.]],
                          [[0., 0., 0.], [1., 8., 5.], [1., 1., 2.], [1., 3., 5.], [0., 0., 0.]]])
        gains, w = worker.matched_gains(target, curve, target.mean(axis=0)[None],
                                        curve.mean(axis=0)[None], strengths, self.crossings)
        np.testing.assert_array_equal(w, [[.5, .25]])
        np.testing.assert_array_equal(gains[0], [[-2., 1.], [9., 5.]])
