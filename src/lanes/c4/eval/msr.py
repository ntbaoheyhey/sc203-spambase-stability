"""Source-pinned MSR metrics with explicit input and missingness policies."""
import ast
from functools import lru_cache
import hashlib
import math
from pathlib import Path

MSRKIT_COMMIT = '70b715d9f543993d458a6f5fa1600c8b9b2b1c35'
SOURCE_SHA256 = 'f4df618294a500a9331e8e6b3e14db03ae9d0a705e417b606cec786fb683f348'
RESAMPLE = dict(lowpass_filter_width=6, rolloff=0.99, resampling_method='sinc_interp_hann')


def kaggle_only():
    if not (Path('/')/'kaggle/input').is_dir():
        raise RuntimeError('Metric execution is permitted only on Kaggle')


@lru_cache(maxsize=1)
def official_functions():
    kaggle_only()
    import torch
    import torchaudio
    import numpy as np
    from scipy.linalg import sqrtm
    path = Path(__file__).parent/'vendor/msrkit/calculate_metrics.py'
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256
    tree = ast.parse(raw)
    names = {'multi_mel_snr', 'calculate_frechet_distance'}
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes} == names
    # Execute the original function bodies unchanged; omit the CLI's silent skips
    # and unrelated CLAP model imports. The complete licensed source is retained.
    env = dict(torch=torch, torchaudio=torchaudio, np=np, sqrtm=sqrtm)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)
    return {n: env[n] for n in names}


def at_48khz(audio, sample_rate):
    kaggle_only()
    import torch
    import torchaudio
    if not isinstance(sample_rate, int) or isinstance(sample_rate, bool) or sample_rate <= 0:
        raise ValueError('Positive integer sample rate required')
    x = torch.as_tensor(audio, dtype=torch.float32, device='cpu')
    if x.ndim != 2 or x.shape[0] not in (1, 2) or x.shape[1] <= 2048:
        raise ValueError('Require mono/stereo channel-first audio longer than2048 samples')
    if not torch.isfinite(x).all():
        raise ValueError('Nonfinite waveform')
    if sample_rate != 48000:
        x = torchaudio.functional.resample(x, sample_rate, 48000, **RESAMPLE)
    if x.shape[1] <= 2048:
        raise ValueError('Resampled support too short')
    return x.contiguous()


def multi_mel_snr(reference, candidate, sample_rate):
    kaggle_only()
    import torch
    reference, candidate = torch.as_tensor(reference), torch.as_tensor(candidate)
    if reference.shape != candidate.shape:
        raise ValueError('Original paired support must match before resampling')
    ref, pred = at_48khz(reference, sample_rate), at_48khz(candidate, sample_rate)
    if ref.shape != pred.shape:
        raise ValueError('Paired channel count and support must match; no implicit trim')
    values = []
    for channel in range(ref.shape[0]):
        if ref[channel].square().sum().item() == 0:
            return dict(metric='msrkit_mmsnr_48k', status='UNDEFINED_SILENT_REFERENCE',
                        value=None, channel=channel)
        value = official_functions()['multi_mel_snr'](ref[channel], pred[channel], sr=48000)
        if not math.isfinite(value):
            raise ValueError('Nonfinite MMSNR; preserve failure instead of dropping row')
        values.append(value)
    return dict(metric='msrkit_mmsnr_48k', status='VALID', value=sum(values)/len(values),
                channels=values, input_sample_rate=sample_rate, metric_sample_rate=48000,
                frames=ref.shape[-1], source_sha256=SOURCE_SHA256,
                resample=RESAMPLE if sample_rate != 48000 else None,
                gain_policy='Original MSRKit per-channel scale-invariant normalization')


def frechet_from_embeddings(reference, candidate, *, source_count, embedding_id):
    kaggle_only()
    import numpy as np
    if embedding_id != 'msrkit_transformers_clap_htsat_unfused_stereo_channels':
        raise ValueError('Embedding identity must not be mixed with C1 CLAP')
    x, y = np.asarray(reference), np.asarray(candidate)
    if x.ndim != 2 or y.ndim != 2 or x.shape[1] != y.shape[1]:
        raise ValueError('Two matching embedding matrices required')
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Nonfinite embedding')
    if source_count < 2 or min(len(x), len(y)) < 2:
        return dict(metric='msrkit_fad_clap', status='INSUFFICIENT_COHORT', value=None)
    value = official_functions()['calculate_frechet_distance'](x, y)
    if value is None or not np.isfinite(value):
        raise ValueError('Official FAD covariance calculation failed')
    return dict(metric='msrkit_fad_clap', status='VALID', value=float(value),
                source_count=source_count, embedding_rows=[len(x), len(y)],
                dimension=x.shape[1], embedding_id=embedding_id,
                small_sample_warning=min(len(x),len(y)) <= x.shape[1],
                cohort_parity='NOT_VALIDATED', source_sha256=SOURCE_SHA256)
