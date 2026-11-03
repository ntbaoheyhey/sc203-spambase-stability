"""V3 audio path: offline checkpoint adapters, fixed WPE, no pilot runner."""
import time

import numpy as np
import soundfile as sf

from .common import digest
from .degradation import conditions, degrade
from .gate import features
from .metrics import metrics
from .models import ModelStore
from .study_locks import local, require
from .study_selection import apply_gate
from .runlog import resolve_config, STUDY_AUDIO_OVERRIDES


def wpe(x, audio_config=None):
    cfg = resolve_config({'audio': audio_config or {}})['audio']
    from nara_wpe.utils import stft, istft
    from nara_wpe.wpe import wpe as nara_wpe
    # nara layout: channels, frames, frequencies -> frequencies, channels, frames.
    spectrum = stft(x, size=cfg['wpe_size'], shift=cfg['wpe_shift'], window=cfg['wpe_window'])
    restored = nara_wpe(spectrum.transpose(2, 0, 1), taps=cfg['wpe_taps'], delay=cfg['wpe_delay'],
                        iterations=cfg['wpe_iterations'], psd_context=cfg['wpe_psd_context'],
                        statistics_mode=cfg['wpe_statistics_mode'])
    y = istft(restored.transpose(1, 2, 0), size=cfg['wpe_size'], shift=cfg['wpe_shift'], window=cfg['wpe_window'])
    require(y.shape[-1] >= x.shape[-1] and np.isfinite(y).all(), 'Invalid WPE reconstruction')
    return np.ascontiguousarray(y[:, :x.shape[-1]], dtype=np.float32)


class Backend:
    def __init__(self, audio_config=None):
        self.audio_config = resolve_config({'audio': STUDY_AUDIO_OVERRIDES | (audio_config or {})})['audio']
        self.store = ModelStore(audio_config=self.audio_config)

    def __call__(self, operation, x, model, stem):
        if operation == 'W':
            return wpe(x, self.audio_config)
        name = 'denoise' if operation == 'D' else (
            f'uformer_{stem}' if model == 'uformer' else {'vocals': 'vox_mss', 'bass': 'bass_mss'}[stem])
        return self.store.run(name, x)


def read_clip(root, row, kind, verified, audio_config=None):
    cfg = resolve_config({'audio': audio_config or {}})['audio']
    path = local(root, row[kind])
    expected = row[kind + '_sha256']
    if row[kind] not in verified:
        require(digest(path) == expected, 'Cohort audio hash mismatch')
        verified[row[kind]] = expected
    require(verified[row[kind]] == expected, 'Conflicting audio hash')
    with sf.SoundFile(path) as audio:
        require(audio.samplerate == cfg['sample_rate'] and audio.channels == cfg['channels'], 'Audio format differs from manifest')
        audio.seek(row['start_sample'])
        x = audio.read(row['samples'], dtype='float32', always_2d=True).T
    require(x.shape == (cfg['channels'], row['samples']) and np.isfinite(x).all(), 'Truncated/nonfinite clip')
    return x


def observations(root, manifest, config, backend, *, test=False, gates=None):
    """Caller must claim receipt before calling this generator with test=True."""
    verified = {}
    cfg = resolve_config({'audio': getattr(backend, 'audio_config', config.get('audio', {}))})['audio']
    for row in manifest:
        if (row['split'] == 'test') != test:
            continue
        mixture = read_clip(root, row, 'mixture', verified, cfg)
        target = read_clip(root, row, 'target', verified, cfg)
        for condition in conditions(config):
            for seed in config['seeds']:
                degraded, provenance = degrade(mixture, cfg['sample_rate'], condition, seed, row['song_id'], row['clip_id'])
                x = degraded.astype(np.float32)
                for model in config['separators']:
                    cache, timings = {(): x}, {}
                    def graph(ops):
                        key = tuple(ops)
                        if key not in cache:
                            previous = graph(ops[:-1])
                            start = time.perf_counter()
                            y = backend(ops[-1], previous, model, row['stem'])
                            require(y.shape == x.shape and np.isfinite(y).all(), 'Invalid graph output')
                            cache[key] = y
                            timings['>'.join(key)] = time.perf_counter() - start
                        return cache[key]
                    names = ['base', 'always'] if test else list(config['graphs'])
                    outputs = {name: graph(config['graphs'][name]) for name in names}
                    feature = features(x, graph(['D']), outputs['base']).tolist()
                    scores = {name: metrics(y, target) for name, y in outputs.items()}
                    selected = None
                    if test:
                        selected = bool(apply_gate(gates[f'{model}/{row["stem"]}']['winner'], [feature])[0])
                        scores['gate'] = scores['always' if selected else 'base'].copy()
                        active = scores['base']['active'] and scores['always']['active']
                        oracle = 'always' if active and scores['always']['si_sdr_db'] > scores['base']['si_sdr_db'] else 'base'
                        scores['oracle'] = scores[oracle].copy()
                    yield {k: row[k] for k in ('song_id', 'clip_id', 'stem', 'split')} | {
                        'model': model, 'condition': condition['id'], 'seed': seed, 'features': feature,
                        'scores': scores, 'selected_always': selected, 'degradation': provenance,
                        'node_seconds': timings, 'node_rtf': {k: v / (x.shape[-1] / cfg['sample_rate']) for k, v in timings.items()},
                        'resolved_audio_config': getattr(backend, 'audio_config', None),
                        'rtf_scope': 'per uncached operation; includes model loading, excludes scoring; WPE on CPU',
                        'missingness': None if scores['base']['active'] else 'inactive_target'}
