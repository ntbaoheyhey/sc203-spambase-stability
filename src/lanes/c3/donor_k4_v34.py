"""Independent paper check from the original per-variant donor measurements."""
import csv
import json
import math
from pathlib import Path

import numpy as np


METRICS = ('donor_projection', 'delta_mse_to_donor', 'delta_mse_to_clean')
STRENGTHS = (0,250,500,750,1000)
ARMS = [f'IAD_SHUFFLE_SONIC_w{w:04d}' for w in STRENGTHS]


def recompute(variants, pairs):
    scores = {}
    for row in variants:
        key, arm = row['row_id'], row['arm']
        assert [row['source_id'],row['donor_id']] == pairs[key] and arm in ARMS
        assert (key,arm) not in scores and float(row['donor_target_energy']) > 0
        delta_donor = float(row['mse_shuffle_to_donor']) - float(row['mse_correct_to_donor'])
        assert math.isclose(delta_donor,float(row['delta_mse_to_donor']),abs_tol=1e-12)
        values = [float(row['donor_projection']),delta_donor,float(row['delta_mse_to_clean'])]
        assert all(map(math.isfinite,values))
        scores[key,arm] = values
    assert len(pairs)==224 and len(scores)==224*len(ARMS)
    source_ids = sorted({sid for sid, donor in pairs.values()})
    assert len(source_ids)==32
    means = []
    for sid in source_ids:
        keys = [k for k,(target,donor) in pairs.items() if target==sid]
        assert len(keys)==7
        means.append([[math.fsum(scores[k,arm][j] for k in keys)/7 for j in range(len(METRICS))]
                      for arm in ARMS])
    by_source = np.asarray(means, dtype=np.float64)
    # Redo the bootstrap by source multiplicities, retaining the same targets for all arms and contrasts.
    indices = np.random.Generator(np.random.PCG64(20261120)).integers(32,size=(10000,32))
    counts = np.asarray([np.bincount(draw,minlength=32) for draw in indices])
    samples = (counts @ by_source.reshape(32,-1) / 32).reshape(10000,len(ARMS),len(METRICS))
    lo, hi = np.percentile(samples,[2.5,97.5],axis=0)
    rows = []
    for i,arm in enumerate(ARMS):
        for j,metric in enumerate(METRICS):
            rows.append(dict(scope='DEV_FIT32',arm=arm,metric=metric,n_sources=32,n_pairs=224,
                             mean=math.fsum(by_source[:,i,j])/32,lo=float(lo[i,j]),hi=float(hi[i,j]),
                             draws=10000,bootstrap_seed=20261120,permutation_seed=20333))
    return rows


def main(spec,out):
    root = Path.cwd().parent/'input'
    slug = spec['original'].split('/')[1]
    source, = (p for p in root.rglob('shuffle_donor/donor_variants.csv') if slug in p.parts)
    state = json.loads((source.parent/'result.json').read_text())
    assert state['status']=='COMPLETE' and state['split_lock']==spec['lock']
    assert state['request_sha256']==spec['request_sha256'] and state['complete']==1120
    with source.open() as f:
        rows = recompute(csv.DictReader(f),spec['pairs'])
    # Only after all independent estimates are fixed, compare them with the exploratory table.
    with (source.parent/'donor_summary.csv').open() as f:
        published = {(r['arm'],r['metric']):r for r in csv.DictReader(f) if r['scope']=='DEV_FIT32'}
    for row in rows:
        previous = published[row['arm'],row['metric']]
        discrepancy = max(abs(row[key]-float(previous[key])) for key in ('mean','lo','hi'))
        cover_matches = row['n_sources']==int(previous['n_sources']) and row['n_pairs']==int(previous['n_pairs'])
        row.update(max_abs_difference=discrepancy,
                   status='MATCH' if cover_matches and discrepancy<=1e-12 else 'DIFFERENCE')
    out.mkdir(exist_ok=True)
    with (out/'donor_k4.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print('K4 donor',len(rows),'contrasts',sum(r['status']=='MATCH' for r in rows),'match',flush=True)
