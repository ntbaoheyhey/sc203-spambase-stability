"""Check exact cropped native/stereo values and corruption refusal."""
import json
from pathlib import Path
import tempfile
import unittest
import numpy as np
import soundfile as sf
from sonic_panel.fgd_contracts import decoded_audio_digest, sha256_file
from sonic_panel.fgd_audio_channels import canonical_audio
from sonic_panel.fgd_training_io import load_training_window


class TrainingIOTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.row = {}
        self.waves = {}
        self.z = np.arange(64 * 645, dtype=np.float32).reshape(1, 64, 645) / 50000
        np.save(self.root / 'EC.npy', self.z, allow_pickle=False)
        self.row['EC'] = self.pin(self.root / 'EC.npy')
        for key, channels in [('X', 2), ('C', 1)]:
            wave = np.zeros((1323000, channels), dtype=np.float32)
            wave[2048:4096] = 0.25 if key == 'X' else -0.125
            path = self.root / (key + '.flac')
            sf.write(path, wave, 44100, subtype='PCM_24')
            actual, rate = sf.read(path, dtype='float32', always_2d=True)
            canonical, native = canonical_audio(actual, rate)
            first = dict(decoded=decoded_audio_digest(canonical, rate), native_audio=native)
            receipt = self.root / ('first-' + key + '.json')
            receipt.write_text(json.dumps(first))
            self.row[key] = self.pin(path)
            self.row['first_seen_' + key] = self.pin(receipt)
            self.waves[key] = canonical.T

    def tearDown(self):
        self.temp.cleanup()

    def pin(self, path):
        return dict(path=str(path), sha256=sha256_file(path))

    def test_exact_original_window_and_mono_rule(self):
        x, c, z = load_training_window(self.row, 1, 64)
        np.testing.assert_array_equal(x, self.waves['X'][:, 2048:65 * 2048])
        np.testing.assert_array_equal(c, self.waves['C'][:, 2048:65 * 2048])
        np.testing.assert_array_equal(z, self.z[0, :, 1:65])

    def test_changed_original_bytes_refused(self):
        with Path(self.row['X']['path']).open('ab') as stream:
            stream.write(b'changed')
        with self.assertRaisesRegex(RuntimeError, 'audio changed'):
            load_training_window(self.row, 0, 64)

    def test_first_seen_native_identity_refused(self):
        path = Path(self.row['first_seen_C']['path'])
        first = json.loads(path.read_text())
        first['native_audio']['native_pcm_sha256'] = '0' * 64
        path.write_text(json.dumps(first))
        self.row['first_seen_C'] = self.pin(path)
        with self.assertRaisesRegex(ValueError, 'Native mono'):
            load_training_window(self.row, 0, 64)

    def test_latent_shape_and_precision_refused(self):
        path = Path(self.row['EC']['path'])
        np.save(path, self.z.astype(np.float16), allow_pickle=False)
        self.row['EC'] = self.pin(path)
        with self.assertRaisesRegex(RuntimeError, 'alignment mismatch'):
            load_training_window(self.row, 0, 64)

    def test_out_of_bounds_before_file_read(self):
        for offset, window in [(-1, 64), (582, 64), (0, 0), (True, 64)]:
            with self.assertRaises(ValueError):
                load_training_window({}, offset, window)


if __name__ == '__main__':
    unittest.main()
