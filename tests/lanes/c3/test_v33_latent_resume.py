"""Resume identity tests prevent latent reuse across sources or configurations."""
import copy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from src.lanes.c3.latent.resume import validate_resume_record


class ResumeTests(unittest.TestCase):
    def setUp(self):
        item = dict(row_id='a_deg1', source_id='a', split='POOL_TRAIN', prompt='restore', global_index=10)
        self.spec = dict(items=[item], contract_sha256='c'*64, split_lock_sha256='d'*64,
                         engine='SM5_PR5_FP32', dataset_revision='revision', source_hashes={'worker':'e'*64})
        self.record = dict(item, **{k:v for k,v in self.spec.items() if k != 'items'},
            files=[dict(name=name, bytes=20, sha256='f'*64) for name in
                   ['C.flac','X.flac','latents.npz','S.wav','S_FLOAT.wav','Cv_FLOAT.wav']],
            latent_dtype='float32', latent_shape=[2,64,645], sample_rate=44100, input_frames=1323000,
            score_support=[0,1320960], starts=[0,880640], valid_samples=[1320960,442360],
            author_export='PCM_16', internal_export='FLOAT')

    def test_complete_matching_resume(self):
        self.assertEqual(validate_resume_record(self.record, self.spec, set()), 'a_deg1')

    def test_identity_config_membership_and_duplicate_rejected(self):
        for key, wrong in [('source_id','b'), ('row_id','b_deg1'), ('global_index',11),
                           ('prompt','different'), ('engine','APPROX'), ('dataset_revision','other'),
                           ('source_hashes',{}), ('contract_sha256','0'*64)]:
            record = dict(self.record, **{key:wrong})
            with self.subTest(key=key), self.assertRaises(AssertionError):
                validate_resume_record(record, self.spec, set())
        with self.assertRaises(AssertionError):
            validate_resume_record(self.record, self.spec, {'a_deg1'})

    def test_missing_artifact_and_unsafe_path_rejected(self):
        for name in ['../S.wav', '/S.wav', 'nested/S.wav']:
            record = copy.deepcopy(self.record)
            record['files'][0]['name'] = name
            with self.subTest(name=name), self.assertRaises(AssertionError):
                validate_resume_record(record, self.spec, set())
        record = copy.deepcopy(self.record)
        record['files'] = record['files'][:-1]
        with self.assertRaises(AssertionError):
            validate_resume_record(record, self.spec, set())


if __name__ == '__main__':
    unittest.main()
