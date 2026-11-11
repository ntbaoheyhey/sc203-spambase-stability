"""Native mono/stereo input adapter; preserves samples, rate and amplitude."""
from pathlib import Path
import hashlib
import numpy as np
import soundfile as sf


def inspect_audio(path):
    raw, sr = sf.read(path, dtype='float32', always_2d=True)
    if sr != 44100 or raw.shape[1] not in (1, 2) or raw.shape[0] != 1323000 or not np.isfinite(raw).all():
        raise ValueError('Invalid pinned audio format: ' + Path(path).name)
    native = raw.T.copy()
    canonical = np.repeat(native, 2, axis=0) if native.shape[0] == 1 else native
    return canonical, {
        'native_channels': native.shape[0], 'sample_rate': sr, 'frames': native.shape[1],
        'native_pcm_sha256': hashlib.sha256(native.tobytes()).hexdigest(),
        'canonical_pcm_sha256': hashlib.sha256(canonical.tobytes()).hexdigest(),
        'channel_adapter': 'duplicate_mono_without_gain' if native.shape[0] == 1 else 'identity',
    }


def load_audio(path):
    return inspect_audio(path)[0]
