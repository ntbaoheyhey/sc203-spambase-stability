import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_vocal_operating_points import ARMS, MODELS, measured_panel, read_panel, summarize


class VocalOperatingPoints(unittest.TestCase):
    def test_paired_ratio_of_means_and_joint_pq_resampling(self):
        dist = np.ones((2, len(MODELS), len(ARMS)))
        dist[:, :, 0] = np.array([[3.], [2.]])
        dist[0, :, ARMS.index('IAD_SONIC_w0250')] = 2.
        floor = np.ones((2, len(MODELS)))
        pq = np.repeat(np.array([[10.], [7.]]), len(ARMS), axis=1)
        pq[:, ARMS.index('IAD_SONIC_w1000')] -= 1.
        indices = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        def comparison():
            rows = summarize(['a', 'b'], 3, 2, 3, (dist, floor, pq), indices, 1)
            return next(r for r in rows if r['e3_w'] == 1 and r['reference'] == 'IAD_SONIC_w0250')
        row = comparison()
        self.assertAlmostEqual(row['distance_gain'], .5)
        self.assertAlmostEqual(row['recovery_gain'], 1/3)
        self.assertEqual((row['delta_pq'], row['pq_lo'], row['pq_hi']), (-1., -1., -1.))
        self.assertEqual((row['all_three_closer_draws'], row['all_three_closer_pq_lower_draws']), (3, 3))
        floor[1] = 3.
        row = comparison()
        self.assertEqual(row['undefined_ratio_draws'], 1)
        self.assertIsNone(row['recovery_gain_lo'])
        self.assertIsNotNone(row['distance_gain_lo'])

    def test_all_separators_and_variants_are_required_and_clean_must_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            req = root / 'request.json'
            ids = [('a', 'a1'), ('a', 'a2'), ('b', 'b1')]
            req.write_text(json.dumps(dict(split='DEV_FIT', gate_eligible=False, items=[
                dict(source_id=s, row_id=k, vocal_label='vocal') for s, k in ids])))
            pq = root / 'pq.csv'
            with pq.open('w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'value'])
                for sid, n in [('a', 2), ('b', 1)]:
                    for arm in ARMS:
                        writer.writerow([sid, arm, 'pq', n, n, 7])
            inputs = root / 'iad.jsonl', root / 'dft0.jsonl'
            def populate(*, omit=False, wrong_clean=False):
                for path, arms in zip(inputs, [ARMS[:-1], ARMS[-1:]]):
                    with path.open('w') as f:
                        for sid, k in ids:
                            for model in MODELS:
                                for arm in arms:
                                    if omit and (sid, model, arm) == ('b', 'melband_kj', 'IAD_SONIC_w1000'):
                                        continue
                                    clean = 'wrong' if wrong_clean and (k, arm) == ('a2', 'DFT0_SONIC') else k
                                    r = dict(source_id=sid, row_id=k, model=model, arm=arm,
                                             distance=3. if k == 'a2' else 1., floor=.25, clean_sha=clean, recipe='fixed')
                                    f.write(json.dumps(r)+'\n')
            populate(omit=True)
            sources, pairs, target_n, target_pairs, values = read_panel(*inputs, pq, req)
            self.assertEqual((sources, pairs, target_n, target_pairs), (['a'], 2, 2, 3))
            np.testing.assert_allclose(values[0], 2.)
            selected = ('IAD_SONIC_w0250', 'S')
            panel = measured_panel([(inputs[0], set(selected))], pq, selected, req)
            self.assertEqual((panel[0], panel[1]), (['a', 'b'], 3))
            np.testing.assert_allclose(panel[-1][1], .25)
            populate(wrong_clean=True)
            with self.assertRaisesRegex(ValueError, 'Common clean'):
                read_panel(*inputs, pq, req)


if __name__ == '__main__':
    unittest.main()
