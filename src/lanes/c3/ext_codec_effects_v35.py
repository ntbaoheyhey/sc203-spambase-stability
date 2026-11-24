"""Scalar C1-161 tables for the locked 40-excerpt panel. Run on Kaggle."""
import csv
import json
import math
from pathlib import Path

FRAMES = 1320960
RATE = 44100
THRESHOLD = 1e-10
DRAWS = 10000
SEED = 20261120


def write_json(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, allow_nan=False, indent=2) + '\n')
    tmp.replace(path)


def write_table(path, rows):
    tmp = path.with_suffix('.tmp')
    with tmp.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def source_root(input_root, ref):
    slug = ref.split('/')[1]
    matches = [p.parent for p in input_root.rglob('ext_codec/result.json') if slug in p.parts]
    if len(matches) != 1:
        raise ValueError('Expected one private C1-161 source for ' + ref)
    return matches[0]


def distance_rows(spec, measured, failures):
    rows = []
    for source in spec['rows']:
        sid = source['source_id']
        energy = spec['energies'][sid]
        for model in spec['pin']['models']:
            record = measured.get((sid, model))
            before, after, movement = (record[k] if record else None for k in
                                       ('d_clean_original', 'd_codec_original', 'd_codec_clean'))
            paired = before is not None and after is not None
            reasons = []
            if energy < THRESHOLD:
                reasons.append('V_BELOW_THRESHOLD')
            if record is None:
                reasons.append(failures.get((sid, model), 'UNMEASURED'))
            elif not paired:
                reasons.append('V29_DISTANCE_UNDEFINED')
            row = {k: source[k] for k in ('source_id', 'credited_artist', 'track', 'upstream_stem_note')}
            row.update(model=model, mean_v_squared=energy, active=energy >= THRESHOLD, measured=record is not None,
                       d_clean_original=before, d_codec_original=after,
                       delta_after_minus_before=(after - before) if paired else None,
                       d_codec_clean=movement, eligible=paired and energy >= THRESHOLD, reason=' | '.join(reasons))
            rows.append(row)
    return rows


def bootstrap(values):
    import numpy as np
    values = np.asarray(values, dtype=np.float64)
    if not len(values):
        return None, None, None
    if not np.isfinite(values).all():
        raise ValueError('Nonfinite paired difference')
    index = np.random.default_rng(SEED).integers(len(values), size=(DRAWS, len(values)))
    low, high = np.quantile(values[index].mean(axis=1), (0.025, 0.975))
    return float(values.mean()), float(low), float(high)


def effect_rows(rows, models):
    from collections import defaultdict
    result = []
    for model in models:
        panel = sorted((r for r in rows if r['model'] == model), key=lambda r: r['source_id'])
        paired = [r for r in panel if r['eligible']]
        by_artist = defaultdict(list)
        for r in paired:
            by_artist[r['credited_artist']].append(r['delta_after_minus_before'])
        songs = [r['delta_after_minus_before'] for r in paired]
        artists = [math.fsum(by_artist[a]) / len(by_artist[a]) for a in sorted(by_artist)]
        song_effect = bootstrap(songs)
        for weighting, (mean, lower, upper) in [('song', song_effect), ('artist', bootstrap(artists))]:
            result.append(dict(model=model, weighting=weighting, n_requested=len(panel),
                               n_measured=sum(r['measured'] for r in panel), n_active=sum(r['active'] for r in panel),
                               n_paired_songs=len(songs), n_paired_artists=len(artists), mean_delta=mean,
                               ci95_low=lower, ci95_high=upper,
                               difference_from_song_mean=(mean - song_effect[0]) if songs else None,
                               draws=DRAWS, seed=SEED))
    return result
