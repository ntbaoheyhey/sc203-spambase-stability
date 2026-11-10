"""Prospective WS5 transform. No search, fitting, IO, or test-set selection.

Only synthetic controls are permitted without the original real-data gates.
The fixed WS3 B1 implementation remains separate and unchanged.
"""
from dataclasses import dataclass, asdict
import math
import numpy as np
import librosa
from scipy.ndimage import uniform_filter1d
from b1_transfer import LOCK, validate, ensure_realdata_gates


@dataclass(frozen=True)
class SelectionConfig:
    transfer: str
    alpha: float
    time_width: int
    frequency_width: int
    clamp_factor: int

    def validate(self):
        if self.transfer not in ('B1-0', 'B1-C', 'route'):
            raise ValueError('Unknown transfer choice')
        if isinstance(self.alpha, bool) or not isinstance(self.alpha, (float, int)) or not math.isfinite(self.alpha) or not 0 <= self.alpha <= 1:
            raise ValueError('Finite alpha in [0,1] required')
        for width in (self.time_width, self.frequency_width):
            if isinstance(width, bool) or type(width) is not int or width not in (1, 3, 5, 9):
                raise ValueError('Smoothing width must be one of 1,3,5,9')
        if type(self.clamp_factor) is not int or self.clamp_factor not in (5, 10, 20, 30):
            raise ValueError('Clamp factor must be one of 5,10,20,30')


def smooth_ratio(magnitude_v, magnitude_s, config):
    """Floor denominator, clamp, smooth log magnitude; never smooth phase."""
    config.validate()
    v, s = np.asarray(magnitude_v), np.asarray(magnitude_s)
    if v.shape != s.shape or v.ndim != 2 or not v.size:
        raise ValueError('Matching frequency-by-time matrices required')
    if not np.isfinite(v).all() or not np.isfinite(s).all() or (v < 0).any() or (s < 0).any():
        raise ValueError('Finite nonnegative magnitudes required')
    peak = float(v.max())
    eps = max(LOCK.eps_relative*peak, np.finfo(np.float64).tiny)
    with np.errstate(over='ignore'):
        raw = s / np.maximum(v, eps)
    ratio = np.clip(raw, 1/config.clamp_factor, config.clamp_factor)
    # Preserve exact reduction to fixed B1 when both widths are one.
    if config.time_width != 1 or config.frequency_width != 1:
        log_ratio = np.log(ratio)
        if config.time_width != 1:
            log_ratio = uniform_filter1d(log_ratio, config.time_width, axis=1, mode='reflect')
        if config.frequency_width != 1:
            log_ratio = uniform_filter1d(log_ratio, config.frequency_width, axis=0, mode='reflect')
        ratio = np.exp(log_ratio)
    return ratio, dict(eps=eps, maximum_vae_stft_magnitude=peak,
        zero_vae_channel=peak == 0, fraction_denominator_floored=float(np.mean(v < eps)),
        fraction_ratio_low_clamped=float(np.mean(raw < 1/config.clamp_factor)),
        fraction_ratio_high_clamped=float(np.mean(raw > config.clamp_factor)))


def render(x, v, s, config, *, scope, resolved_route=None, sample_rate=44100,
           step0=None, parity=None):
    if scope not in ('synthetic', 'official_val'):
        raise ValueError('Prospective selection transform is restricted to official val or synthetic data')
    if scope != 'synthetic':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    config.validate()
    if config.transfer == 'route':
        if resolved_route not in ('S', 'B1-0', 'B1-C'):
            raise ValueError('An explicitly fitted/resolved route is required')
        variant = resolved_route
    else:
        if resolved_route is not None:
            raise ValueError('Route supplied for a non-route configuration')
        variant = config.transfer
    x, v, s = validate(x, v, s, sample_rate)
    base = dict(config=asdict(config), scope=scope, resolved_route=variant,
                channels=[], frames=len(x), aligned=False, level_adjusted=False)
    if config.alpha == 0 or variant == 'S':
        return s.copy(), dict(base, exact_sonicmaster_identity=True,
            out_of_range_fraction=float(np.mean(abs(s) > 1)), peak_float=float(abs(s).max()))
    stft_args = dict(n_fft=LOCK.n_fft, hop_length=LOCK.hop_length, win_length=LOCK.win_length,
                     window=LOCK.window, center=LOCK.center, pad_mode=LOCK.pad_mode)
    y = np.empty_like(x)
    for c in range(2):
        xx, vv, ss = [librosa.stft(a[:, c], **stft_args) for a in (x, v, s)]
        ratio, diagnostic = smooth_ratio(np.abs(vv), np.abs(ss), config)
        target = xx * ratio
        if variant == 'B1-C':
            target = target * np.exp(1j*(np.angle(ss) - np.angle(vv)))
        transferred = librosa.istft(target, hop_length=LOCK.hop_length, win_length=LOCK.win_length,
            window=LOCK.window, center=LOCK.center, length=len(x))
        y[:, c] = config.alpha*transferred + (1-config.alpha)*s[:, c]
        base['channels'].append(dict(channel=('left', 'right')[c], **diagnostic))
    if not np.isfinite(y).all():
        raise FloatingPointError('Nonfinite prospective transform output')
    return y, dict(base, exact_sonicmaster_identity=False,
        out_of_range_fraction=float(np.mean(abs(y) > 1)), peak_float=float(abs(y).max()))
