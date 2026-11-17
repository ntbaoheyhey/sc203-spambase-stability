"""Kaggle-only routing fixtures for the disjoint K7 proxy confirmation set."""
from copy import deepcopy
from pathlib import Path
import unittest
from k7_scale_plan import scale_plan


class ScalePlanTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path('/kaggle/input').exists()

    def fixture(self, latent=False):
        ids = [str(i) for i in range(64)]
        cohort = dict(item='k7', source_ids=ids, pilot_source_ids=ids[:16],
            long_proxy_rows=[dict(source_id=s, id=s+'-'+str(j), official_split='train')
                             for s in ids for j in range(3)])
        decision = dict(next_action='SCALE_TO_64', raw=True, confirmatory_WIN=False,
            confirmation_sources=ids[8:16])
        if latent:
            decision.update(first8_sources=ids[:8], variant_selection=False,
                            baseline='W_grid', primary='L_grid')
        else:
            decision.update(selection_sources=ids[:8], baseline='L10', chosen_on_selection='E10')
        gate = dict(item='k7b' if latent else 'k7', n_sources=16, source_ids=ids[:16],
            next_action='SCALE_TO_64', confirmatory_WIN=False, decision=decision,
            status='COMPLETE_K7_LATENT_PILOT_AGGREGATE' if latent else 'COMPLETE_K7_PILOT_AGGREGATE')
        return cohort, gate

    def test_three_parts_cover_only_fresh48(self):
        cohort, gate = self.fixture()
        plans = [scale_plan(cohort, gate, i) for i in range(3)]
        self.assertEqual([s for p in plans for s in p['source_ids']], cohort['source_ids'][16:])
        self.assertTrue(all(p['confirmation_source_ids'] == cohort['source_ids'][8:] for p in plans))

    def test_waveform_choice_is_unchanged(self):
        cohort, gate = self.fixture()
        for chosen in ['E10', 'L5', 'L15', 'N10']:
            gate['decision']['chosen_on_selection'] = chosen
            self.assertEqual(scale_plan(cohort, gate, 0)['arms'], ['L10', chosen])

    def test_latent_contrast_cannot_be_selected(self):
        cohort, gate = self.fixture(True)
        self.assertEqual(scale_plan(cohort, gate, 0)['arms'], ['W_grid', 'L_grid'])
        gate['decision']['variant_selection'] = True
        with self.assertRaises(AssertionError): scale_plan(cohort, gate, 0)

    def test_kill_or_incomplete_gate_cannot_launch(self):
        cohort, gate = self.fixture()
        for verdict in ['KILL', 'INCONCLUSIVE_MISSING_PRIMARY']:
            changed = deepcopy(gate); changed['next_action'] = verdict
            with self.assertRaises(AssertionError): scale_plan(cohort, changed, 0)

    def test_mixed_confirmation_ids_are_rejected(self):
        cohort, gate = self.fixture()
        gate['decision']['confirmation_sources'][0] = cohort['source_ids'][0]
        with self.assertRaises(AssertionError): scale_plan(cohort, gate, 0)

    def test_missing_or_test_proxy_variant_is_rejected(self):
        cohort, gate = self.fixture()
        changed = deepcopy(cohort); changed['long_proxy_rows'].pop()
        with self.assertRaises(AssertionError): scale_plan(changed, gate, 2)
        cohort['long_proxy_rows'][-1]['official_split'] = 'test'
        with self.assertRaises(AssertionError): scale_plan(cohort, gate, 2)

    def test_duplicate_source_or_variant_is_rejected(self):
        cohort, gate = self.fixture()
        changed = deepcopy(cohort); changed['source_ids'][-1] = changed['source_ids'][-2]
        with self.assertRaises(AssertionError): scale_plan(changed, gate, 2)
        cohort['long_proxy_rows'][-1]['id'] = cohort['long_proxy_rows'][-2]['id']
        with self.assertRaises(AssertionError): scale_plan(cohort, gate, 2)

    def test_bad_part_or_baseline_is_rejected(self):
        cohort, gate = self.fixture()
        for part in [-1, 3, True]:
            with self.assertRaises(AssertionError): scale_plan(cohort, gate, part)
        gate['decision']['baseline'] = 'O'
        with self.assertRaises(AssertionError): scale_plan(cohort, gate, 0)


if __name__ == '__main__': unittest.main()
