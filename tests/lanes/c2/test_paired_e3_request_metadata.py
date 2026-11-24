"""Synthetic metadata mutations; no waveform, tensor or statistical computation."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c2'))
from prepare_paired_e3_request import ARMS, combine


class PairedE3Request(unittest.TestCase):
    def setUp(self):
        folder = ROOT / 'outputs/lanes/c2/jobs/c2-iad-render-e2-p001-r1/collected/iad-render'
        q2 = json.loads((folder / 'scoring_request.json').read_text())
        m2 = json.loads((folder / 'manifest.json').read_text())
        old = q2['candidate_arms']
        names = dict(zip(old, ARMS))
        q4, m4 = copy.deepcopy(q2), copy.deepcopy(m2)
        self.native = {}
        for item in q2['items']:
            item['arms'] = {names.get(key, key): value for key, value in item['arms'].items()}
            for arm in ARMS:
                item['arms'][arm]['path'] = 'iad-render/items/' + item['row_id'] + '/' + arm + '.wav'
            self.native[item['row_id']] = dict(source_id=item['source_id'],
                latent=dict(path='items/' + item['row_id'] + '/latents.npz',
                            sha256='a' * 64, bytes=123, layout='NCT', shape=[2, 64, 645], hop=2048),
                **{role: {key: item['arms'][role][key] for key in ('sha256', 'pcm_float32_sha256')}
                   for role in ('C', 'X')})
        q2['candidate_arms'] = ARMS.copy()
        for item in q4['items']:
            item['arms'] = {key: value for key, value in item['arms'].items() if key in ('C', 'X', old[0])}
            item['arms']['DFT0_SONIC'] = item['arms'].pop(old[0])
            item['arms']['DFT0_SONIC']['path'] = 'c4-v33-dft0-audio/items/' + item['row_id'] + '/DFT0_SONIC.wav'
        q4['candidate_arms'] = ['DFT0_SONIC']
        m4['rows'] = [row for row in m4['rows'] if row['arm'] == old[0]]
        for i, (request, manifest) in enumerate([(q2, m2), (q4, m4)]):
            checkpoint = ('b' if i == 0 else 'c') * 64
            manifest.update(latent_source='sonic', latent_manifest_sha256='d' * 64,
                            latent_contract_sha256='e' * 64, checkpoint_step=2000,
                            checkpoint_sha256=checkpoint)
            request['renderer_provenance']['checkpoint_sha256'] = checkpoint
            for row in manifest['rows']:
                row['arm'] = names[row['arm']] if i == 0 else 'DFT0_SONIC'
                row['path'] = 'items/' + row['row_id'] + '/' + row['arm'] + '.wav'
                row['checkpoint_sha256'] = checkpoint
                row['latent'] = copy.deepcopy(self.native[row['row_id']]['latent'])
                if i == 1:
                    row.update(w=1, input_x=None)
        self.requests = [q2, q4]
        self.manifests = [m2, m4]
        self.training = dict(status='VERIFIED_PAIRED_E3_METADATA', steps_per_arm=2000,
            train_sources=147, paired_training_samples=8000,
            c2_checkpoint_chain=[dict(sha256='b' * 64)], c4_checkpoint_chain=[dict(sha256='c' * 64)])

    def check(self, profile='full'):
        return combine(self.requests, self.manifests, self.training, self.native, profile=profile)

    def test_six_arms_preserved_without_mutating_inputs_or_authorizing_scoring(self):
        before = copy.deepcopy(self.requests)
        for profile in ('fast', 'full'):
            result = self.check(profile)
            self.assertEqual(result['candidate_arms'], ARMS + ['DFT0_SONIC'])
            self.assertEqual(len(result['items']), 28)
            self.assertEqual(len(result['renderer_provenance_by_arm']), 6)
            self.assertEqual(result['profile'], profile)
            self.assertFalse(result['submission_authorized'])
        self.assertEqual(self.requests, before)

    def test_same_row_cannot_hide_changed_latent_archive(self):
        self.manifests[1]['rows'][0]['latent']['sha256'] = 'f' * 64
        with self.assertRaisesRegex(AssertionError, 'latent identity'):
            self.check()

    def test_reference_pcm_must_match_native_latent_record(self):
        self.requests[1]['items'][0]['arms']['X']['pcm_float32_sha256'] = 'f' * 64
        with self.assertRaisesRegex(AssertionError, 'Reference/latent'):
            self.check()

    def test_e2_metadata_cannot_be_relabelled_as_e3(self):
        for field, value, message in [('latent_source', 'oracle', 'Sonic'),
                                      ('checkpoint_step', 400, 'checkpoint')]:
            with self.subTest(field=field):
                changed = copy.deepcopy(self.manifests)
                changed[1][field] = value
                with self.assertRaisesRegex(AssertionError, message):
                    combine(self.requests, changed, self.training, self.native, profile='full')

    def test_missing_duplicate_and_reordered_pairs_rejected(self):
        for mode in ('missing', 'duplicate', 'reordered'):
            with self.subTest(mode=mode):
                changed = copy.deepcopy(self.requests)
                items = changed[1]['items']
                if mode == 'missing':
                    items.pop()
                elif mode == 'duplicate':
                    items[-1] = copy.deepcopy(items[0])
                else:
                    items.reverse()
                with self.assertRaisesRegex(AssertionError, 'pair order'):
                    combine(changed, self.manifests, self.training, self.native, profile='full')

    def test_render_checkpoint_must_end_the_verified_training_chain(self):
        self.training['c4_checkpoint_chain'][-1]['sha256'] = 'f' * 64
        with self.assertRaisesRegex(AssertionError, 'trained checkpoint'):
            self.check()

    def test_dft0_cannot_consume_x(self):
        self.manifests[1]['rows'][0]['input_x'] = copy.deepcopy(self.manifests[0]['rows'][0]['input_x'])
        with self.assertRaisesRegex(AssertionError, 'DFT0 must not consume X'):
            self.check()


if __name__ == '__main__':
    unittest.main()
