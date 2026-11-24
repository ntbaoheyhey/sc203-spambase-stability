"""Shared hash-checked full-clip loading used by profiling and paired training."""
import numpy as np
import soundfile as sf
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_audio_channels import verify_decoded_reuse


def load_training_window(row, offset, window):
    if (type(offset) is not int or type(window) is not int
            or window <= 0 or offset < 0 or offset + window > 645):
        raise ValueError('Invalid aligned training window')
    loaded = {}
    for key in ('X', 'C'):
        pin = row[key]
        if sha256_file(pin['path']) != pin['sha256']:
            raise RuntimeError('Training audio changed on reuse')
        wave, rate = sf.read(pin['path'], dtype='float32', always_2d=True)
        wave = verify_decoded_reuse(wave, rate, pinned_json(row['first_seen_' + key]))
        loaded[key] = wave.T
    pin = row['EC']
    if sha256_file(pin['path']) != pin['sha256']:
        raise RuntimeError('Clean latent changed on reuse')
    latent = np.load(pin['path'], allow_pickle=False)
    if latent.ndim == 3 and latent.shape[0] == 1:
        latent = latent[0]
    if (latent.shape != (64, 645) or latent.dtype != np.float32
            or not np.isfinite(latent).all() or loaded['X'].shape != loaded['C'].shape
            or loaded['X'].shape[1] < 645 * 2048):
        raise RuntimeError('Pinned 30-second latent/audio alignment mismatch')
    start, end = offset * 2048, (offset + window) * 2048
    return loaded['X'][:, start:end], loaded['C'][:, start:end], latent[:, offset:offset + window].astype('float32')
