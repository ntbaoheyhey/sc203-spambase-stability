"""Explicit stereo log-spectral distance; declared separately from author metrics."""
from .sonicmaster_types import paired_stereo

CONFIG = dict(n_fft=2048, hop_length=512, win_length=2048, window='hann',
              center=True, pad_mode='constant', magnitude_floor=1e-7,
              channel_reduce='arithmetic_mean', frame_reduce='mean_of_frequency_rms', units='dB')


def log_spectral_distance(reference, candidate, *, sample_rate=44100):
    import librosa
    import numpy as np
    reference, candidate = paired_stereo(reference, candidate, sample_rate=sample_rate)
    settings = {key: CONFIG[key] for key in ('n_fft','hop_length','win_length','window','center','pad_mode')}
    values = []
    for channel in range(2):
        a = np.abs(librosa.stft(reference[:, channel], **settings))
        b = np.abs(librosa.stft(candidate[:, channel], **settings))
        delta = 20 * np.log10(np.maximum(a, CONFIG['magnitude_floor'])) - 20 * np.log10(np.maximum(b, CONFIG['magnitude_floor']))
        values.append(float(np.mean(np.sqrt(np.mean(delta.astype(np.float64)**2, axis=0)))))
    assert np.isfinite(values).all()
    return dict(metric='c3_lsd_stereo_2048', value=float(np.mean(values)), channels=values,
                sample_rate=sample_rate, frames=len(reference), config=CONFIG, gain_fit=False)
