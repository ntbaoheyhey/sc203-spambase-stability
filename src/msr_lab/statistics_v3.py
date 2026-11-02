"""Equal-song complete-cell summaries and prospective power calculations.

Inputs must be validated upstream. These functions cannot establish song
identity, holdout independence, or whether a confirmatory receipt is valid.
"""
from collections import defaultdict

import numpy as np
from scipy.stats import wilcoxon

from .research import holm, paired_summary


def complete_song_deltas(rows, clips_by_song, condition_ids, seeds):
    """One model/stem/contrast at a time; log, never hide, incomplete songs."""
    cells = defaultdict(dict)
    expected_conditions, expected_seeds = set(condition_ids), set(seeds)
    if not clips_by_song or not expected_conditions or not expected_seeds:
        raise ValueError('Explicit nonempty design required')
    for row in rows:
        song = row['song_id']
        key = (row['clip_id'], row['condition'], row['seed'])
        if song not in clips_by_song or key[0] not in clips_by_song[song] or key[1] not in expected_conditions or key[2] not in expected_seeds:
            raise ValueError('Observation outside locked design')
        if key in cells[song]:
            raise ValueError('Duplicate observation')
        cells[song][key] = row['delta_db']
    means, exclusions = {}, []
    for song, clips in sorted(clips_by_song.items()):
        if not clips or len(clips) != len(set(clips)):
            raise ValueError('Unique nonempty clips per song required')
        expected = {(clip, condition, seed) for clip in clips for condition in condition_ids for seed in seeds}
        observed = cells[song]
        missing = expected - observed.keys()
        inactive = [key for key, value in observed.items() if value is None or not np.isfinite(value)]
        if missing or inactive:
            exclusions.append({'song_id': song, 'missing_cells': len(missing), 'inactive_or_invalid_cells': len(inactive)})
            continue
        # Balanced design: this equals clip -> condition -> seed means, with
        # equal weights at each level, followed by equal song weighting.
        means[song] = float(np.mean(list(observed.values())))
    return means, exclusions


def family_summary(endpoints, expected_keys, repeats=10000, seed=203):
    """Never shrink the Holm family because a missing endpoint looks unhelpful.

    Each endpoint contains {song_deltas: {verified_song_id: delta}, null_db}.
    The usual mean CI is reported alongside the rank test of shifted deltas.
    """
    if set(endpoints) != set(expected_keys) or len(expected_keys) != 16:
        raise ValueError('All 16 preregistered endpoints required')
    results = []
    for key in expected_keys:
        endpoint = endpoints[key]
        songs = endpoint['song_deltas']
        if len(songs) < 2:
            raise ValueError('At least two independent songs per endpoint required')
        values = np.array(list(songs.values()), dtype=float)
        null = endpoint['null_db']
        if null not in [0, .5]:
            raise ValueError('Unregistered null')
        summary = paired_summary(values, list(songs), seed, repeats)
        shifted = values - null
        p = float(wilcoxon(shifted, zero_method='wilcox', alternative='two-sided', method='auto').pvalue) if np.any(shifted != 0) else 1.
        summary.update(endpoint=key, null_db=null, primary_p=p,
                       positive_song_fraction=float(np.mean(values > 0)),
                       negative_song_fraction=float(np.mean(values < 0)),
                       zero_song_fraction=float(np.mean(values == 0)),
                       severe_harm_song_fraction=float(np.mean(values < -3)))
        results.append(summary)
    for row, adjusted in zip(results, holm([r['primary_p'] for r in results])):
        row['p_holm'] = adjusted
        row['positive_claim_supported'] = row['ci_low_db'] > row['null_db'] and adjusted < .05
        row['negative_claim_supported'] = row['ci_high_db'] < 0 and row['null_db'] == 0 and adjusted < .05
    return results


def wilson_lower(successes, trials):
    if not 0 <= successes <= trials or trials < 1:
        raise ValueError('Valid binomial counts required')
    z = 1.959963984540054
    p = successes / trials
    return float((p + z*z/(2*trials) - z*np.sqrt(p*(1-p)/trials + z*z/(4*trials*trials))) / (1+z*z/trials))


def power_curve(validation_deltas, n_grid, seed=203, repeats=10000, null_db=0., batch=100):
    """Power at 0.5 dB above null, with conservative .05/16 rejection.

    Caller must supply held-out-song validation deltas, never pilot test scores.
    A curve alone does not establish N_power: all endpoints/seeds are required.
    """
    values = np.asarray(validation_deltas, dtype=float)
    if values.ndim != 1 or len(values) < 5 or not np.isfinite(values).all():
        raise ValueError('At least five finite validation-song deltas required')
    if repeats < 1 or batch < 1 or not n_grid or any(n < 2 or int(n) != n for n in n_grid) or null_db not in [0, .5]:
        raise ValueError('Invalid prospective power settings')
    centered = values - values.mean()
    output = []
    for n in n_grid:
        rng = np.random.default_rng(np.random.SeedSequence([seed, int(n)]))
        successes = 0
        for start in range(0, repeats, batch):
            sample = rng.choice(centered, size=(min(batch, repeats-start), int(n))) + null_db + .5
            shifted = sample - null_db
            nonzero = np.any(shifted != 0, axis=1)
            p = np.ones(len(sample))
            if nonzero.any():
                p[nonzero] = wilcoxon(shifted[nonzero], axis=1, zero_method='wilcox', alternative='two-sided', method='auto').pvalue
            successes += int(np.sum((p < .05/16) & (sample.mean(axis=1) > null_db)))
        output.append({'n_songs': n, 'seed': seed, 'null_db': null_db, 'alternative_db': null_db+.5,
                       'repeats': repeats, 'successes': successes, 'estimated_power': successes/repeats,
                       'wilson_lower_95': wilson_lower(successes, repeats)})
    return output
