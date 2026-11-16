"""Known-answer importance acceptance fixtures; execute on Kaggle only."""
from copy import deepcopy
import unittest
import numpy as np
from a_importance_stats import categorical_matrix,validate_joint,seed_floor,importance


class ImportanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.space={'x':[0,1,2,3,4],'noise':list(range(8))}
        cls.configs=[dict(id=f'J{i:02d}',family='joint',params={'x':i//8,'noise':i%8}) for i in range(40)]
        cls.outcomes={c['id']:dict(value=10*c['params']['x'],n_sources=64,official_split='train') for c in cls.configs}
        cls.result=importance(cls.configs,cls.space,cls.outcomes,'maximize')

    def test_coverage_and_domain_rejection(self):
        for configs,outcomes in [(self.configs[:-1],self.outcomes),(self.configs[:39]+self.configs[:1],self.outcomes)]:
            with self.assertRaises(AssertionError):validate_joint(configs,outcomes)
        for key,value in [('n_sources',63),('official_split','test'),('value',float('nan'))]:
            outcomes=deepcopy(self.outcomes);outcomes['J00'][key]=value
            with self.assertRaises(AssertionError):validate_joint(self.configs,outcomes)

    def test_one_hot_locked_levels(self):
        x,names=categorical_matrix(self.configs,self.space)
        self.assertEqual(names,['noise','x']);self.assertEqual(x.shape,(40,13))
        np.testing.assert_array_equal(x.sum(axis=1),np.full(40,2))
        np.testing.assert_array_equal(x[9],np.array([0,1,0,0,0,0,0,0,0,1,0,0,0]))

    def test_seed_floor_known_answer(self):
        values=np.arange(5)[:,None]+np.arange(64)[None,:]
        result=seed_floor(values)
        self.assertAlmostEqual(result['floor95'],3.55)
        self.assertEqual(result['n_pairs'],10)
        self.assertAlmostEqual(result['variance_of_seed_means'],2.5)

    def test_constant_outcome_is_unavailable(self):
        outcomes=deepcopy(self.outcomes)
        for row in outcomes.values():row['value']=1.
        result=importance(self.configs,self.space,outcomes,'maximize')
        self.assertEqual(result['status'],'NA_CONSTANT_OUTCOME')
        self.assertIsNone(result['fanova']);self.assertFalse(result['reliable_for_interpretation'])

    def test_dominant_factor_and_prediction(self):
        result=self.result
        self.assertGreater(result['fanova']['raw']['x'],result['fanova']['raw']['noise'])
        self.assertGreater(result['ped_anova']['raw']['x'],result['ped_anova']['raw']['noise'])
        self.assertTrue(result['reliable_for_interpretation'])
        self.assertAlmostEqual(sum(result['fanova']['normalized'].values()),1.)

    def test_loo_omits_config_and_baseline_is_mean39(self):
        folds=self.result['cross_validation']['folds'];self.assertEqual(len(folds),40)
        for fold in folds:
            ids=fold['training_configs'];self.assertEqual(len(set(ids)),39)
            self.assertNotIn(fold['held_out'],ids)
            mean=sum(self.outcomes[c]['value'] for c in ids)/39
            self.assertAlmostEqual(fold['baseline_mean39'],mean)

    def test_deterministic_and_direction_with_ties(self):
        again=importance(self.configs,self.space,self.outcomes,'maximize')
        self.assertEqual(again,self.result)
        outcomes=deepcopy(self.outcomes)
        for row in outcomes.values():row['value']=-row['value']
        inverse=importance(self.configs,self.space,outcomes,'minimize')
        self.assertEqual(inverse['ped_anova'],self.result['ped_anova'])
        self.assertEqual(inverse['ped_anova']['n_top_including_ties'],16)


if __name__=='__main__':unittest.main()
