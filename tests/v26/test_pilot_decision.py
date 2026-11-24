"""Synthetic decision-boundary fixtures; execute only in Kaggle packages."""
import unittest
from pilot_contract import pilot_decision


IDS = [str(i) for i in range(16)]


def fixture(arms, region):
    return {(sid, arm, False, region): dict(visqol=0., pq=0.)
            for sid in IDS for arm in arms}


class PilotDecisionTests(unittest.TestCase):
    def test_k1_kill_zero_raw_even_if_aligned_positive(self):
        rows = fixture(['S_on', 'S_off'], 'tail')
        for sid in IDS:
            rows[sid, 'S_on', True, 'tail'] = dict(visqol=1., pq=1.)
        result = pilot_decision(rows, IDS, dict(item='k1plus', baseline_arm='S_off'))
        self.assertEqual(result['next_action'], 'KILL')
        self.assertFalse(result['confirmatory_WIN'])

    def test_k1_one_favourable_primary_scales(self):
        rows = fixture(['S_on', 'S_off'], 'tail')
        for sid in IDS:
            rows[sid, 'S_on', False, 'tail'] = dict(visqol=.01, pq=-.2)
        result = pilot_decision(rows, IDS, dict(item='k1plus', baseline_arm='S_off'))
        self.assertEqual(result['next_action'], 'SCALE_TO_64')

    def test_k1_missing_primary_is_not_kill(self):
        rows = fixture(['S_on', 'S_off'], 'tail')
        del rows[IDS[0], 'S_on', False, 'tail']
        result = pilot_decision(rows, IDS, dict(item='k1plus', baseline_arm='S_off'))
        self.assertEqual(result['next_action'], 'INCONCLUSIVE_MISSING_PRIMARY')

    def test_k6_confirmation_controls_headroom(self):
        rows = fixture(['zero_g1', 'oracle_g1', 'oracle_g2'], 'whole')
        for sid in IDS[:8]:
            rows[sid, 'oracle_g1', False, 'whole'] = dict(visqol=1., pq=1.)
        result = pilot_decision(rows, IDS, dict(item='k6', baseline_arm='zero_g1'))
        self.assertEqual(result['next_action'], 'KILL')
        self.assertEqual(result['chosen_oracle_on_selection'], 'oracle_g1')

    def test_k6_selection_stays_separate_from_confirmation(self):
        rows = fixture(['zero_g1', 'oracle_g1', 'oracle_g2'], 'whole')
        for sid in IDS[:8]:
            rows[sid, 'oracle_g1', False, 'whole'] = dict(visqol=.2, pq=.2)
        for sid in IDS[8:]:
            rows[sid, 'oracle_g2', False, 'whole'] = dict(visqol=.06, pq=.11)
        result = pilot_decision(rows, IDS, dict(item='k6', baseline_arm='zero_g1'))
        self.assertEqual(result['next_action'], 'RUN_INPUT_SELF_REF_PILOT')
        self.assertEqual(result['chosen_oracle_on_selection'], 'oracle_g1')
        self.assertEqual(result['confirmation_sources'], IDS[8:])
        self.assertFalse(result['oracle_deployable'])

    def test_k6_threshold_equality_does_not_kill(self):
        rows = fixture(['zero_g1', 'oracle_g1', 'oracle_g2'], 'whole')
        for sid in IDS[8:]:
            rows[sid, 'oracle_g1', False, 'whole'] = dict(visqol=.05, pq=0.)
        result = pilot_decision(rows, IDS, dict(item='k6', baseline_arm='zero_g1'))
        self.assertEqual(result['next_action'], 'RUN_INPUT_SELF_REF_PILOT')

    def test_k6_missing_confirmation_is_inconclusive(self):
        rows = fixture(['zero_g1', 'oracle_g1', 'oracle_g2'], 'whole')
        del rows[IDS[-1], 'oracle_g2', False, 'whole']
        result = pilot_decision(rows, IDS, dict(item='k6', baseline_arm='zero_g1'))
        self.assertEqual(result['next_action'], 'INCONCLUSIVE_MISSING_PRIMARY')


if __name__ == '__main__':
    unittest.main()
