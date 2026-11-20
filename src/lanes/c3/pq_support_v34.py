"""Count paired source draws that bracket each E3 PQ target without estimating fidelity."""
import csv
from collections import Counter

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import BLENDS, paired_matrix, population, practical_covariances, write


def bracketed(target, left, right):
    return (np.minimum(left, right) <= target) & (target <= np.maximum(left, right))


def summarize(spec, out, *, include_covariance=False):
    members = spec['rows']
    scores = {(key, arm): values for key, arm, values in spec['data']}
    arms = [f'IAD_SONIC_w{w:04d}' for w in (0,250,500,750,1000)]
    _, _, focus = population(members)
    results = []
    for scope, keys in [('DEV_FIT32', set(members)), ('FOCUS_union', focus)]:
        sizes = Counter(members[k]['source_id'] for k in keys)
        for arm in arms:
            endpoints, sources = paired_matrix(members,scores,keys,[arm,'S','X'],['pq'],return_sources=True)
            if set(sources) != set(sizes):
                raise ValueError('Incomplete paired endpoint PQ for '+arm+' on '+scope)
            n = len(sources)
            indices = draws(n)
            target, left, right = endpoints[indices,:,0].mean(axis=1).T
            inside = bracketed(target,left,right)
            lower = int(inside.sum())
            point = endpoints[:,:,0].mean(axis=0)
            grid, complete = paired_matrix(members,scores,keys,BLENDS,['pq'],return_sources=True)
            row = dict(scope=scope,arm=arm,n_sources=n,n_pairs=len(keys),draws=len(indices),seed=20261120,
                       target_pq=float(point[0]),s_pq=float(point[1]),x_pq=float(point[2]),
                       point_between_endpoints=bool(bracketed(*point)),endpoint_supported_draws=lower,
                       below_both=int(np.sum(target<np.minimum(left,right))),
                       above_both=int(np.sum(target>np.maximum(left,right))),
                       equal_either=int(np.sum((target==left)|(target==right))),
                       n_full_grid_sources=len(complete),n_full_grid_pairs=sum(sizes[s] for s in complete),
                       full_supported_draws=None,interior_only_draws=None,no_crossing_draws=None,
                       status='ENDPOINT_LOWER_BOUND')
            assert lower+row['below_both']+row['above_both']==len(indices)
            if complete == sources:
                assert np.array_equal(grid[:,[0,-1],0], endpoints[:,1:,0])
                curve = grid[indices,:,0].mean(axis=1)
                curve[:,0], curve[:,-1] = left, right
                crosses = bracketed(target[:,None],curve[:,:-1],curve[:,1:]).any(axis=1)
                assert np.all(crosses[inside])
                row.update(status='FULL_GRID',full_supported_draws=int(crosses.sum()),
                           interior_only_draws=int(np.sum(crosses & ~inside)),no_crossing_draws=int((~crosses).sum()))
            results.append(row)
    out.mkdir(exist_ok=True)
    write(out/'e3_pq_support.csv',results)
    if include_covariance:
        path = out/'e3_focus_covariance.csv'
        with path.open('w',newline='') as stream:
            fields = ('population','comparison','common_metrics','n','metric_1','metric_2','covariance')
            writer = csv.DictWriter(stream,fieldnames=fields)
            writer.writeheader()
            writer.writerows(practical_covariances(members,scores,focus,arms))
