"""Target-free features and song-held-out selection for the prospective gate.

Only development rows may enter selection. A fitted object is not a gate lock;
provenance, complete-cell auditing and a committed receipt remain mandatory.
"""
import hashlib

import numpy as np
from scipy.signal import stft
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

FEATURE_NAMES = ['denoise_lsd_db', 'log_rms', 'spectral_flatness',
                 'spectral_centroid_fraction', 'base_energy_ratio']


def features(mixture, denoised, base, sample_rate=44100):
    x, d, b = [np.asarray(v, dtype=float) for v in (mixture, denoised, base)]
    if x.ndim != 2 or x.shape[0] != 2 or x.shape[-1] < 2048 or any(v.shape != x.shape or not np.isfinite(v).all() for v in (x, d, b)) or sample_rate <= 0:
        raise ValueError('Aligned finite stereo waveforms of at least 2048 samples required')
    f, _, sx = stft(x, fs=sample_rate, window='hann', nperseg=2048, noverlap=1536, boundary=None)
    _, _, sd = stft(d, fs=sample_rate, window='hann', nperseg=2048, noverlap=1536, boundary=None)
    logdiff = 20*np.log10(np.maximum(abs(sx), 1e-4)) - 20*np.log10(np.maximum(abs(sd), 1e-4))
    power = abs(sx)**2
    floor = np.maximum(power, 1e-24)
    return np.array([np.sqrt(np.mean(logdiff**2, axis=-2)).mean(),
                     np.log(max(np.sqrt(np.mean(x*x)), 1e-12)),
                     (np.exp(np.log(floor).mean(axis=-2))/floor.mean(axis=-2)).mean(),
                     ((power * (f/sample_rate)[None, :, None]).sum(axis=-2)/np.maximum(power.sum(axis=-2), 1e-24)).mean(),
                     np.mean(b*b)/max(np.mean(x*x), 1e-12)])


def song_folds(song_ids, folds=5, min_songs_per_fold=5, seed=203):
    if folds < 2 or min_songs_per_fold < 1 or any(not isinstance(s, str) or not s for s in song_ids):
        raise ValueError('Valid songs/folds required')
    songs = sorted(set(song_ids), key=lambda s: (hashlib.sha256(f'{seed}:{s}'.encode()).hexdigest(), s))
    if len(songs) < folds*min_songs_per_fold:
        raise ValueError('Insufficient independent songs for CV')
    mapping = {song: i % folds for i, song in enumerate(songs)}
    return np.array([mapping[s] for s in song_ids])


def _fit(kind, value, x, labels, songs, seeds):
    weights = np.array([1/np.sum(songs == song) for song in songs])
    weights *= len(weights)/weights.sum()
    if len(set(labels)) == 1:
        return [float(labels[0])]
    fitted = []
    for seed in seeds:
        if kind == 'logistic':
            model = Pipeline([('scale', StandardScaler()), ('model', LogisticRegression(C=value, random_state=seed, max_iter=2000))])
            model.fit(x, labels, scale__sample_weight=weights, model__sample_weight=weights)
        else:
            model = DecisionTreeClassifier(max_depth=value, min_samples_leaf=5, random_state=seed)
            model.fit(x, labels, sample_weight=weights)
        fitted.append(model)
    return fitted


def predict(candidate, x):
    kind, value = candidate['kind'], candidate['value']
    if kind == 'base':
        return np.zeros(len(x), dtype=bool)
    if kind == 'rule':
        return x[:, 0] <= (np.inf if value is None else value)
    probability = np.mean([np.full(len(x), m) if isinstance(m, float) else m.predict_proba(x)[:, list(m.classes_).index(1)] for m in candidate['models']], axis=0)
    return probability >= .5


def select_gate(x, deltas, song_ids, splits, config):
    x, deltas, songs = np.asarray(x, dtype=float), np.asarray(deltas, dtype=float), np.asarray(song_ids)
    if x.shape != (len(songs), len(FEATURE_NAMES)) or deltas.shape != (len(songs),) or not np.isfinite(x).all() or not np.isfinite(deltas).all():
        raise ValueError('Finite features and deltas required')
    if len(splits) != len(songs) or not set(splits) <= {'train', 'validation'}:
        raise ValueError('Gate selection forbids test rows')
    if config['gate_features'] != FEATURE_NAMES:
        raise ValueError('Feature schema differs from protocol')
    assignment = song_folds(song_ids, config['cv_folds'], config['min_songs_per_fold'])
    unique = sorted(set(songs))
    song_mean = lambda values: np.array([values[songs == song].mean() for song in unique])
    always_harm = int((song_mean(deltas) < config['severe_harm_db']).sum())
    candidates = [('base', None)] + [('rule', t) for t in config['gate_thresholds_db']]
    candidates += [('logistic', c) for c in config['logistic_C']] + [('tree', d) for d in config['tree_max_depth']]
    diagnostics, winner, best = [], {'kind': 'base', 'value': None}, 0.
    for kind, value in candidates:
        oof = np.zeros(len(x), dtype=bool)
        for fold in range(config['cv_folds']):
            train, held = assignment != fold, assignment == fold
            candidate = {'kind': kind, 'value': value}
            if kind in ['logistic', 'tree']:
                candidate['models'] = _fit(kind, value, x[train], deltas[train] > 0, songs[train], config['seeds'])
            oof[held] = predict(candidate, x[held])
        means = song_mean(deltas * oof)
        score, harm = float(means.mean()), int((means < config['severe_harm_db']).sum())
        feasible = score > 0 and harm <= always_harm
        diagnostics.append({'kind': kind, 'value': value, 'held_out_song_mean_delta_db': score,
                            'severe_harm_songs': harm, 'eligible': feasible,
                            'oof_selected_always': oof.tolist(), 'song_deltas': dict(zip(unique, means.tolist()))})
        if feasible and score > best + 1e-12:
            winner, best = {'kind': kind, 'value': value}, score
    if winner['kind'] in ['logistic', 'tree']:
        winner['models'] = _fit(winner['kind'], winner['value'], x, deltas > 0, songs, config['seeds'])
    return {'winner': winner, 'candidates': diagnostics, 'fold_assignment': assignment.tolist(),
            'training_songs': unique, 'feature_names': FEATURE_NAMES,
            'selection_score_db': best, 'status': 'development_fit_not_a_committed_gate_lock'}
