"""Synthetic clean-cache ownership/identity tests, with a fake encoder only."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

import numpy as np
from sonic_panel import fgd_clean_cache as cache
import test_fgd_train_audio as extraction_fixture
from sonic_panel.fgd_contracts import sha256_file


def pin(path):
    return dict(path=str(path),sha256=sha256_file(path))


class CleanCacheTests(unittest.TestCase):
    def setUp(self):
        self.fixture = extraction_fixture.ExtractionTests('test_seven_original_variants_and_clean_identity')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.root = self.fixture.root
        rows = list(self.fixture.rows)
        for source in range(2,571):
            rows += [dict(row,id='source'+str(source)+'_deg'+str(i),source_id='source'+str(source))
                     for i,row in enumerate(self.fixture.rows,1)]
        manifest = self.root/'manifest.json'
        manifest.write_text(json.dumps(dict(role='fgd-train',sources=570,dataset_revision='b'*40,rows=rows)))
        self.fixture.spec['manifest'] = pin(manifest)
        self.audio = self.fixture.run_extract()
        self.audio_path = self.root/'out/result.json'
        weights = self.root/'weights.bin'
        weights.write_bytes(b'synthetic frozen weights identity')
        config = self.root/'config.json'
        config.write_text('{}')
        self.spec = dict(manifest=pin(manifest),audio_result=pin(self.audio_path),
            expected_lfs=self.fixture.spec['expected_lfs'],source_ids=['source1'],
            audio_logical_root=str(self.root/'out'),audio_mount=str(self.root/'out'),
            vae_weights=pin(weights),vae_config=pin(config),phase_r_audit={},phase_r_analysis={})
        self.encoder = Mock(return_value=np.zeros((1,64,645),dtype='float32'))

    def run_cache(self):
        with patch.object(cache,'require_codec_branch',return_value='CODEC_G2_ALLOWED'):
            return cache.build_clean_cache(self.spec,self.encoder,self.root/'ec')

    def refresh_audio(self):
        self.audio_path.write_text(json.dumps(self.audio))
        self.spec['audio_result'] = pin(self.audio_path)

    def test_one_mode_call_for_seven_variants(self):
        result = self.run_cache()
        self.assertEqual((result['sources'],result['samples'],result['model_calls']), (1,7,1))
        self.assertEqual(self.encoder.call_count,1)
        wave = self.encoder.call_args.args[0]
        self.assertEqual(wave.shape,(1,2,1323000))
        self.assertEqual(wave.dtype,np.float32)
        self.assertEqual(len({row['EC']['sha256'] for row in result['rows']}),1)
        self.assertFalse(result['full_train_cache'])
        self.assertEqual(result['training_steps'],0)

    def test_closed_phase_r_precedes_all_encoder_access(self):
        with patch.object(cache,'require_codec_branch',side_effect=ValueError('closed')):
            with self.assertRaisesRegex(ValueError,'closed'):
                cache.build_clean_cache(self.spec,self.encoder,self.root/'ec')
        self.encoder.assert_not_called()
        self.assertFalse((self.root/'ec').exists())

    def test_changed_model_bytes_refused_before_encoder(self):
        Path(self.spec['vae_weights']['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'Oobleck'):
            self.run_cache()
        self.encoder.assert_not_called()

    def test_incomplete_source_refused_before_encoder(self):
        self.audio['rows'].pop()
        self.refresh_audio()
        with self.assertRaisesRegex(ValueError,'Whole source'):
            self.run_cache()
        self.encoder.assert_not_called()

    def test_changed_audio_and_receipt_refused(self):
        Path(self.audio['rows'][0]['X']['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'audio or receipt changed'):
            self.run_cache()
        self.encoder.assert_not_called()

    def test_inconsistent_clean_identity_refused_before_encoder(self):
        row = self.audio['rows'][-1]
        path = Path(row['first_seen_C']['path'])
        first = json.loads(path.read_text())
        first['decoded']['sha256'] = 'f'*64
        path.write_text(json.dumps(first))
        row['first_seen_C'] = pin(path)
        self.refresh_audio()
        with self.assertRaisesRegex(ValueError,'Clean target identity differs'):
            self.run_cache()
        self.encoder.assert_not_called()

    def test_invalid_latent_keeps_failure_without_success(self):
        self.encoder.return_value = np.zeros((1,64,645),dtype='float16')
        with self.assertRaisesRegex(ValueError,'finite float32'):
            self.run_cache()
        self.assertEqual(self.encoder.call_count,1)
        self.assertFalse((self.root/'ec/result.json').exists())
        self.assertEqual(json.loads((self.root/'ec/failure.json').read_text())['completed_sources'],0)

    def test_existing_cache_never_regenerates_or_rewrites(self):
        self.run_cache()
        path = self.root/'ec/result.json'
        before = (path.read_bytes(),path.stat().st_mtime_ns)
        with self.assertRaises(FileExistsError):
            self.run_cache()
        self.assertEqual(self.encoder.call_count,1)
        self.assertEqual((path.read_bytes(),path.stat().st_mtime_ns),before)


if __name__ == '__main__':
    unittest.main(defaultTest='CleanCacheTests')
