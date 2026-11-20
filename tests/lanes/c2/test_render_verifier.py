"""Metadata-only checks for missing arms, changed identities and temporal support."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'scripts/lanes/c2'))
from verify_iad_render import validate_records


class RenderVerifier(unittest.TestCase):
    def setUp(self):
        self.spec = dict(training=dict(latent_source='oracle', checkpoint_sha256='a'*64,
            steps=400, manifest_sha256='b'*64), dev=dict(result_sha256='c'*64,
            split_lock_sha256='d'*64), strengths=[0, 1], profile='fast', row_count=1)
        self.canonical = {'s_deg1': dict(row_id='s_deg1', source_id='s', split='DEV_FIT', inner_split='train')}
        arms = ['C_ORACLE_ROUNDTRIP', 'IAD_ORACLE_w1000']
        rows = [dict(row_id='s_deg1', source_id='s', split='DEV_FIT', arm=arm, w=w,
            path=f'items/s_deg1/{arm}.wav', sha256='e'*64, pcm_float32_sha256='f'*64,
            checkpoint_sha256='a'*64, frames=1323000, score_support=[0, 1320960],
            sample_rate=44100, channels=2, export='FLOAT', starts=[0, 880640],
            valid_samples=[1320960, 442360], fitted_gain=False, fitted_lag=False,
            raw_chunk_peak=1.1, raw_chunk_clipped_fraction=0.01) for arm,w in zip(arms,[0,1])]
        self.manifest = dict(status='COMPLETE', split='DEV_FIT', checkpoint_sha256='a'*64,
            checkpoint_step=400, training_manifest_sha256='b'*64, dev_manifest_sha256='c'*64,
            latent_source='oracle', scorer_commit='c3pin', rows=rows, n_sources=1)
        item = dict(self.canonical['s_deg1'], arms={'C': {}, 'X': {}})
        item['arms'].update({row['arm']: dict(path='iad-render/'+row['path'],
            sha256=row['sha256'], pcm_float32_sha256=row['pcm_float32_sha256']) for row in rows})
        self.request = dict(api='c3-v33-devfit-v1.1', split='DEV_FIT', gate_eligible=False,
            profile='fast', candidate_arms=arms, split_lock_sha256='d'*64, scorer_commit='c3pin', items=[item])
        self.result = dict(status='COMPLETE_IAD_RENDER', n_sources=1, n_rows=2, quality_metrics_computed=0)

    def check(self):
        return validate_records(self.spec,self.manifest,self.request,self.result,self.canonical)

    def test_complete_sweep(self):
        self.assertEqual(self.check()['n_waveforms'],2)

    def test_missing_duplicate_or_changed_candidate(self):
        original=copy.deepcopy(self.manifest['rows'])
        for rows in [original[:1], original+[original[0]], [dict(original[0], sha256='0'*64), original[1]]]:
            self.manifest['rows']=rows
            with self.assertRaises(ValueError):self.check()

    def test_protected_identity_and_changed_support_rejected(self):
        self.request['items'][0]['split']='DEV_GATE'
        with self.assertRaises(ValueError):self.check()
        self.request['items'][0]['split']='DEV_FIT'
        self.manifest['rows'][0]['score_support']=[0,1323000]
        with self.assertRaises(ValueError):self.check()


if __name__=='__main__':unittest.main()
