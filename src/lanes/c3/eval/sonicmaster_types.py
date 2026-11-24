"""Run source-pinned SonicMaster attribute metrics without its batch CLI skips."""
import ast
from functools import lru_cache
import hashlib
import math
from pathlib import Path

SOURCE = Path('src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')
SOURCE_SHA256 = 'c4169ce758915dd99847fa62eabb4cdcac7caff309d4d91d228f7c2b72e0a456'
GROUPS = {
    'EQ': ['xband','mic','bright','dark','airy','boom','clarity','mud','warm','vocal'],
    'Dynamics': ['comp','punch'], 'Reverb': ['small','big','mix','real'],
    'Amplitude': ['clip','volume'], 'Stereo': ['stereo'],
}
TYPES = tuple(kind for values in GROUPS.values() for kind in values)
FUNCTIONS = {'modulation_spectrum_distance','rms_energy','spectral_flatness',
             'stereo_energy_ratio','estimate_rt60','dynamic_range_std','transient_strength',
             'multiband_spectral_profile','spectral_balance_metrics','band_energy_ratio',
             'compute_improvement','evaluate_sample'}


def kaggle_only():
    assert (Path('/') / 'kaggle/input').is_dir(), 'Scientific metrics run only on Kaggle'


@lru_cache(maxsize=1)
def official_functions():
    kaggle_only()
    import librosa
    import numpy as np
    from scipy.signal import stft
    from scipy.spatial.distance import cosine, euclidean
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256
    tree = ast.parse(raw)
    nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS]
    assert {node.name for node in nodes} == FUNCTIONS
    env = dict(np=np, librosa=librosa, stft=stft, cosine=cosine, euclidean=euclidean,
               SR=44100, fs=44100, sr=44100)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(SOURCE), 'exec'), env)
    return {name: env[name] for name in FUNCTIONS}


def paired_stereo(*waves, sample_rate):
    kaggle_only()
    import numpy as np
    assert sample_rate == 44100, 'No implicit resampling in attribute evaluator'
    arrays = [np.asarray(wave) for wave in waves]
    assert arrays and all(a.shape == arrays[0].shape for a in arrays), 'Common support required'
    assert arrays[0].ndim == 2 and arrays[0].shape[1] == 2 and len(arrays[0]) > 2048
    assert all(a.dtype in (np.float32, np.float64) and np.isfinite(a).all() for a in arrays)
    return arrays


def evaluate(clean, degraded, candidate, degradation_types, *, sample_rate=44100):
    import numpy as np
    clean, degraded, candidate = paired_stereo(clean, degraded, candidate, sample_rate=sample_rate)
    assert degradation_types and len(set(degradation_types)) == len(degradation_types)
    assert set(degradation_types) <= set(TYPES)
    mono = [np.mean(a, axis=1) for a in (clean, degraded, candidate)]
    rows = {}
    for kind in degradation_types:
        if kind != 'stereo' and any(not np.any(a) for a in mono):
            rows[kind] = dict(status='UNDEFINED_SILENT_MONO', values=None, undefined_fields=[])
            continue
        try:
            raw = official_functions()['evaluate_sample'](*mono, [kind], clean, degraded, candidate)[kind]
        except (ValueError, IndexError, FloatingPointError) as error:
            rows[kind] = dict(status='OFFICIAL_FUNCTION_FAILED', error_type=type(error).__name__, values=None)
            continue
        values, undefined = {}, []
        for key, value in raw.items():
            if isinstance(value, np.generic):
                value = value.item()
            if value is None or isinstance(value, float) and not math.isfinite(value):
                undefined.append(key)
                value = None
            values[key] = value
        rows[kind] = dict(status='PARTIALLY_UNDEFINED' if undefined else 'VALID',
                          values=values, undefined_fields=undefined)
    return dict(metric='sonicmaster_attribute_v3', source_sha256=SOURCE_SHA256,
                sample_rate=sample_rate, frames=len(clean), mono_policy='author_arithmetic_stereo_mean',
                stereo_policy='retain_original_two_channels', metrics=rows,
                interpretation='Attribute proxies; music RT60 is not a measured room impulse response')
