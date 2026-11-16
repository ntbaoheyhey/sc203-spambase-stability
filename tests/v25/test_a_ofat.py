"""Acceptance for newly integrated OFAT semantics; no audio/model calls."""
from copy import deepcopy
import unittest
import numpy as np
from a_ofat_stats import seed_configs,set_seed_floor,assess_effect,tolerance_verdict,ordered_group,rms_deficit,amplitude_clip,h7_analysis


class OFATTests(unittest.TestCase):
    def test_seed_mapping_uses_parameters(self):
        matrix=dict(reference=dict(seed=0,steps=10),configs=[
            dict(id='seed-'+str(i),family='OFAT',params=dict(seed=i,steps=10)) for i in reversed(range(5))])
        matrix['configs'].append(dict(id='wrong-steps',family='OFAT',params=dict(seed=1,steps=5)))
        self.assertEqual(seed_configs(matrix),['seed-'+str(i) for i in range(5)])
        bad=deepcopy(matrix);bad['configs'].append(deepcopy(bad['configs'][0]))
        with self.assertRaises(AssertionError):seed_configs(bad)

    def test_set_level_seed_floor(self):
        floor=set_seed_floor([0,1,2,3,4])
        self.assertAlmostEqual(floor['floor95'],3.55)
        self.assertEqual(len(floor['paired_set_differences']),10)
        with self.assertRaises(AssertionError):set_seed_floor(np.zeros((5,64)))

    def test_noise_and_zero_ci_are_distinct(self):
        self.assertEqual(assess_effect(dict(mean=.1,ci95=[.09,.11]),.2),'NOT_DETECTED_ABOVE_SEED_NOISE')
        self.assertEqual(assess_effect(dict(mean=.3,ci95=[-.1,.7]),.2),'INCONCLUSIVE_CI_INCLUDES_ZERO')
        self.assertEqual(assess_effect(dict(mean=-.3,ci95=[-.5,-.1]),.2),'DETECTED_ABOVE_SEED_NOISE')
        self.assertEqual(assess_effect(dict(mean=0,ci95=[0,0]),None),'INCONCLUSIVE_SEED_FLOOR_PENDING')

    def test_tolerance_requires_entire_interval(self):
        self.assertEqual(tolerance_verdict(dict(ci95=[-.02,.02]),.02),'WITHIN_TOLERANCE')
        self.assertEqual(tolerance_verdict(dict(ci95=[.021,.04]),.02),'FALSIFIED')
        self.assertEqual(tolerance_verdict(dict(ci95=[-.04,-.021]),.02),'FALSIFIED')
        self.assertEqual(tolerance_verdict(dict(ci95=[.01,.03]),.02),'INCONCLUSIVE')

    def test_source_order_and_split_guard(self):
        rows=[dict(source_id=str(i),official_split='train',config_id='O00') for i in range(64)]
        ids=[str(i) for i in range(64)]
        self.assertEqual(ordered_group({'O00':rows},'O00',ids),rows)
        with self.assertRaises(AssertionError):ordered_group({'O00':rows[::-1]},'O00',ids)
        rows[0]['official_split']='test'
        with self.assertRaises(AssertionError):ordered_group({'O00':rows},'O00',ids)

    def test_rms_deficit_has_no_zero_imputation(self):
        self.assertAlmostEqual(rms_deficit(dict(scores=dict(rms=.5),clean=dict(rms=1.))),6.020599913279624)
        for value in [0.,float('nan'),-1.]:
            self.assertIsNone(rms_deficit(dict(scores=dict(rms=value),clean=dict(rms=1.))))

    def test_clip_eligibility_is_metadata_only(self):
        cohort=dict(rows=[dict(source_id='a',group='Amplitude',specifics=['clip']),
            dict(source_id='b',group='Amplitude',specifics=['comp']),
            dict(source_id='c',group='Reverb',specifics=['clip'])])
        self.assertEqual(amplitude_clip(cohort),['a'])

    def test_h7_known_reduction_and_missing_coverage(self):
        ids=[str(i) for i in range(64)]
        matrix=dict(reference=dict(seed=0,input_gain='none'),configs=[
            dict(id='S'+str(i),family='OFAT',factor='seed',params=dict(seed=i,input_gain='none')) for i in range(5)])
        matrix['configs'].append(dict(id='G',family='OFAT',factor='input_gain',params=dict(seed=0,input_gain='peak_minus1')))
        cohort=dict(source_ids=ids,rows=[dict(source_id=sid,group='Amplitude',specifics=['clip']) for sid in ids])
        groups={c['id']:[dict(config_id=c['id'],source_id=sid,official_split='train',
            scores=dict(rms=1. if c['id']=='G' else .5+c['params']['seed']*.0001),
            clean=dict(rms=1.)) for sid in ids] for c in matrix['configs']}
        result=h7_analysis(groups,matrix,cohort)
        self.assertEqual(result['verdict'],'SUPPORTED')
        self.assertLess(result['contrasts']['G']['ci95'][1],-6.)
        groups['G'][0]['scores']['rms']=0.
        missing=h7_analysis(groups,matrix,cohort)
        self.assertEqual(missing['verdict'],'INCONCLUSIVE')
        self.assertEqual(missing['n_valid'],63)


if __name__=='__main__':unittest.main()
