"""Kaggle-only checks that selection data cannot replace the fixed confirmation gate."""
from pathlib import Path
import unittest
from k7_latent_aggregate import fixed_decision


class DecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()

    def rows(self, first, confirm):
        ids = [str(i) for i in range(16)]; rows = {}
        for i, sid in enumerate(ids):
            for arm in ['W_grid', 'L_grid']:
                d = (first if i < 8 else confirm) if arm == 'L_grid' else (0., 0.)
                rows[sid, arm, False, 'blend_mean'] = dict(pq=d[0], visqol=d[1])
        return ids, rows

    def test_negative_confirmation_kills_despite_positive_first_half(self):
        ids, rows = self.rows((1., 1.), (-.1, -.1))
        self.assertEqual(fixed_decision(rows, ids)['next_action'], 'KILL')

    def test_one_positive_confirmation_scales_without_variant_selection(self):
        ids, rows = self.rows((-.1, -.1), (.02, -.01))
        r = fixed_decision(rows, ids)
        self.assertEqual(r['next_action'], 'SCALE_TO_64')
        self.assertFalse(r['variant_selection']); self.assertFalse(r['confirmatory_WIN'])
        self.assertEqual(r['primary'], 'L_grid')

    def test_exact_zero_on_both_primaries_kills(self):
        ids, rows = self.rows((0., 0.), (0., 0.))
        self.assertEqual(fixed_decision(rows, ids)['next_action'], 'KILL')

    def test_missing_source_does_not_silently_reduce_cohort(self):
        ids, rows = self.rows((.1, .1), (.1, .1))
        del rows[ids[-1], 'W_grid', False, 'blend_mean']
        self.assertEqual(fixed_decision(rows, ids)['next_action'], 'INCONCLUSIVE_MISSING_PRIMARY')

    def test_nonfinite_first_half_also_blocks_gate(self):
        ids, rows = self.rows((.1, .1), (.1, .1))
        rows[ids[0], 'L_grid', False, 'blend_mean']['pq'] = float('nan')
        self.assertEqual(fixed_decision(rows, ids)['next_action'], 'INCONCLUSIVE_MISSING_PRIMARY')

    def test_duplicated_source_ids_are_rejected(self):
        ids, rows = self.rows((.1, .1), (.1, .1)); ids[-1] = ids[0]
        with self.assertRaises(AssertionError): fixed_decision(rows, ids)


if __name__ == '__main__': unittest.main()
