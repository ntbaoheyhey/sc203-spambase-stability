"""Explicit native-channel provenance using the established v8 mono adapter."""
import hashlib
import numpy as np
from sonic_panel.fgd_contracts import decoded_audio_digest


def canonical_audio(native, sample_rate):
    """Frames-first; never resample, trim, normalize, or change stored bytes."""
    native = np.asarray(native)
    if (sample_rate != 44100 or native.dtype != np.float32
        or native.ndim != 2 or native.shape[0] != 1323000
        or native.shape[1] not in (1, 2) or not np.isfinite(native).all()):
        raise ValueError('Expected finite 30-second mono/stereo original audio')
    # Exactly src/sonic_v8/audio_io.py, expressed in frames-first layout.
    canonical = np.repeat(native, 2, axis=1) if native.shape[1] == 1 else native
    info = dict(native_channels=native.shape[1], sample_rate=sample_rate,
        frames=native.shape[0],
        native_pcm_sha256=hashlib.sha256(native.T.copy().tobytes()).hexdigest(),
        canonical_pcm_sha256=hashlib.sha256(canonical.T.copy().tobytes()).hexdigest(),
        channel_adapter='duplicate_mono_without_gain' if native.shape[1] == 1 else 'identity')
    return canonical, info


def verify_decoded_reuse(native, sample_rate, first):
    canonical, observed = canonical_audio(native, sample_rate)
    if native.shape[1] == 1:
        if first.get('native_audio') != observed:
            raise ValueError('Native mono identity or explicit channel adapter differs')
    elif 'native_audio' in first and first['native_audio'] != observed:
        raise ValueError('Native stereo identity differs')
    if decoded_audio_digest(canonical, sample_rate) != first['decoded']:
        raise ValueError('Decoded audio differs from first-seen identity')
    return canonical
