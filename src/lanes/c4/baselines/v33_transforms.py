"""Fixed v33 waveform baselines; no metric access or per-example selection."""
import numpy as np

ALPHA_TENTHS = tuple(range(11))
M1_CONFIG = dict(steps=40, loudness_weight=0.1, envelope_weight=0.1)


def wave(value):
    value = np.asarray(value)
    if value.ndim != 2 or value.shape[1] != 2 or not len(value):
        raise ValueError("Expected nonempty frames-by-stereo waveform")
    if value.dtype not in (np.dtype("float32"), np.dtype("float64")):
        raise ValueError("Waveform must already be floating point")
    if not np.isfinite(value).all():
        raise ValueError("Nonfinite waveform")
    return value


def paired(*values):
    arrays = tuple(wave(value) for value in values)
    if len({value.shape for value in arrays}) != 1:
        raise ValueError("Support mismatch; do not pad or silently trim")
    return arrays


def blend(x, s, alpha_tenths):
    x, s = paired(x, s)
    if type(alpha_tenths) is not int or alpha_tenths not in ALPHA_TENTHS:
        raise ValueError("Use only the eleven predeclared alpha values")
    return mix_samples(x, s, alpha_tenths / 10.0)


def mix_samples(x, s, alpha):
    """Mix an already validated pair at its original gain."""
    if alpha == 0:
        return s.astype(np.float32, copy=True)
    if alpha == 1:
        return x.astype(np.float32, copy=True)
    result = ((1.0-alpha)*s.astype(np.float64, copy=False) + alpha*x.astype(np.float64, copy=False)).astype(np.float32)
    return wave(result)


def residual(mixture, vocal):
    mixture, vocal = paired(mixture, vocal)
    return wave((mixture.astype(np.float64)-vocal.astype(np.float64)).astype(np.float32))


def compose_d3(s, vocal_s, restored_vocal_x, restored_accompaniment_x):
    s, vocal_s, rv, ra = paired(s, vocal_s, restored_vocal_x, restored_accompaniment_x)
    # Subtract the vocal of S, not the vocal of X. No per-stem rescaling.
    sep_sm = wave((rv.astype(np.float64)+ra.astype(np.float64)).astype(np.float32))
    sep_sm_v = wave((s.astype(np.float64)-vocal_s.astype(np.float64)+rv.astype(np.float64)).astype(np.float32))
    return {"SEP_SM": sep_sm, "SEP_SM_V": sep_sm_v}


def m1(x, v, s, labels):
    x, v, s = paired(x, v, s)
    from src.lanes.c4.baselines.vendor.sc203.m1 import fit_apply
    result, record = fit_apply(x, v, s, labels, **M1_CONFIG)
    wave(result)
    record["fixed_config"] = dict(M1_CONFIG, learning_rate=0.05)
    return result.astype(np.float32), record
