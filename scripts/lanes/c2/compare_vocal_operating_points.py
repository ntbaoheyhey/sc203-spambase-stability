"""Pair real vocal distances and whole-mix PQ across E3 strengths and practical DFT0."""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from blend_extension_matched_pq import C2_OUTPUT, ROOT, STRENGTHS


MODELS = ('htdemucs', 'scnet_small', 'melband_kj')
E3 = tuple(f'IAD_SONIC_w{w:04d}' for w in STRENGTHS)
ARMS = ('S', *E3, 'DFT0_SONIC')
REQUEST = C2_OUTPUT / 'requests/v34_e3_iad_devfit32_full.json'


def measured_distances(distance_inputs, sources):
    records = {}
    for path, selected_arms in distance_inputs:
        with path.open() as stream:
            for line in stream:
                r = json.loads(line)
                if r['source_id'] not in sources or r['arm'] not in selected_arms or r['model'] not in MODELS:
                    continue
                if r['distance'] is None or (r['arm'] == 'S' and r.get('floor') is None):
                    continue
                key = r['source_id'], r['row_id'], r['model'], r['arm']
                floor = r.get('floor') if r['arm'] == 'S' else None
                value = r['distance'], floor, r['clean_sha'], r['recipe']
                if key in records and value != records[key]:
                    raise ValueError(f'Conflicting measured vocal distances for {key}')
                records[key] = value
    return records


def source_mean_distances(records, sid, keys, arms):
    if any((sid, key, model, arm) not in records for key in keys for model in MODELS for arm in arms):
        return None
    by_model = []
    for model in MODELS:
        variants = []
        for key in sorted(keys):
            row = [records[sid, key, model, arm] for arm in arms]
            if any(value[2:] != row[0][2:] for value in row):
                raise ValueError(f'Common clean recording and separator recipe required for {sid}, {model}')
            variants.append([value[0] for value in row])
        by_model.append(np.mean(variants, axis=0))
    result = np.array(by_model)
    if not np.isfinite(result).all():
        raise ValueError(f'Nonfinite vocal distance for {sid}')
    return result


def measured_panel(distance_inputs, pq_path, arms, request_path=REQUEST):
    if 'S' not in arms:
        raise ValueError('Expected the S reference for the vocal recovery denominator')
    request = json.loads(request_path.read_text())
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the exploratory DEV_FIT request')
    vocal = defaultdict(list)
    counts = Counter(r['source_id'] for r in request['items'])
    for item in request['items']:
        if item['vocal_label'] == 'vocal':
            vocal[item['source_id']].append(item['row_id'])
    if any(len(keys) != counts[sid] for sid, keys in vocal.items()):
        raise ValueError('Whole-source PQ cannot be used for a partial-source vocal mask')

    records = measured_distances(distance_inputs, vocal)
    pq_by_scope = defaultdict(dict)
    with pq_path.open(newline='') as stream:
        for r in csv.DictReader(stream):
            sid, arm = r['source_id'], r['arm']
            if r['metric'] != 'pq' or sid not in vocal or arm not in arms or not r['value']:
                continue
            if int(r['n_variants']) != counts[sid] or int(r['n_eligible']) != counts[sid]:
                continue
            scope = r.get('scope') or 'DEV_FIT32'
            if (sid, arm) in pq_by_scope[scope]:
                raise ValueError(f'Duplicate PQ on {sid}, {arm} in {scope}')
            pq_by_scope[scope][sid, arm] = float(r['value'])

    # C3's joint export contains the same vocal source in several panels. All
    # retained rows cover every variant of the source; prefer the vocal panel.
    pq = {}
    scope_order = {'DEV_FIT32': 1, 'vocal_panel': 2}
    for scope in sorted(pq_by_scope, key=lambda name: scope_order.get(name, 0)):
        pq.update(pq_by_scope[scope])
    sources, distances, floors, qualities = [], [], [], []
    for sid, keys in sorted(vocal.items()):
        if any((sid, arm) not in pq for arm in arms):
            continue
        means = source_mean_distances(records, sid, keys, arms)
        if means is None:
            continue
        sources.append(sid)
        distances.append(means)
        floors.append([np.mean([records[sid, k, model, 'S'][1] for k in sorted(keys)]) for model in MODELS])
        qualities.append([pq[sid, arm] for arm in arms])
    if not sources:
        raise ValueError('No vocal source has all requested variants and arms for all three separators')
    values = tuple(np.asarray(v, dtype=float) for v in (distances, floors, qualities))
    if any(not np.isfinite(v).all() for v in values):
        raise ValueError('Nonfinite value on the common vocal panel')
    return sources, sum(counts[s] for s in sources), len(vocal), sum(map(len, vocal.values())), values


