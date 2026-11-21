import csv
import json
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_focus_eq_v34 import ARMS, COSINE, EQ_ARM, analyze, dark_mean_contrasts, eq_by_source


class FocusEQ(unittest.TestCase):
    def test_eq_values_follow_source_ids_and_require_the_same_variant_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sources.csv'
            header = 'scope,arm,reference,metric,source_id,n_variants,value\n'
            valid = (f'dark,{EQ_ARM},absolute,pq,a,1,9\nxband,{EQ_ARM},absolute,pq,b,1,6\n'
                     f'xband,{EQ_ARM},S,pq,a,2,1\nxband,{EQ_ARM},absolute,pq,a,2,7\n')
            counts = {'a': 2, 'b': 1}
            path.write_text(header + valid)
            np.testing.assert_array_equal(eq_by_source(path, ['a', 'b'], counts, ['pq']), [[7.], [6.]])
            for bad in (valid.replace('pq,a,2,7', 'pq,a,1,7'), valid + f'xband,{EQ_ARM},absolute,pq,a,2,7\n',
                        valid.replace('pq,a,2,7', 'pq,a,2,nan'), valid.replace(',pq,b,1,6', ',lsd,b,1,6')):
                path.write_text(header + bad)
                with self.assertRaises(ValueError):
                    eq_by_source(path, ['a', 'b'], counts, ['pq'])

    def test_common_draws_cancel_source_offsets_and_keep_interior_pq_crossings(self):
        metrics = ('pq', 'mel_ssim', 'mmsnr', COSINE)
        eq = np.array([[3., .2, 5., .1], [6., .4, 10., .2], [9., .6, 15., .3]])
        matrix = np.repeat(eq[:, None, :], len(ARMS), axis=1)
        matrix[:, :5, 0] += [-1., -.2, .3, -.2, -1.]
        matrix[:, 5:10, 0] += .5
        matrix[:, 1, 1:] += [-.1, 2., -.02]
        samples = np.array(list(product(range(3), repeat=3)))
        points, support = analyze(matrix, eq, ['a', 'b', 'c'], {'a': 2, 'b': 1, 'c': 1}, metrics, samples, 1, None)
        mel, = [r for r in points if r['arm'] == 'IAD_SONIC_w0250' and r['metric'] == 'mel_ssim']
        np.testing.assert_allclose([mel[k] for k in ('delta', 'lo', 'hi')], [-.1]*3)
        self.assertEqual((mel['n_pairs'], mel['lower_sources']), (4, 3))
        self.assertEqual((support[0]['supported_draws'], support[1]['below_sweep']), (27, 27))
        np.testing.assert_allclose(json.loads(support[0]['mean_w_intervals']), [[.35, .35], [.65, .65]])

    def test_dark_subtraction_requires_complete_coverage_and_keeps_anchor_intervals_separate(self):
        metrics = ('pq', 'mel_ssim', 'mmsnr', 'attr.dark.abs_error_after')
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            eq = root / 'eq.csv'
            common = dict(label='dark', reference='S', n_sources=8, n_pairs=8, target_sources=8, target_pairs=8)
            def write(path, rows):
                with path.open('w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
            eq_rows = [dict(**common, scope='dark', arm=EQ_ARM, metric=m, mean=.2, lo=.1, hi=.3) for m in metrics]
            write(eq, eq_rows)
            for name, field, selected in [('e3_paired.csv', 'mean_delta', metrics[:3]),
                                          ('e3_type_errors.csv', 'delta_error', metrics[3:])]:
                write(root / name, [dict(**common, scope='locked_single', arm=arm, metric=m, lo=.2, hi=.6,
                                         **{field: .4}) for arm in ARMS[:-1] for m in selected])
            rows = dark_mean_contrasts(root, eq)
            self.assertEqual(len(rows), 40)
            self.assertAlmostEqual(rows[0]['candidate_minus_eq'], .2)
            self.assertEqual((rows[0]['candidate_s_lo'], rows[0]['eq_s_lo']), (.2, .1))
            eq_rows[0]['n_sources'] = 7
            write(eq, eq_rows)
            with self.assertRaisesRegex(ValueError, 'complete scores'):
                dark_mean_contrasts(root, eq)


if __name__ == '__main__':
    unittest.main()
