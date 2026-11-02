"""Prospective v3 synthetic degradations; no music or test data are bundled."""
import hashlib
import itertools
import json

import numpy as np
from scipy.signal import fftconvolve


def stable_seed(seed, *identity):
    payload = json.dumps([seed, *identity], separators=(',', ':'), allow_nan=False).encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:8], 'little')


def waveform_hash(x):
    return hashlib.sha256(np.ascontiguousarray(x, dtype='<f8').tobytes()).hexdigest()


def conditions(config):
    rows = [{'id': 'clean', 'snr_db': None, 'rt60_seconds': 0., 'noise': None}] if config['clean_control'] else []
    for snr, rt60, noise in itertools.product(config['snr_db'], config['rt60_seconds'], config['noise_types']):
        rows.append({'id': f'snr{snr}_rt{rt60:g}_{noise}', 'snr_db': snr, 'rt60_seconds': rt60, 'noise': noise})
    return rows


def degrade(mixture, sample_rate, condition, seed, song_id, clip_id):
    """Convolve then add noise at measured SNR, preserving target alignment.

    The returned signal is not clipped or normalized. RIR tails are statistical
    simulations; RT60 is a design parameter, not a measured room property.
    """
    x = np.asarray(mixture, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] != 2 or x.shape[1] < 2 or not np.isfinite(x).all():
        raise ValueError('Finite nonempty stereo required')
    if sample_rate <= 0 or not song_id or not clip_id:
        raise ValueError('Positive sample rate and explicit source identities required')
    rt60, snr, noise_type = condition['rt60_seconds'], condition['snr_db'], condition['noise']
    if not np.isfinite(rt60) or rt60 < 0 or (noise_type not in [None, 'white', 'pink']):
        raise ValueError('Invalid degradation condition')
    if (noise_type is None) != (snr is None) or (snr is not None and not np.isfinite(snr)):
        raise ValueError('Noise and finite SNR must be specified together')
    rng = np.random.default_rng(stable_seed(seed, song_id, clip_id, snr, rt60, noise_type))
    rir = np.ones((2, 1))
    if rt60 > 0:
        n = max(2, int(np.ceil(rt60 * sample_rate)))
        t = np.arange(1, n) / sample_rate
        tail = rng.normal(size=(2, n - 1)) * np.exp(-np.log(1000) * t / rt60)
        tail /= np.maximum(np.linalg.norm(tail, axis=1, keepdims=True), 1e-12)
        rir = np.concatenate([np.ones((2, 1)), tail], axis=1)
    reverberant = np.stack([fftconvolve(ch, h)[:x.shape[-1]] for ch, h in zip(x, rir)]) if rt60 else x.copy()
    noise = np.zeros_like(x)
    achieved = None
    if noise_type:
        power = np.mean(reverberant**2)
        if power <= 1e-24:
            raise ValueError('Cannot define SNR for silent mixture')
        noise = rng.normal(size=x.shape)
        if noise_type == 'pink':
            spectrum = np.fft.rfft(noise, axis=-1)
            spectrum[:, 0] = 0
            spectrum[:, 1:] /= np.sqrt(np.fft.rfftfreq(x.shape[-1], 1 / sample_rate)[1:])
            noise = np.fft.irfft(spectrum, n=x.shape[-1], axis=-1)
        noise *= np.sqrt(power / (10**(snr / 10) * np.mean(noise**2)))
        achieved = float(10 * np.log10(power / np.mean(noise**2)))
    y = reverberant + noise
    if not np.isfinite(y).all():
        raise ValueError('Non-finite degraded signal')
    return y, {'seed': seed, 'song_id': song_id, 'clip_id': clip_id, 'condition': condition,
               'achieved_snr_db': achieved, 'rir_sha256': waveform_hash(rir),
               'noise_sha256': waveform_hash(noise), 'output_sha256': waveform_hash(y),
               'sample_rate': sample_rate, 'samples': x.shape[-1], 'peak': float(abs(y).max()),
               'target_policy': 'unchanged_common_prefix_no_alignment'}
