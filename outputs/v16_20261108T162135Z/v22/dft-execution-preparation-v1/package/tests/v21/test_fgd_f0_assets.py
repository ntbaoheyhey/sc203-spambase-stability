"""Synthetic mount faults must refuse F0 without inference or metric calls."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

from sonic_panel.fgd_f0_assets import FRAMES, ORIGINAL_FRAMES, load_f0_sample, verify_f0_mounted_assets
from sonic_panel.fgd_contracts import decoded_audio_digest


class MountedAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.mount = self.root/'mounted'
        self.mount.mkdir()

    def pin(self, path):
        return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())

    def write(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, sort_keys=True)+'\n')
        return self.pin(path)

    def fixture(self, mixed=False, latent_dtype=np.float32):
        revision = '1'*40
        rows = [dict(id='source_deg'+str(i), source_id='source', role='fgd-dev', official_split='train',
            metadata_row_sha256='2'*64, shard='data/1.parquet', prompt='fixed prompt', specifics=['volume'])
            for i in range(1, 8)]
        manifest = self.write(self.root/'manifest.json', dict(rows=rows, sources=64, role='fgd-dev',
            dataset='amaai-lab/SonicMasterDataset', dataset_revision=revision))
        audio_root = self.mount/'audio-owner'
        shard = audio_root/'fgd-audio/verified-shards/1-attempt-1.parquet'
        shard.parent.mkdir(parents=True)
        shard.write_bytes(b'synthetic stored bytes, no dataset audio')
        lfs = self.write(self.root/'lfs.json', dict(dataset='amaai-lab/SonicMasterDataset', dataset_revision=revision,
            files=[dict(path='data/1.parquet', size=shard.stat().st_size, expected_sha256=self.pin(shard)['sha256'],
                whole_shard_download_allowed=not mixed, stored_shard_official_rows={'train':7, 'test':1} if mixed else {'train':7},
                selected_row_ids=[row['id'] for row in rows])]))
        stored_data = dict(status='VERIFIED_LFS_BYTES', shard='data/1.parquet',
            stored_path=str(shard.relative_to(audio_root)), dataset_revision=revision, expected_manifest_sha256=lfs['sha256'])
        stored_file = shard.with_suffix('.json')
        stored = self.write(stored_file, stored_data)
        stored['path'] = str(stored_file.relative_to(audio_root))
        wave = np.zeros((ORIGINAL_FRAMES, 2), dtype=np.float32)
        audio_rows = []
        for row in rows:
            folder = audio_root/'fgd-audio'/row['id']
            folder.mkdir()
            record = dict(row, revision=revision, manifest_sha256=manifest['sha256'],
                stored_shard_receipt=stored, hashes={}, metric_calls=0, model_calls=0)
            for branch in ('X','C'):
                flac, wav = folder/(branch+'.flac'), folder/(branch+'-pcm16.wav')
                sf.write(flac, wave, 44100, subtype='PCM_16')
                sf.write(wav, wave, 44100, subtype='PCM_16')
                decoded = decoded_audio_digest(wave, 44100)
                first = self.write(folder/('first-seen-'+branch+'.json'), dict(id=row['id'], source_id='source',
                    branch=branch, role='fgd-dev', official_split='train', decoded=decoded,
                    original_flac_sha256=self.pin(flac)['sha256'], manifest_sha256=manifest['sha256'],
                    stored_shard_receipt_sha256=stored['sha256']))
                first['path'] = str(Path(first['path']).relative_to(audio_root))
                record['hashes'][branch] = dict(original_flac_sha256=self.pin(flac)['sha256'],
                    pcm16_wav_sha256=self.pin(wav)['sha256'], decoded=decoded, first_seen_receipt=first)
            self.write(folder/'receipt.json', record)
            audio_rows.append(record)
        audio_result = self.write(audio_root/'fgd-audio/result.json', dict(status='COMPLETE_VERIFIED_TRAIN_AUDIO',
            rows=audio_rows, samples=7, sources=1, manifest_sha256=manifest['sha256'], expected_lfs_sha256=lfs['sha256'],
            transfers=[stored_data], test_or_validation_audio=False))
        generated_root = self.mount/'generated-owner'
        clean = generated_root/'fgd-baseline-generated/source'
        clean.mkdir(parents=True)
        np.save(clean/'EC-float32.npy', np.zeros((1,64,645),dtype=latent_dtype), allow_pickle=False)
        np.save(clean/'EC.npy', np.zeros((1,64,645),dtype=np.float16), allow_pickle=False)
        sf.write(clean/'Cv.wav', wave[:FRAMES], 44100, subtype='PCM_16')
        clean_receipt = self.write(clean/'receipt.json', dict(source_id='source',
            C_pcm16_sha256=audio_rows[0]['hashes']['C']['pcm16_wav_sha256'],
            EC_input='verified PCM16 baseline export of C', metric_calls=0,
            hashes={path.name:self.pin(path)['sha256'] for path in clean.iterdir()}))
        clean_receipt['path'] = str(Path(clean_receipt['path']).relative_to(generated_root))
        generated_rows = []
        for row, audio in zip(rows, audio_rows):
            record = dict(row, manifest_sha256=manifest['sha256'], input_result_sha256=audio_result['sha256'],
                metric_calls=0, training_steps=0, clean_receipt=clean_receipt,
                X_pcm16_sha256=audio['hashes']['X']['pcm16_wav_sha256'], C_pcm16_sha256=audio['hashes']['C']['pcm16_wav_sha256'])
            self.write(generated_root/'fgd-baseline-generated'/row['id']/'receipt.json', record)
            generated_rows.append(record)
        generated_result = self.write(generated_root/'fgd-baseline-generated/result.json', dict(
            status='COMPLETE_FIXED_BASELINE_GENERATION', rows=generated_rows, sources=1, samples=7,
            metric_calls=0, training_steps=0, fresh_test_accessed=False, official_split='train',
            input_result_sha256=audio_result['sha256'], manifest_sha256=manifest['sha256']))
        reference = io.BytesIO()
        sf.write(reference,wave[:FRAMES],44100,format='WAV',subtype='PCM_16')
        self.verified = dict(clean_rows=[dict(source_id='source',cv_sha256=self.pin(clean/'Cv.wav')['sha256'],
            clean_sha256=hashlib.sha256(reference.getvalue()).hexdigest())],metric_binding='a'*64)
        self.shard = shard
        self.spec = dict(rows=rows, manifest=manifest,lfs_manifest=lfs,dataset_revision=revision,
            audio_results=[audio_result],generated_results=[generated_result])
        return self.spec

    def verify(self):
        # Only this synthetic fixture bypasses the independently tested causal/checkpoint gate.
        with patch('sonic_panel.fgd_f0_assets.verify_f0_evaluation_bindings',return_value=self.verified):
            return verify_f0_mounted_assets(self.spec,self.mount)

    def test_closed_gate_precedes_any_mount_read(self):
        with self.assertRaisesRegex(ValueError,'remains gated'):
            verify_f0_mounted_assets({}, self.root/'not-present')

    def test_original_mounts_and_use_preserve_shapes_and_bytes(self):
        self.fixture()
        result = self.verify()
        self.assertEqual(result['verified_stored_shards'],1)
        self.assertEqual((result['metric_calls'],result['model_calls'],result['audio_downloads'],result['clean_latents_regenerated']),(0,0,0,0))
        ec, x, c = load_f0_sample(result['samples']['source_deg1'])
        self.assertEqual(ec.shape,(1,64,645))
        self.assertEqual(x.shape,c.shape)
        self.assertEqual(x.shape,(1,2,FRAMES))
        self.assertTrue(np.array_equal(x,c))

    def test_changed_stored_shard_refuses(self):
        self.fixture()
        self.shard.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'size/SHA256'):self.verify()

    def test_mixed_split_shard_refuses(self):
        self.fixture(mixed=True)
        with self.assertRaisesRegex(ValueError,'train-only'):self.verify()

    def test_duplicate_audio_owner_refuses(self):
        self.fixture()
        self.spec['audio_results'] *= 2
        with self.assertRaisesRegex(ValueError,'duplicate original audio'):self.verify()

    def test_partial_original_source_refuses(self):
        self.fixture()
        path=Path(self.spec['audio_results'][0]['path'])
        data=json.loads(path.read_text()); data['rows'].pop(); data['samples']=6
        self.spec['audio_results'][0]=self.write(path,data)
        with self.assertRaisesRegex(ValueError,'complete unique source'):self.verify()

    def test_path_traversal_in_original_receipt_refuses(self):
        self.fixture()
        path=Path(self.spec['audio_results'][0]['path'])
        data=json.loads(path.read_text()); data['rows'][0]['stored_shard_receipt']['path']='../foreign.json'
        self.write(path.parent/'source_deg1/receipt.json',data['rows'][0])
        self.spec['audio_results'][0]=self.write(path,data)
        with self.assertRaisesRegex(ValueError,'Unsafe mounted'):self.verify()

    def test_inherited_cv_hash_must_equal_original(self):
        self.fixture()
        self.verified['clean_rows'][0]['cv_sha256']='b'*64
        with self.assertRaisesRegex(ValueError,'Inherited Cv differs'):self.verify()

    def test_first_seen_audio_is_rechecked_at_use(self):
        self.fixture()
        record=self.verify()['samples']['source_deg1']
        Path(record['audio']['X']['flac']['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'changed on reuse'):load_f0_sample(record)

    def test_cropped_clean_identity_cannot_drift(self):
        self.fixture()
        record=self.verify()['samples']['source_deg1']
        record['clean_reference']['clean_sha256']='c'*64
        with self.assertRaisesRegex(ValueError,'Cropped clean PCM'):load_f0_sample(record)

    def test_half_precision_copy_cannot_replace_original_ec(self):
        self.fixture(latent_dtype=np.float16)
        record=self.verify()['samples']['source_deg1']
        with self.assertRaisesRegex(ValueError,'finite float32'):load_f0_sample(record)


if __name__=='__main__':
    unittest.main(verbosity=2)
