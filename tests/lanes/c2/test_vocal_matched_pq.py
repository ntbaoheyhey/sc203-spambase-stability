import csv
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from compare_vocal_matched_pq import E3, MODELS, best_stem_distances, main, round2_grids, summarize
from request_devfit32 import round2_comparisons


def linear_solutions(target, curve):
    for k in range(curve.shape[1] - 1):
        lower = np.full(len(target), np.nan)
        upper = np.full(len(target), np.nan)
        for i, q in enumerate(target[:, 0]):
            left, right = curve[i, k:k+2, 0]
            if left == right == q:
                lower[i], upper[i] = 0., 1.
            elif left != right and min(left, right) <= q <= max(left, right):
                lower[i] = upper[i] = (q - left) / (right - left)
        yield k, lower, upper


class VocalMatchedPQ(unittest.TestCase):
    def test_single_ablation_cli_uses_frozen_target_and_multi_panel_pq_export(self):
        target = [a.replace('IAD_SONIC', 'IAD_PLABELS_VSTEM_SONIC') for a in E3]
        plan = round2_comparisons(target)
        control = plan['controls']['H-C2']
        items = [dict(source_id=str(s), row_id=f'{s}-{i}', vocal_label='vocal' if s < 2 else 'instrumental')
                 for s in range(32) for i in range(7)]
        arms = ['S', target[2], *control]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            request, stems, scores = (root / n for n in ('request.json', 'distances.jsonl', 'scores.csv'))
            request.write_text(json.dumps(dict(split='DEV_FIT', gate_eligible=False, n_pairs=224, items=items,
                                               candidate_arms=target, requested_comparisons={'round2_ablation': plan})))
            with stems.open('w') as stream:
                for item in items[:14]:
                    for model in MODELS:
                        for arm, distance in zip(arms, [4, 2, 3, 3.25, 3.5, 3.75, 4]):
                            row = dict(source_id=item['source_id'], row_id=item['row_id'], model=model, arm=arm,
                                       distance=distance, floor=1 if arm == 'S' else None,
                                       clean_sha=item['row_id'], recipe='fixed')
                            stream.write(json.dumps(row) + '\n')
            with scores.open('w', newline='') as stream:
                writer = csv.writer(stream)
                writer.writerow(('scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'value'))
                for scope in ('vocal_panel', 'DEV_FIT32', 'FOCUS_union'):
                    for source in range(2):
                        for arm, q in zip(arms, [0, .5 + source, 0, .25, .5, .75, 1]):
                            writer.writerow((scope, source, arm, 'pq', 7, 7, q))
            argv = ['compare_vocal_matched_pq.py', '--distances', str(stems), '--source-scores', str(scores),
                    '--round2-request', str(request), '--controls', 'H-C2', '--target-w', '0.5', '--exact-support']
            samples = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
            modules = dict(devfit32_tables_v34=SimpleNamespace(SEED=1, draws=lambda n: samples),
                           matched_power_v34=SimpleNamespace(crossing_fractions=linear_solutions))
            body = io.StringIO()
            with patch.object(sys, 'argv', argv), patch.object(sys, 'path', sys.path.copy()), \
                    patch.dict(sys.modules, modules), redirect_stdout(body):
                main()
        rows = list(csv.DictReader(io.StringIO(body.getvalue())))
        self.assertEqual(len(rows), 2 * len(MODELS))
        self.assertEqual({r['reference'] for r in rows}, {'H-C2'})
        self.assertEqual({(r['n_sources'], r['n_pairs'], r['target_w']) for r in rows}, {('2', '14', '0.5')})
        for row in rows:
            fixed = row['comparison'] == 'same_w'
            self.assertEqual(int(row['exact_supported']), 4 if fixed else 3)
            self.assertEqual(int(row['supported_draws']), 4 if fixed else 3)
            self.assertAlmostEqual(float(row['control_mix_pq']), .5 if fixed else 1.)
            self.assertAlmostEqual(float(row['recovery_gain']), .5 if fixed else 2/3)

    def test_ablation_request_preserves_full_target_and_rejects_swapped_controls(self):
        arms = [arm.replace('IAD_SONIC', 'IAD_PNULL_VSTEM_SONIC') for arm in E3]
        comparison = round2_comparisons(arms)
        request = dict(split='DEV_FIT', gate_eligible=False, n_pairs=224, candidate_arms=arms,
                       requested_comparisons={'round2_ablation':comparison})
        target, controls = round2_grids(request)
        self.assertEqual(target[0], 'IAD_PLABELS_VSTEM_SONIC_w0000')
        self.assertEqual(controls['H-C1'], arms)
        self.assertNotIn('E3', controls)
        request['requested_comparisons']['reference'] = {'per_strength':dict(zip(arms, E3))}
        self.assertEqual(round2_grids(request)[1]['E3'], list(E3))
        request['requested_comparisons']['reference']['per_strength'][arms[0]] = E3[-1]
        self.assertNotIn('E3', round2_grids(request)[1])
        comparison['controls'] = {'H-C1':controls['H-C2'], 'H-C2':controls['H-C1']}
        with self.assertRaisesRegex(ValueError, 'ablation grids'):
            round2_grids(request)

    def test_three_control_patterns_exclude_a_missing_ablation_at_a_custom_target(self):
        target = tuple(s.replace('IAD_SONIC', 'IAD_PLABELS_VSTEM_SONIC') for s in E3)
        arms = ('S', *target, 'a0', 'a1', 'b0', 'b1', 'c0', 'c1')
        curves = {name: ([i, i+1], [0., 1.]) for name, i in [('blend', 6), ('H-C1', 8), ('H-C2', 10)]}
        distances = np.ones((2, len(MODELS), len(arms)))
        floors = np.zeros((2, len(MODELS)))
        pq = np.zeros((2, len(arms)))
        pq[:, 6:8] = [[-2., -1.], [1., 2.]]
        pq[:, 8:10] = [-1., 1.]
        pq[:, 10:] = [[-.5, .5], [1., 2.]]
        panel = (['a', 'b'], 14, 17, 119, (distances, floors, pq))
        draws = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        rows = summarize(panel, arms, curves, draws, 1, linear_solutions, target_arms=target)
        r = next(r for r in rows if r['target_w'] == .25 and r['reference'] == 'joint')
        patterns = json.loads(r['support_patterns'])
        self.assertEqual({k:v for k,v in patterns.items() if v}, {'011':1, '110':2, '010':1})
        self.assertEqual((r['draws_all'], r['supported_draws'], r['point_supported']), (0, 0, False))
        self.assertEqual((r['target_family'], r['third_control']), ('IAD_PLABELS_VSTEM_SONIC', 'H-C2'))

    def test_strongest_control_is_the_smallest_distance_per_separator_on_all_roots(self):
        # Six adjacent knots include a plateau and another isolated crossing.
        c = np.array([[0, 4, 4, 4], [1, 1, 3, 4], [1, 2, 1, 4],
                      [0, 3, 4, 3], [2, 3, 4, 1], [2, 3, 4, 1]], dtype=float)
        best = best_stem_distances(np.array([[1.], [3.]]), np.stack([c, c]), linear_solutions)
        np.testing.assert_allclose(best[0], [1., 1., 2.])
        self.assertTrue(np.isnan(best[1]).all())

    def test_conditional_distance_and_ratio_obey_distinct_support_conditions(self):
        arms = ('S', *E3, 'a0', 'a1', 'b0', 'b1')
        curves = {'a': ([6, 7], [0., 1.]), 'b': ([8, 9], [0., 1.])}
        d = np.ones((2, len(MODELS), len(arms)))
        d[:, :, 0] = np.array([[3.], [2.]])
        d[:, :, 6:8] = 2.
        d[:, :, 8:] = 3.
        floor = np.array([[3., 1., 1.], [1., 1., 1.]])
        pq = np.zeros((2, len(arms)))
        pq[:, 6:8] = [[-2., -1.], [1., 2.]]
        pq[:, 8:] = [-1., 1.]
        panel = (['s0', 's1'], 14, 17, 119, (d, floor, pq))
        indices = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        rows = summarize(panel, arms, curves, indices, 1, linear_solutions, exact=True)
        result = {(r['reference'], r['model']): r for r in rows if r['e3_w'] == .25}
        row = result['joint', 'htdemucs']
        self.assertEqual([row[k] for k in ('draws_both','draws_first_only','draws_second_only','draws_neither')],
                         [2, 0, 2, 0])
        self.assertEqual((row['exact_ordered_draws'], row['exact_supported'], row['exact_all_three_closer']), (4, 2, 2))
        self.assertEqual((row['exact_total_compositions'], row['exact_supported_compositions']), (3, 1))
        self.assertEqual(row['matched_control_distance'], row['e3_distance'] + row['distance_gain'])
        self.assertEqual((row['distance_gain'], row['conditional_lo_distance'], row['recovery_gain']), (1., 1., 2.))
        self.assertIsNone(row['lo_distance'])
        self.assertEqual((row['undefined_den_draws'], row['undefined_den_on_supported_draws']), (1, 0))
        self.assertIsNone(row['conditional_lo_recovery'])
        self.assertIsNotNone(result['joint', 'scnet_small']['conditional_hi_recovery'])
        self.assertEqual(result['b', 'melband_kj']['lo_distance'], 2.)


if __name__ == '__main__':
    unittest.main()
