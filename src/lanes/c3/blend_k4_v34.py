"""Check the full-cohort practical matched-blend estimates from original component records."""
import csv
import json
import math
from collections import defaultdict

import numpy as np

from iad_s_k4_v34 import match_one
from scalar_k4_v34 import ARMS, DRAWS, METRICS, SEED, mounted, read_practical_e3, read_table


GRID = ['S', *[f'BLEND_{i:02d}' for i in range(1,10)], 'X']


def panel_means(keys, members, observations):
    groups = defaultdict(list)
    for key in sorted(keys):
        groups[members[key]['source_id']].append(key)
    sources = sorted(groups)
    arms = ARMS + GRID
    values = np.empty((len(sources), len(arms), len(METRICS)))
    for i, sid in enumerate(sources):
        variants = groups[sid]
        for j, arm in enumerate(arms):
            values[i,j] = [math.fsum(observations[k,arm][m] for k in variants) / len(variants) for m in METRICS]
    assert np.isfinite(values).all()
    n = len(sources)
    sampled = np.random.Generator(np.random.PCG64(SEED)).integers(n, size=(DRAWS,n))
    counts = np.zeros((DRAWS+1,n), dtype=np.int16)
    counts[0] = 1
    np.add.at(counts[1:], (np.arange(DRAWS)[:,None], sampled), 1)
    return (counts @ values.reshape(n,-1) / n).reshape(DRAWS+1,len(arms),len(METRICS)), n


def verify(spec, root, out):
    members, plan = spec['rows'], spec['blend_k4']
    raw = {(k,a): dict(v) for k,a,v in plan['grid']}
    for ref in plan['blend_batches']:
        path = mounted(root,ref,'batch_v34/scores.jsonl')
        result_path = path.with_name('result.json')
        meta = json.loads(result_path.read_text()) if result_path.is_file() else {}
        if meta:
            assert meta['split_lock'] == spec['lock'] and meta['status'] in ('COMPLETE','PARTIAL')
        plan_id = meta.get('plan_id')
        seen = set()
        with path.open() as stream:
            for line in stream:
                r = json.loads(line)
                if r['component'] != 'pq' or r['arm'] not in GRID[1:-1]:
                    continue
                key, arm = r['row_id'], r['arm']
                if plan_id is None:
                    plan_id = r['plan_id']
                assert r['plan_id'] == plan_id and r['source_id'] == members[key]['source_id']
                assert (key,arm) not in seen
                seen.add((key,arm))
                value = r['values']['pq']
                assert math.isfinite(value)
                previous = raw[key,arm].setdefault('pq',value)
                if previous != value:
                    raise ValueError('Conflicting original blend PQ for '+key+' '+arm)
    missing = [(k,a) for k in members for a in GRID if 'pq' not in raw[k,a]]
    if missing:
        rows = [dict(k4_status='INCOMPLETE_GRID', missing_pq_cells=len(missing),
                     affected_sources=len({members[k]['source_id'] for k,_ in missing}))]
    else:
        raw.update(read_practical_e3(root, plan['e3'], spec['lock'], members))
        focus = {k for k,r in members.items() if r['vocal_label'] == 'vocal' or
                 (r['types'] in (['dark'],['xband'],['comp'],['volume']) and not r['hidden_clipping'][0])}
        rows = []
        for scope, keys in [('DEV_FIT32', set(members)), ('FOCUS_union', focus)]:
            means, n = panel_means(keys,members,raw)
            assert (n,len(keys)) == ((32,224) if scope == 'DEV_FIT32' else (28,140))
            curves = means[:,len(ARMS):]
            for j, arm in enumerate(ARMS):
                targets = means[:,j]
                gaps = np.asarray([match_one(t,c) for t,c in zip(targets,curves)])
                valid = np.isfinite(gaps[1:,0])
                assert np.array_equal(valid,np.isfinite(gaps[1:,1]))
                support = int(valid.sum())
                defined = bool(np.isfinite(gaps[0,0]))
                for m, metric in enumerate(METRICS[1:]):
                    lo, hi = np.percentile(gaps[1:,m][valid], [2.5,97.5]) if support else (None,None)
                    rows.append(dict(scope=scope, arm=arm, reference='BLEND_AT_MATCHED_PQ', metric=metric,
                                     n_sources=n, n_pairs=len(keys), draws=DRAWS, seed=SEED,
                                     target_pq=targets[0,0], min_grid_pq=curves[0,:,0].min(), max_grid_pq=curves[0,:,0].max(),
                                     mean_delta=gaps[0,m] if defined else None,
                                     conditional_lo=lo, conditional_hi=hi,
                                     lo=lo if defined and support==DRAWS else None, hi=hi if defined and support==DRAWS else None,
                                     supported_draws=support, undefined_draws=DRAWS-support,
                                     point_status='SUPPORTED' if defined else 'OUTSIDE_SUPPORT'))
        # The exploratory table is opened only after all independent estimates and intervals exist.
        primary = {(r['scope'],r['arm'],r['metric']):r for r in read_table(out/'e3_paired.csv')
                   if not r['label'] and r['reference']=='BLEND_AT_MATCHED_PQ'}
        for r in rows:
            original = primary[r['scope'],r['arm'],r['metric']]
            same = original['status'] == r['point_status'] and original['coverage'] == 'FULL'
            same &= all(int(original[k])==r[k] for k in ('n_sources','n_pairs','draws','seed','supported_draws','undefined_draws'))
            errors = []
            for field in ('mean_delta','lo','hi','conditional_lo','conditional_hi','target_pq','min_grid_pq','max_grid_pq'):
                if r[field] is None or original[field] == '':
                    same &= r[field] is None and original[field] == ''
                else:
                    errors.append(abs(float(original[field])-r[field]))
            error = max(errors, default=0.)
            r.update(max_abs_difference=error, k4_status='MATCH' if same and error<=1e-10 else 'REVIEW')
    with (out/'e3_blend_k4.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
