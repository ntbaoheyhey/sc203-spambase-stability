"""Count paired source draws that bracket each E3 PQ target without estimating fidelity."""
import csv
from collections import Counter

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import BLENDS, blend_grid, paired_matrix, population, practical_covariances, write


def bracketed(target, left, right):
    return (np.minimum(left, right) <= target) & (target <= np.maximum(left, right))


def complete_grid_counts(endpoints, grid, indices):
    """Count supported targets on one common source population and one draw plan."""
    assert np.array_equal(grid[:, [0, -1], 0], endpoints[:, 1:, 0])
    target, s, x = endpoints[indices, :, 0].mean(axis=1).T
    curve = grid[indices, :, 0].mean(axis=1)
    curve[:, 0], curve[:, -1] = s, x
    left, right = curve[:, :-1], curve[:, 1:]
    target = target[:, None]
    on_knot = target == curve
    # A target equal to a shared vertex has one alpha there, even if
    # both neighbouring closed segments contain it.
    interior = (np.minimum(left, right) < target) & (target < np.maximum(left, right))
    solutions = on_knot.sum(axis=1) + interior.sum(axis=1)
    any_flat = (on_knot[:, :-1] & on_knot[:, 1:]).any(axis=1)
    crossed = solutions > 0
    between_ends = bracketed(target[:, 0], s, x)
    assert np.all(crossed[between_ends])
    return dict(draws=len(indices), between_ends=int(between_ends.sum()), supported=int(crossed.sum()),
                interior_only=int((crossed & ~between_ends).sum()), missing=int((~crossed).sum()),
                multiple_alpha=int((solutions >= 2).sum()), flat=int(any_flat.sum()))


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
            labels = blend_grid(spec)
            grid, complete = paired_matrix(members,scores,keys,labels,['pq'],return_sources=True)
            row = dict(scope=scope,arm=arm,grid_points=len(labels),n_sources=n,n_pairs=len(keys),draws=len(indices),seed=20261120,
                       target_pq=float(point[0]),s_pq=float(point[1]),x_pq=float(point[2]),
                       point_between_endpoints=bool(bracketed(*point)),endpoint_supported_draws=lower,
                       below_both=int(np.sum(target<np.minimum(left,right))),
                       above_both=int(np.sum(target>np.maximum(left,right))),
                       equal_either=int(np.sum((target==left)|(target==right))),
                       n_full_grid_sources=len(complete),n_full_grid_pairs=sum(sizes[s] for s in complete),
                       full_supported_draws=None,interior_only_draws=None,no_crossing_draws=None,
                       grid_subset_draws=0,grid_subset_endpoint_supported=None,grid_subset_supported=None,
                       grid_subset_interior_only=None,grid_subset_missing=None,
                       grid_subset_multiple_alpha=None,grid_subset_flat_target=None,
                       status='ENDPOINT_LOWER_BOUND')
            assert lower+row['below_both']+row['above_both']==len(indices)
            if len(complete) > 1:
                positions = [sources.index(s) for s in complete]
                subset_plan = indices if complete == sources else draws(len(complete))
                sub = complete_grid_counts(endpoints[positions], grid, subset_plan)
                row.update(grid_subset_draws=sub['draws'], grid_subset_endpoint_supported=sub['between_ends'],
                           grid_subset_supported=sub['supported'], grid_subset_interior_only=sub['interior_only'],
                           grid_subset_missing=sub['missing'], grid_subset_multiple_alpha=sub['multiple_alpha'],
                           grid_subset_flat_target=sub['flat'])
                if complete == sources:
                    assert sub['between_ends'] == lower
                    row.update(status='FULL_GRID', full_supported_draws=sub['supported'],
                               interior_only_draws=sub['interior_only'], no_crossing_draws=sub['missing'])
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
