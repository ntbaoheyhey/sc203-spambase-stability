"""Scientific gate boundaries, source identities and missingness, run on Kaggle."""
import copy
import unittest
from v0_contract import diagnostic_gate, source_interval, index_rows, paired_delta


def passing():
    return {'C': {'vocal': {'pq': .10, 'visqol': 0.0}, 'mix': {'pq': -.05, 'visqol': -.02}},
            'X': {'vocal': {'pq': .01, 'visqol': -.02}, 'mix': {'pq': -.05, 'visqol': -.02}}}


class V0ContractTests(unittest.TestCase):
    def test_threshold_endpoints_and_not_win(self):
        r = diagnostic_gate(passing(), complete=True)
        self.assertEqual(r['next_action'], 'GO_TO_FRESH_PILOT')
        self.assertFalse(r['is_win'])

    def test_clean_either_metric_not_both(self):
        m = passing(); m['C']['vocal'] = {'pq': 0.0, 'visqol': .05}
        self.assertEqual(diagnostic_gate(m, complete=True)['next_action'], 'GO_TO_FRESH_PILOT')
        m['C']['vocal'] = {'pq': .099, 'visqol': .049}
        self.assertEqual(diagnostic_gate(m, complete=True)['next_action'], 'KILL_V0_TESTED_ROUTE')

    def test_degraded_requires_strictly_positive(self):
        m = passing(); m['X']['vocal'] = {'pq': 0.0, 'visqol': 0.0}
        self.assertEqual(diagnostic_gate(m, complete=True)['next_action'], 'KILL_V0_TESTED_ROUTE')

    def test_no_compensation_for_excess_primary_loss(self):
        for branch, space, metric in [('X', 'vocal', 'visqol'), ('C', 'mix', 'pq'), ('X', 'mix', 'visqol')]:
            m = passing(); m[branch][space][metric] = -.051 if metric == 'pq' else -.021
            self.assertEqual(diagnostic_gate(m, complete=True)['next_action'], 'KILL_V0_TESTED_ROUTE')

    def test_missingness_is_technical_not_kill(self):
        self.assertEqual(diagnostic_gate(passing(), complete=False)['next_action'], 'INCONCLUSIVE_TECHNICAL')
        for value in [None, float('nan'), float('inf')]:
            m = passing(); m['X']['mix']['pq'] = value
            self.assertEqual(diagnostic_gate(m, complete=True)['next_action'], 'INCONCLUSIVE_TECHNICAL')

    def test_source_bootstrap_constant_and_paired(self):
        import numpy as np
        ids = ['a', 'b', 'c', 'd']
        base = np.array([20., -10., 3., 40.]); fix = base + 2.
        r = source_interval(fix - base, ids)
        self.assertEqual(r['mean'], 2.)
        self.assertEqual(r['ci95'], [2., 2.])
        self.assertEqual(r['n_sources'], 4)
        self.assertEqual(source_interval([0., 1., 2., 3.], ids), source_interval([0., 1., 2., 3.], ids))

    def test_duplicate_or_nonfinite_source_rejected(self):
        with self.assertRaises(ValueError): source_interval([1., 1.], ['a', 'a'])
        with self.assertRaises(ValueError): source_interval([1., float('nan')], ['a', 'b'])
        with self.assertRaises(ValueError): source_interval([1.], ['a', 'b'])

    def test_join_is_by_source_not_row_order(self):
        rows = []
        for sid, base in [('a', 10.), ('b', -10.)]:
            for arm, val in [('codec_only', base), ('split_residual', base + 1.)]:
                rows.append(dict(source_id=sid, branch='X', space='vocal', aligned=False,
                                 region='whole', arm=arm, pq=val))
        indexed = index_rows(list(reversed(rows)))
        self.assertEqual(paired_delta(indexed, ['a', 'b'], 'X', 'vocal', False, 'whole', 'split_residual', 'pq'), [1., 1.])
        self.assertIsNone(paired_delta(indexed, ['a', 'b', 'c'], 'X', 'vocal', False, 'whole', 'split_residual', 'pq'))
        with self.assertRaises(ValueError): index_rows(rows + [copy.deepcopy(rows[0])])


if __name__ == '__main__': unittest.main()
