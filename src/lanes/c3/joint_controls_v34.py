"""Compare E3 with both the blend and IAD-S on one cohort and one source draw."""
from collections import Counter

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import BLEND_ALPHA, blend_grid, paired_matrix, population, write
from e3_comparisons_v34 import point_crossings
from matched_power_v34 import METRICS, matched_fidelity


def compare(data, grid, iad_s, prefix):
    n = len(data)
    observed = data.mean(axis=0,keepdims=True) if n else np.empty((0,*data.shape[1:]))
    means = np.concatenate((observed,data[draws(n)].mean(axis=1))) if n>1 else observed
    target = means[:,0]
    curves = (means[:,1:1+len(grid)],means[:,1+len(grid):])
    gaps = [matched_fidelity(target,c) for c in curves]
    ranges, roots = {}, []
    for label,curve,delta,names,coords,parameter in zip(
            ('blend','iad_s'),curves,gaps,(grid,iad_s),
            ([BLEND_ALPHA[a] for a in grid],[0,.25,.5,.75,1]),('alpha','w')):
        ranges[label+'_pq_min'] = curve[0,:,0].min() if n else None
        ranges[label+'_pq_max'] = curve[0,:,0].max() if n else None
        ranges[label+'_point_supported'] = bool(n and np.isfinite(delta[0,0]))
        full = np.concatenate((target[:1,None,:],curve[:1]),axis=1) if n else None
        roots.extend(point_crossings(dict(prefix,reference=label,parameter=parameter),full,names,
                                     delta[0] if n else None,coords,parameter))
    blend_ok, iads_ok = [np.isfinite(d[1:,0]) for d in gaps]
    both = blend_ok & iads_ok
    counts = dict(draws=len(both),both=int(both.sum()),blend_only=int((blend_ok & ~iads_ok).sum()),
                  iad_s_only=int((iads_ok & ~blend_ok).sum()),neither=int((~blend_ok & ~iads_ok).sum()))
    common = np.minimum(*gaps)
    result = []
    for j,metric in enumerate(METRICS[1:]):
        point = bool(n and np.isfinite(common[0,j]))
        valid = common[1:,j][both]
        lo,hi = np.quantile(valid,[.025,.975]) if len(valid) else (None,None)
        result.append(dict(prefix,**ranges,**counts,metric=metric,target_pq=target[0,0] if n else None,
                           point_status='SUPPORTED' if point else ('OUTSIDE_JOINT_SUPPORT' if n else 'MISSING'),
                           mean_delta=common[0,j] if point else None,conditional_lo=lo,conditional_hi=hi,
                           lo=lo if point and both.all() else None,hi=hi if point and both.all() else None,
                           undefined_draws=len(both)-len(valid),seed=20261120))
    return result,roots


def summarize(spec,out):
    members=spec['rows']
    scores={(k,a):v for k,a,v in spec['data']}
    grid=blend_grid(spec)
    strengths=(0,250,500,750,1000)
    iad_s=[f'IAD_S_SONIC_w{w:04d}' for w in strengths]
    _,_,focus=population(members)
    results,roots=[],[]
    for scope,keys in [('DEV_FIT32',set(members)),('FOCUS_union',focus)]:
        sizes=Counter(members[k]['source_id'] for k in keys)
        for w in strengths:
            arm=f'IAD_SONIC_w{w:04d}'
            data,ids=paired_matrix(members,scores,keys,[arm,*grid,*iad_s],METRICS,return_sources=True)
            prefix=dict(scope=scope,arm=arm,grid_points=len(grid),n_sources=len(ids),
                        n_pairs=sum(sizes[s] for s in ids),target_sources=len(sizes),target_pairs=len(keys))
            estimates,solutions=compare(data,grid,iad_s,prefix)
            results.extend(estimates)
            roots.extend(solutions)
    write(out/'e3_joint_controls.csv',results)
    write(out/'e3_joint_control_crossings.csv',roots)