def read_panel(practical_path, dft0_path, pq_path, request_path=REQUEST):
    inputs = [(practical_path, set(ARMS[:-1])), (dft0_path, {'DFT0_SONIC'})]
    return measured_panel(inputs, pq_path, ARMS, request_path)


def summarize(sources, n_pairs, target_n, target_pairs, values, indices, seed):
    distances, floors, qualities = values

    def means(x):
        point = x.mean(axis=0, keepdims=True)
        return np.concatenate((point, x[indices].mean(axis=1))) if len(indices) else point

    def bounds(draws):
        return np.quantile(draws, [.025, .975]) if len(draws) else (None, None)

    dist, floor, pq = map(means, (distances, floors, qualities))
    excess = dist[:, :, 0] - floor
    result = []
    for w, target in zip(STRENGTHS, E3):
        j = ARMS.index(target)
        for reference in ('IAD_SONIC_w0250', 'DFT0_SONIC'):
            k = ARMS.index(reference)
            gain = dist[:, :, k] - dist[:, :, j]
            pq_delta = pq[:, j] - pq[:, k]
            pq_lo, pq_hi = bounds(pq_delta[1:])
            all_closer = (gain[1:] > 0).all(axis=1)
            for m, model in enumerate(MODELS):
                den = excess[:, m]
                valid = den > 0
                ratio = np.divide(gain[:, m], den, out=np.full(len(den), np.nan), where=valid)
                rlo, rhi = bounds(ratio[1:]) if valid.all() else (None, None)
                dlo, dhi = bounds(gain[1:, m])
                result.append(dict(model=model, e3_w=w / 1000, reference=reference, n_sources=len(sources),
                    n_pairs=n_pairs, target_sources=target_n, target_pairs=target_pairs, target_d=dist[0, m, j],
                    reference_d=dist[0, m, k], mean_s_d=dist[0, m, 0], mean_floor=floor[0, m],
                    target_recovery=(dist[0, m, 0] - dist[0, m, j]) / den[0] if valid[0] else None,
                    reference_recovery=(dist[0, m, 0] - dist[0, m, k]) / den[0] if valid[0] else None,
                    denominator=den[0], distance_gain=gain[0, m], distance_gain_lo=dlo, distance_gain_hi=dhi,
                    recovery_gain=ratio[0] if valid[0] else None, recovery_gain_lo=rlo, recovery_gain_hi=rhi,
                    target_pq=pq[0, j], reference_pq=pq[0, k], delta_pq=pq_delta[0], pq_lo=pq_lo, pq_hi=pq_hi,
                    sources_closer=int((distances[:, m, j] < distances[:, m, k]).sum()),
                    undefined_ratio_draws=int((~valid[1:]).sum()), all_three_closer_draws=int(all_closer.sum()),
                    all_three_closer_pq_lower_draws=int((all_closer & (pq_delta[1:] < 0)).sum()),
                    draws=len(indices), seed=seed if len(indices) else None, source_ids=' '.join(sources)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('practical_distances', type=Path)
    parser.add_argument('dft0_distances', type=Path)
    parser.add_argument('source_scores', type=Path)
    parser.add_argument('--c3-root', type=Path, default=ROOT)
    args = parser.parse_args()
    sys.path.insert(0, str(args.c3_root / 'src/lanes/c3'))
    from devfit32_tables_v34 import SEED, draws

    panel = read_panel(args.practical_distances, args.dft0_distances, args.source_scores)
    n = len(panel[0])
    rows = summarize(*panel, draws(n) if n > 1 else [], SEED)
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)


if __name__ == '__main__':
    main()
