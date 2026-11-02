"""Research statistics and fail-closed provenance checks, independent of models."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import rankdata, wilcoxon


def holm(pvalues):
    values = np.asarray(pvalues, dtype=float)
    if values.ndim != 1 or not np.isfinite(values).all() or np.any((values < 0) | (values > 1)):
        raise ValueError('Expected finite probabilities')
    order = np.argsort(values, kind='stable')
    adjusted = np.empty(len(values))
    adjusted[order] = np.minimum(1, np.maximum.accumulate(values[order] * (len(values) - np.arange(len(values)))))
    return adjusted.tolist()


def paired_summary(differences, groups, seed=203, repeats=10000):
    """Equal-song estimand: average within a group, then resample entire groups.

    Callers must verify song identities; this function cannot infer identity.
    Proxy IDs are allowed for explicitly labelled exploratory diagnostics only.
    """
    delta = np.asarray(differences, dtype=float)
    if delta.ndim != 1 or len(delta) != len(groups) or not len(delta) or not np.isfinite(delta).all():
        raise ValueError('Nonempty finite paired differences and matching groups required')
    if repeats < 1 or any(not isinstance(g, str) or not g for g in groups):
        raise ValueError('Positive repeats and nonempty string groups required')
    keys = sorted(set(groups))
    values = np.array([delta[np.array(groups) == key].mean() for key in keys])
    rng = np.random.default_rng(seed)
    boots = values[rng.integers(len(values), size=(repeats, len(values)))].mean(axis=1)
    nonzero = values[values != 0]
    ranks = rankdata(abs(nonzero))
    rank_effect = float(np.sum(ranks * np.sign(nonzero)) / ranks.sum()) if len(ranks) else 0.0
    p = float(wilcoxon(values, zero_method='wilcox', alternative='two-sided', method='auto').pvalue) if len(nonzero) else 1.0
    sd = float(values.std(ddof=1)) if len(values) > 1 else 0.0
    loo = [(values.sum() - value) / (len(values) - 1) for value in values] if len(values) > 1 else []
    low, high = np.quantile(boots, [.025, .975])
    return {
        'n_clips': len(delta), 'n_groups': len(values), 'mean_delta_db': float(values.mean()),
        'clip_mean_delta_db': float(delta.mean()), 'median_delta_db': float(np.median(values)),
        'ci_low_db': float(low), 'ci_high_db': float(high), 'wilcoxon_p': p,
        'rank_biserial': rank_effect, 'paired_dz': float(values.mean() / sd) if sd > 0 else None,
        'positive_clips': int((delta > 0).sum()), 'negative_clips': int((delta < 0).sum()),
        'failures_below_minus_3_db': int((delta < -3).sum()), 'minimum_delta_db': float(delta.min()),
        'maximum_delta_db': float(delta.max()), 'seed': seed, 'repeats': repeats,
        'leave_one_group_out_min_db': float(min(loo)) if loo else None,
        'leave_one_group_out_max_db': float(max(loo)) if loo else None,
        'ci_contains_zero': bool(low <= 0 <= high),
    }


def validate_song_split(validation, test, min_clips=30, min_songs=15):
    """Reject unknown identities, duplicate clips, overlap and insufficient strata."""
    for name, rows in [('validation', validation), ('test', test)]:
        if not rows:
            raise ValueError(f'{name}: empty manifest')
        ids = set()
        for row in rows:
            if row.get('split') != name:
                raise ValueError('Incorrect split label')
            if not row.get('song_id') or row.get('song_id_verified') is not True or not row.get('song_id_source'):
                raise ValueError('Verified song identity and source required; file hashes are not song IDs')
            key = (row['clip_id'], row['stem'], row['condition'])
            if key in ids:
                raise ValueError('Duplicate clip within condition')
            ids.add(key)
            for field in ['mixture', 'target']:
                path = Path(row[field])
                if path.is_absolute() or '..' in path.parts:
                    raise ValueError('Project-relative paths required')
            for field in ['mixture_sha256', 'target_sha256']:
                value = row.get(field, '')
                if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
                    raise ValueError('SHA256 required')
        for stem, condition in {(r['stem'], r['condition']) for r in rows}:
            subset = [r for r in rows if (r['stem'], r['condition']) == (stem, condition)]
            if len(subset) < min_clips or len({r['song_id'] for r in subset}) < min_songs:
                raise ValueError('Insufficient independent clips or songs')
    if {r['song_id'] for r in validation} & {r['song_id'] for r in test}:
        raise ValueError('Song overlap between validation and test')
    for field in ['mixture_sha256', 'target_sha256']:
        if {r[field] for r in validation} & {r[field] for r in test}:
            raise ValueError('Audio overlap between validation and test')
    return {'verified': True, 'validation_songs': len({r['song_id'] for r in validation}),
            'test_songs': len({r['song_id'] for r in test})}


def claim_test_run(receipt, config, commit, manifest_hash):
    """Exclusive receipt BEFORE inference; never overwrite or silently retry test.

    This is a mechanism, not evidence that a confirmatory run has occurred.
    The caller must separately verify committed config and preregistration ancestry.
    """
    if len(commit) != 40 or len(manifest_hash) != 64:
        raise ValueError('Full commit and manifest hash required')
    encoded = json.dumps(config, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    record = {'config_sha256': hashlib.sha256(encoded).hexdigest(), 'commit': commit,
              'manifest_sha256': manifest_hash, 'state': 'claimed_before_inference'}
    receipt = Path(receipt)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    with receipt.open('x') as stream:
        json.dump(record, stream, indent=2)
    return record


def audit_stems(stems, sample_rates, expected_length, expected_sr=44100, silence_dbfs=-80.0):
    """QA flags do not establish source fidelity without ground truth."""
    diagnostics = []
    for name, waveform in stems.items():
        data = np.asarray(waveform, dtype=float)
        finite = bool(np.isfinite(data).all())
        rms = float(np.sqrt(np.mean(data**2))) if data.size and finite else 0.0
        level = float(20 * np.log10(max(rms, 1e-15)))
        diagnostics.append({'stem': name, 'samples': data.shape[-1], 'sr': sample_rates[name],
            'rms_dbfs': level, 'peak': float(np.max(abs(data))) if data.size and finite else None,
            'finite': finite, 'length_ok': data.shape[-1] == expected_length,
            'sr_ok': sample_rates[name] == expected_sr, 'non_silent': finite and level > silence_dbfs})
    pairs = []
    names = sorted(stems)
    for i, a in enumerate(names):
        for b in names[i+1:]:
            x, y = np.ravel(stems[a]), np.ravel(stems[b])
            comparable = len(x) == len(y) and len(x) > 1 and np.isfinite(x).all() and np.isfinite(y).all()
            corr = float(np.corrcoef(x, y)[0, 1]) if comparable and x.std() > 0 and y.std() > 0 else None
            pairs.append({'stem_a': a, 'stem_b': b, 'correlation': corr,
                          'duplicate_flag': corr is not None and abs(corr) > .98})
    return {'stems': diagnostics, 'pairs': pairs, 'silence_threshold_dbfs': silence_dbfs,
            'pass': len(stems) == 8 and all(r['finite'] and r['length_ok'] and r['sr_ok'] and r['non_silent'] for r in diagnostics)
            and not any(r['duplicate_flag'] for r in pairs)}
