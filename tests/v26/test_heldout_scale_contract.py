"""Kaggle scale-decision and pinned-FAD pairing fixtures, without project audio."""
from pathlib import Path
import copy
import unittest
from heldout_scale_contract import heldout_decision,heldout_fad_shard as fad_shard,merge_heldout_fad_shards as merge_fad_shards

def scale_decision(*args):return heldout_decision(*args,item='k2',chosen='peak')


class ScaleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):assert Path('/kaggle/input').exists()

    def evidence(self):
        row=lambda mean,lo,hi:dict(n=56,mean=mean,ci95=[lo,hi])
        target={m:row(.1,.01,.2) for m in ['pq','visqol']}
        whole={m:row(0.,0.,0.) for m in ['pq','visqol','mel_ssim','kl']}
        fad=dict(row(0.,0.,0.),draws=10000,engine='pinned_reference')
        return target,whole,fad,dict(complete=True,n_sources=56)

    def test_all_required_evidence_can_win(self):
        self.assertEqual(scale_decision(*self.evidence())['verdict'],'WIN')

    def test_zero_lower_primary_is_not_superiority(self):
        args=self.evidence()
        for row in args[0].values():row['ci95'][0]=0.
        self.assertEqual(scale_decision(*args)['verdict'],'NULL')

    def test_each_noninferiority_gate_is_required(self):
        for metric in ['pq','visqol','mel_ssim','kl','fad']:
            args=self.evidence();row=args[2] if metric=='fad' else args[1][metric]
            row['ci95']=[0.,1.] if metric in ['kl','fad'] else [-1.,0.]
            self.assertEqual(scale_decision(*args)['verdict'],'NULL',metric)

    def test_missing_source_cannot_win(self):
        args=self.evidence();args[0]['pq']['n']=55
        self.assertEqual(scale_decision(*args)['verdict'],'INCONCLUSIVE')

    def test_fad_needs_ten_thousand_pinned_draws(self):
        for change in [dict(draws=2000),dict(engine='thin_svd')]:
            args=self.evidence();args[2].update(change)
            self.assertEqual(scale_decision(*args)['verdict'],'INCONCLUSIVE')

    def test_runtime_must_be_reported(self):
        args=self.evidence();args[3]['complete']=False
        self.assertEqual(scale_decision(*args)['verdict'],'INCONCLUSIVE')

    def test_margin_boundaries_are_inclusive(self):
        args=self.evidence()
        for metric,margin in [('pq',-.05),('visqol',-.02),('mel_ssim',-.005)]:args[1][metric]['ci95']=[margin,0.]
        args[1]['kl']['ci95']=[0.,.05];args[2]['ci95']=[0.,.02]
        self.assertEqual(scale_decision(*args)['verdict'],'WIN')

    def test_invalid_interval_fails_closed(self):
        for bounds in [[None,0.],[float('nan'),0.],[1.,0.]]:
            args=self.evidence();args[1]['pq']['ci95']=bounds
            self.assertEqual(scale_decision(*args)['verdict'],'INCONCLUSIVE')

    def test_paired_fad_translation_has_constant_delta(self):
        import numpy as np
        clean=np.array([[0.,0.],[1.,0.],[0.,1.],[1.,1.]])
        group=dict(C=clean,baseline=clean,candidate=clean+np.array([.2,0.]))
        data={k:copy.deepcopy(group) for k in ['raw','aligned']}
        result=fad_shard(data,0,20,draws=20)
        for row in result['records']:
            for key in ['raw','aligned']:self.assertAlmostEqual(row[key]['delta'],.04,places=7)

    def test_shards_preserve_full_source_resampling_plan(self):
        import numpy as np
        clean=np.array([[0.,0.],[1.,0.],[0.,1.],[1.,1.]])
        group=dict(C=clean,baseline=clean+.1,candidate=clean*.9)
        data={k:copy.deepcopy(group) for k in ['raw','aligned']}
        full=fad_shard(data,0,12,draws=12);first=fad_shard(data,0,5,draws=12);last=fad_shard(data,5,12,draws=12)
        self.assertEqual(full['indices_sha256'],last['indices_sha256'])
        self.assertEqual(full['records'],first['records']+last['records'])

    def merge_evidence(self):
        import hashlib
        import numpy as np
        expected=dict(source_ids=[str(i) for i in range(56)],cohort_sha256='cohort',
            evaluator_binding='evaluator',embeddings_sha256='embeddings',
            pinned_fad_sha256='pinned',contract_sha256='contract',item='k2',chosen='peak',baseline='hard',
            pilot_gate_sha256='gate',selection_source_ids=[str(i) for i in range(56,64)])
        ix=np.random.default_rng(20261117).integers(56,size=(10000,56))
        digest=hashlib.sha256(np.asarray(ix,dtype='<i8').tobytes()).hexdigest()
        point=dict(candidate=.1,baseline=.2)
        shards=[]
        for part in range(10):
            shards.append(dict(expected,status='COMPLETE_HELDOUT_SCALE_FAD_SHARD',part=part,
                n_sources=56,draws=10000,seed=20261117,engine='pinned_reference',numpy_version=np.__version__,
                start=1000*part,stop=1000*(part+1),indices_sha256=digest,
                points={k:dict(point) for k in ['raw','aligned']},
                records=[dict(draw=i,raw=dict(point,delta=-.1),aligned=dict(point,delta=-.1))
                         for i in range(1000*part,1000*(part+1))]))
        return shards,expected

    def test_merge_accepts_complete_bound_plan(self):
        result=merge_fad_shards(*self.merge_evidence())
        for row in result.values():
            self.assertEqual(row['ci95'],[-.1,-.1]);self.assertEqual(row['draws'],10000)

    def test_merge_rejects_missing_or_duplicate_draw(self):
        for duplicate in [False,True]:
            shards,expected=self.merge_evidence()
            if duplicate:shards[4]['records'][2]['draw']=4001
            else:shards[4]['records'].pop()
            with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_merge_rejects_wrong_source_order(self):
        shards,expected=self.merge_evidence();shards[0]['source_ids']=list(reversed(expected['source_ids']))
        with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_merge_rejects_changed_evidence_binding(self):
        for key in ['cohort_sha256','evaluator_binding','embeddings_sha256','pinned_fad_sha256','contract_sha256','item','chosen','baseline','pilot_gate_sha256','selection_source_ids']:
            shards,expected=self.merge_evidence();shards[9][key]='different'
            with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_merge_rejects_changed_resampling_plan(self):
        shards,expected=self.merge_evidence();shards[7]['indices_sha256']='different'
        with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_merge_rejects_nonfinite_or_inconsistent_delta(self):
        for value in [float('nan'),float('inf'),.2]:
            shards,expected=self.merge_evidence();shards[3]['records'][0]['raw']['delta']=value
            with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_merge_rejects_missing_or_duplicate_part(self):
        for duplicate in [False,True]:
            shards,expected=self.merge_evidence()
            if duplicate:shards[9]=copy.deepcopy(shards[0])
            else:shards.pop()
            with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_k3_uses_last3_full_context(self):
        result=heldout_decision(*self.evidence(),item='k3',chosen='Z646')
        self.assertEqual(result['target_region'],'last3');self.assertTrue(result['selection8_excluded'])

    def test_selection_source_cannot_enter_confirmation(self):
        shards,expected=self.merge_evidence();expected['selection_source_ids'][0]=expected['source_ids'][0]
        with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)

    def test_all64_cannot_replace_heldout56(self):
        shards,expected=self.merge_evidence();expected['source_ids']+=expected['selection_source_ids']
        with self.assertRaises(AssertionError):merge_fad_shards(shards,expected)


if __name__=='__main__':unittest.main()
