"""Mono compatibility and provenance regressions; no models or metrics."""
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
import soundfile as sf
from sonic_panel.fgd_audio_channels import canonical_audio, verify_decoded_reuse
from sonic_panel.fgd_contracts import decoded_audio_digest, sha256_file
from sonic_v8.audio_io import inspect_audio
from test_fgd_train_audio import ExtractionTests
from test_fgd_clean_cache import CleanCacheTests, pin


class NativeAudioTests(unittest.TestCase):
    def test_matches_locked_v8_adapter_and_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            for channels in (1, 2):
                path = Path(directory) / (str(channels) + '.flac')
                values = (np.arange(1323000, dtype=np.int32) % 65536 - 32768).astype(np.float32) / 32768
                sf.write(path, np.stack([values] * channels, axis=1), 44100, subtype='PCM_16')
                before = (sha256_file(path), path.stat().st_mtime_ns)
                raw, sr = sf.read(path, dtype='float32', always_2d=True)
                actual, info = canonical_audio(raw, sr)
                reference, original_info = inspect_audio(path)
                self.assertTrue(np.array_equal(actual.T, reference))
                self.assertEqual(info, original_info)
                first = dict(decoded=decoded_audio_digest(actual, sr))
                if channels == 1:
                    first['native_audio'] = info
                self.assertTrue(np.array_equal(verify_decoded_reuse(raw, sr, first), actual))
                self.assertEqual((sha256_file(path), path.stat().st_mtime_ns), before)

    def test_native_mono_receipt_required_and_tampering_rejected(self):
        wave = np.zeros((1323000, 1), dtype=np.float32)
        stereo, info = canonical_audio(wave, 44100)
        first = dict(decoded=decoded_audio_digest(stereo, 44100), native_audio=info)
        for field in ('native_pcm_sha256', 'canonical_pcm_sha256', 'channel_adapter', 'native_channels'):
            bad = dict(first, native_audio=dict(info, **{field: 'changed'}))
            with self.assertRaises(ValueError):
                verify_decoded_reuse(wave, 44100, bad)
        with self.assertRaises(ValueError):
            verify_decoded_reuse(wave, 44100, dict(decoded=first['decoded']))

    def test_no_trimming_resampling_or_channel_discard(self):
        for wave, sr in [(np.zeros((100, 1), np.float32), 44100),
                         (np.zeros((1323000, 3), np.float32), 44100),
                         (np.zeros((1323000, 1), np.float32), 48000)]:
            with self.assertRaises(ValueError):
                canonical_audio(wave, sr)

    def test_original_mono_flac_extraction_and_single_source_encoding(self):
        fixture = CleanCacheTests('test_one_mode_call_for_seven_variants')
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        extraction = fixture.fixture
        buf = io.BytesIO()
        sf.write(buf, np.full((1323000, 1), 0.25, np.float32), 44100,
                 format='FLAC', subtype='PCM_16')
        body = buf.getvalue()
        for row in extraction.items:
            row['gt_flac'] = body
        extraction.refresh()
        result = extraction.run_extract('mono')
        fixture.spec.update(audio_result=pin(fixture.root / 'mono/result.json'),
                            expected_lfs=extraction.spec['expected_lfs'],
                            audio_logical_root=str(fixture.root / 'mono'),
                            audio_mount=str(fixture.root / 'mono'))
        for row in result['rows']:
            self.assertEqual(Path(row['C']['path']).read_bytes(), body)
            first = json.loads(Path(row['first_seen_C']['path']).read_text())
            self.assertEqual(first['native_audio']['native_channels'], 1)
            self.assertEqual(first['native_audio']['channel_adapter'], 'duplicate_mono_without_gain')
            self.assertEqual(first['original_flac_sha256'], sha256_file(row['C']['path']))
        output = fixture.run_cache()
        self.assertEqual((output['sources'], output['samples']), (1, 7))
        fixture.encoder.assert_called_once()
        self.assertTrue(np.all(fixture.encoder.call_args.args[0] == np.float32(0.25)))


if __name__ == '__main__':
    unittest.main(defaultTest='NativeAudioTests')
