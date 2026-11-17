"""Locked V0 diagnostic decision and source bootstrap; execute only on Kaggle."""
import math

ARMS = ('identity', 'separation_only', 'codec_only', 'codec_after_resum',
        'split_native', 'split_residual')
BRANCHES = ('C', 'X')
SPACES = ('mix', 'vocal')
PRIMARY = ('pq', 'visqol')
SR = 44100
N = 1320960
SEED = 20261117
DRAWS = 10000


def source_interval(values, source_ids):
    """One paired delta per distinct source; shared seed means shared resamples."""
    import numpy as np
    if len(source_ids) != len(set(source_ids)) or len(source_ids) < 2:
        raise ValueError('Source identities must be distinct, with at least two sources')
    values = np.asarray(values, dtype=np.float64)
    if values.shape != (len(source_ids),) or not np.isfinite(values).all():
        raise ValueError('Exactly one finite delta per source is required')
    draws = np.random.default_rng(SEED).integers(len(values), size=(DRAWS, len(values)))
    means = values[draws].mean(axis=1)
    return dict(mean=float(values.mean()), ci95=np.quantile(means, [.025, .975]).tolist(),
                n_sources=len(source_ids), unit='source', seed=SEED, draws=DRAWS)


def index_rows(rows):
    """Reject repeated measurements rather than counting windows as new sources."""
    indexed = {}
    for row in rows:
        key = tuple(row[k] for k in ('source_id', 'branch', 'space', 'aligned', 'region', 'arm'))
        if key in indexed:
            raise ValueError('Duplicate source/branch/space/alignment/region/arm')
        if row['branch'] not in BRANCHES or row['space'] not in SPACES or row['arm'] not in ARMS:
            raise ValueError('Unexpected experimental cell')
        indexed[key] = row
    return indexed


def paired_delta(indexed, source_ids, branch, space, aligned, region, arm, metric,
                 baseline='codec_only'):
    delta = []
    for sid in source_ids:
        a = indexed.get((sid, branch, space, aligned, region, arm), {}).get(metric)
        b = indexed.get((sid, branch, space, aligned, region, baseline), {}).get(metric)
        if a is None or b is None or not math.isfinite(a) or not math.isfinite(b):
            return None
        delta.append(a - b)
    return delta


def diagnostic_gate(means, *, complete):
    """means[branch][space][metric] is raw/whole split_residual minus codec_only."""
    result = dict(next_action='INCONCLUSIVE_TECHNICAL', candidate='split_residual',
                  baseline='codec_only', alignment='raw', region='whole',
                  is_win=False, gates={})
    if complete is not True:
        return dict(result, reason='Incomplete sources, arms, support, hashes or primary data')
    try:
        values = [means[b][s][m] for b in BRANCHES for s in SPACES for m in PRIMARY]
        valid = all(isinstance(v, (float, int)) and not isinstance(v, bool) and math.isfinite(v)
                    for v in values)
    except (KeyError, TypeError):
        valid = False
    if not valid:
        return dict(result, reason='Missing or nonfinite primary delta')
    clean = means['C']['vocal']
    degraded = means['X']['vocal']
    gates = dict(
        clean_vocal_headroom=clean['visqol'] >= .05 or clean['pq'] >= .10,
        degraded_vocal_positive=degraded['visqol'] > 0 or degraded['pq'] > 0,
        degraded_vocal_no_excess_loss=degraded['visqol'] >= -.02 and degraded['pq'] >= -.05,
        clean_mix_no_excess_loss=means['C']['mix']['visqol'] >= -.02 and means['C']['mix']['pq'] >= -.05,
        degraded_mix_no_excess_loss=means['X']['mix']['visqol'] >= -.02 and means['X']['mix']['pq'] >= -.05)
    return dict(result, gates=gates, means=means,
                next_action='GO_TO_FRESH_PILOT' if all(gates.values()) else 'KILL_V0_TESTED_ROUTE',
                reason='Preregistered point screen; source CI reported separately; never a WIN')
