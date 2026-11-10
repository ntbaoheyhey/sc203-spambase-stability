"""Planted statistical effects and strict complete-support boundary checks."""
import copy
import unittest
from analyze_train_dev_baselines import BRANCHES, compare, estimate, validate_support


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.manifest = dict(role='fgd-dev', sources=3, rows=[dict(id=s+'_deg'+str(i),
            source_id=s, role='fgd-dev', official_split='train', specifics=['volume'])
            for s in ['a', 'b', 'c'] for i in range(1,8)])
        rows = [dict(sample_id=r['id'], source_id=r['source_id'], role='fgd-dev',
            official_split='train', manifest_sha256='pin', selection=False,
            clean_used_for_fit=False, attributes=r['specifics'], clean_sha256='clean-'+r['source_id'],
            scores={b:{} for b in BRANCHES}) for r in self.manifest['rows']]
        self.result = dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES', role='fgd-dev',
            official_split='train', manifest_sha256='pin', selection=False, training=False,
            descriptive_only=True, fresh_test_accessed=False, sources=3, samples=21, rows=rows,
            clean_rows=[dict(source_id=s, official_split='train', scores={'clean':{},'Cv':{}},
                audio_hashes={'clean':'clean-'+s}) for s in ['a','b','c']])

    def check(self):
        return validate_support(self.manifest, [self.result], 'pin')

    def test_complete_support(self):
        rows, clean = self.check()
        self.assertEqual((len(rows),len(clean)), (21,3))

    def test_missing_variant_stops_before_statistics(self):
        self.result['rows'].pop(); self.result['samples'] -= 1
        with self.assertRaises(AssertionError): self.check()

    def test_duplicate_owner(self):
        with self.assertRaises(AssertionError):
            validate_support(self.manifest, [self.result,copy.deepcopy(self.result)], 'pin')

    def test_test_split_rejected(self):
        self.manifest['rows'][0]['official_split'] = 'test'
        with self.assertRaises(AssertionError): self.check()

    def test_clean_fit_rejected(self):
        self.result['rows'][0]['clean_used_for_fit'] = True
        with self.assertRaises(AssertionError): self.check()

    def test_changed_degradation_labels_rejected(self):
        self.result['rows'][0]['attributes'] = ['comp']
        with self.assertRaises(AssertionError): self.check()

    def test_constant_paired_effect(self):
        result = compare(['a','a','b','b'], [.3,.5,.7,.9], [.2,.4,.6,.8])
        for key in ['mean','ci_low','ci_high']:
            self.assertAlmostEqual(result['delta_method_minus_comparator'][key], .1)

    def test_variants_do_not_inflate_source_count(self):
        basic = estimate(['a','b','c'], [0.,.4,1.])
        repeated = estimate(['a']*7+['b']*7+['c']*7, [0.]*7+[.4]*7+[1.]*7)
        self.assertEqual(basic['sources'], repeated['sources'])
        for key in ['mean','ci_low','ci_high']:
            self.assertAlmostEqual(basic[key], repeated[key])

    def test_subgroup_gives_equal_source_weight(self):
        self.assertEqual(estimate(['a']*7+['b'], [0.]*7+[1.])['mean'], .5)

    def test_one_source_has_no_confidence_interval(self):
        result = estimate(['a']*7, [0.]*7)
        self.assertIsNone(result['ci_low'])
        self.assertEqual(result['status'], 'POINT_ONLY_SINGLE_SOURCE')

    def test_missing_secondary_is_reported_not_dropped(self):
        result = compare(['a','b'], [None,1.], [0.,.5])
        self.assertEqual(result['status'], 'UNRESOLVED_MISSING_VALUES')
        self.assertEqual(result['missing_pairs'], 1)

    def test_nonfinite_values_rejected(self):
        with self.assertRaises(AssertionError): estimate(['a','b'], [0.,float('nan')])


if __name__ == '__main__':
    unittest.main(verbosity=2)
