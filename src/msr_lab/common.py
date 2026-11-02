from pathlib import Path
from math import gcd
import hashlib
import json
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]  # src layout; run from an editable checkout
SR = 44100
STEMS = {
    'vocals': ('Vocals', ['vox_mss']),
    'guitars': ('Guitars', ['gtr_mss']),
    'keyboards': ('Keyboards', ['key_mss']),
    'bass': ('Bass', ['bass_mss']),
    'synthesizers': ('Synthesizers', ['syn_mss', 'syn_mss1']),
    'drums': ('Drums', ['drums_mss', 'drums_mss1']),
    'percussion': ('Percussions', ['perc_mss', 'perc_mss1']),
    'orchestra': ('Orchestral Elements', ['orch_mss', 'orch_mss1']),
}
UFORMER = {'vocals': 'vocals', 'guitars': 'guitars', 'keyboards': 'keyboards',
           'bass': 'bass', 'synthesizers': 'synth', 'orchestra': 'orchestra'}

def digest(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(2**20), b''): h.update(b)
    return h.hexdigest()

def write_json(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n')

def read_jsonl(path):
    return [json.loads(s) for s in Path(path).read_text().splitlines() if s.strip()]

def write_jsonl(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n' for r in rows))

def load_audio(path, sr=SR):
    x, orig = sf.read(path, dtype='float32', always_2d=True)
    if len(x) == 0 or not np.isfinite(x).all(): raise ValueError(f'Invalid audio: {path}')
    if x.shape[1] == 1: x = np.repeat(x, 2, axis=1)
    if x.shape[1] != 2: raise ValueError('Only mono or stereo audio is supported')
    if orig != sr:
        g = gcd(orig, sr)
        x = resample_poly(x, sr//g, orig//g, axis=0)
    return np.ascontiguousarray(x.T, dtype=np.float32)

def save_audio(path, x, sr=SR):
    if not np.isfinite(x).all(): raise ValueError('Non-finite output')
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    # Float WAV avoids silent clipping and per-file normalization of estimates.
    sf.write(path, x.T, sr, subtype='FLOAT')

def match_length(x, length):
    return np.pad(x[..., :length], [(0,0)]*(x.ndim-1)+[(0,max(0,length-x.shape[-1]))])

def paired_audio(mixture,target,max_tail_seconds=.01):
    """Audit found codec tails of 256/48000 s. Crop common prefix, never shift time."""
    mix=load_audio(mixture);ref=load_audio(target)
    difference=abs(mix.shape[-1]-ref.shape[-1])
    if difference>round(max_tail_seconds*SR):
        raise ValueError(f'Pair length mismatch exceeds declared 10 ms tail tolerance: {difference} samples')
    n=min(mix.shape[-1],ref.shape[-1])
    info=dict(trimmed_mixture_samples=mix.shape[-1]-n,trimmed_target_samples=ref.shape[-1]-n,
              length_policy='common_prefix_max_10ms_no_time_shift')
    return mix[:,:n],ref[:,:n],info
