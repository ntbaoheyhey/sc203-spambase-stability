"""Known-answer cluster/missingness checks; Kaggle-only execution."""
import unittest
from copy import deepcopy
from w5_cluster_stats import prevalence,paired_difference,attribution_shares


def rows(values):
    return [dict(source_id=sid,item_id=sid+':'+str(i),eligible=True,present=value,attribution='codec')
        for sid,items in values.items() for i,value in enumerate(items)]


class W5Clusters(unittest.TestCase):
    def test_equal_source_weight_with_missing_variants(self):
        result=prevalence(rows({'a':[True]+[None]*6,'b':[False]*7}),draws=1000)
        self.assertEqual(result['estimate'],.5)
        self.assertEqual(result['n_valid_sources'],2)
        self.assertEqual(result['n_valid_variants'],8)
        self.assertEqual(result['n_missing_variants'],6)

    def test_all_missing_is_not_absent(self):
        data=rows({'a':[None]*7,'b':[None]*7})
        for row in data[7:]:row['eligible']=False
        result=prevalence(data,draws=1000)
        self.assertIsNone(result['estimate']);self.assertIsNone(result['ci95'])
        self.assertEqual(result['n_missing_variants'],7)
        self.assertEqual(result['n_ineligible_variants'],7)

    def test_repeating_variants_does_not_add_clusters(self):
        data=rows({'a':[True]*7,'b':[False]*7,'c':[True,False]*3+[True]})
        extra=[dict(r,item_id=r['item_id']+':copy') for r in data]
        first=prevalence(data,draws=1000);second=prevalence(data+extra,draws=1000)
        for key in ['estimate','ci95','n_sources','bootstrap_valid']:self.assertEqual(first[key],second[key])

    def test_matching_precedes_arm_subtraction(self):
        a=rows({'a':[True,None],'b':[True,None]})
        b=rows({'a':[False,True],'b':[False,True]})
        result=paired_difference(a,b,draws=1000)
        self.assertEqual(result['estimate'],1.)
        self.assertEqual(result['ci95'],[1.,1.]);self.assertEqual(result['n_paired_variants'],2)

    def test_identical_pair_has_zero_difference(self):
        data=rows({'a':[True,False,None],'b':[False,True,None]})
        result=paired_difference(data,data,draws=1000)
        self.assertEqual(result['estimate'],0.);self.assertEqual(result['ci95'],[0.,0.])

    def test_duplicate_and_misaligned_pairs_fail(self):
        data=rows({'a':[True,False],'b':[False,True]})
        with self.assertRaises(AssertionError):prevalence(data+data[:1])
        other=deepcopy(data);other[0]['item_id']='wrong'
        with self.assertRaises(AssertionError):paired_difference(data,other)

    def test_attribution_keeps_unknown_positive_in_denominator(self):
        data=rows({'a':[True,True],'b':[True,True]})
        data[1]['attribution']=data[3]['attribution']='NA'
        result=attribution_shares(data,draws=1000)
        self.assertEqual(result['codec']['share'],.5);self.assertEqual(result['NA']['share'],.5)
        self.assertEqual(sum(r['share'] for r in result.values()),1.)

    def test_attribution_respects_unequal_subgroup_source_sizes(self):
        data=rows({'a':[True]*10,'b':[True]});data[-1]['attribution']='generator'
        result=attribution_shares(data,draws=1000)
        self.assertEqual(result['codec']['share'],.5)
        self.assertEqual(result['generator']['share'],.5)

    def test_zero_positive_and_single_valid_have_no_ci(self):
        data=rows({'a':[False]*7,'b':[None]*7})
        self.assertIsNone(prevalence(data,draws=1000)['ci95'])
        for result in attribution_shares(data,draws=1000).values():
            self.assertIsNone(result['share']);self.assertIsNone(result['ci95'])

    def test_deterministic_and_order_invariant(self):
        data=rows({'a':[True,False,None],'b':[False,False,True],'c':[True,None,True]})
        self.assertEqual(prevalence(data,draws=1000),prevalence(data[::-1],draws=1000))
        self.assertEqual(attribution_shares(data,draws=1000),attribution_shares(data[::-1],draws=1000))

    def test_ineligible_positive_and_invalid_label_fail(self):
        data=rows({'a':[True],'b':[False]});data[0]['eligible']=False
        with self.assertRaises(AssertionError):prevalence(data)
        with self.assertRaises(AssertionError):paired_difference(data,data)
        with self.assertRaises(AssertionError):attribution_shares(data)
        data[0]['eligible']=True;data[0]['attribution']='invented'
        with self.assertRaises(AssertionError):attribution_shares(data)


if __name__=='__main__':unittest.main()
