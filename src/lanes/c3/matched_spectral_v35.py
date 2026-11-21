"""LSD and ViSQOL of the frozen C2-147 arm at matched whole-mix PQ."""
import json
import math
from collections import defaultdict

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import BLEND_ALPHA, SEED, blend_grid, paired_matrix, population, write
from e3_comparisons_v34 import ABLATIONS, STRENGTHS, point_crossings
from iad_s_k4_v34 import crossing_segments
from matched_power_v34 import matched_fidelity


def direct_delta(means,lower):
    """Independently interpolate in the original metric units at every matching segment."""
    target,curve=means[0],means[1:]
    matches=[]
    for i,lo,hi in crossing_segments(target[0],curve):
        start,end=curve[i:i+2,1]
        matches.append(start+lo*(end-start))
        if hi!=lo:
            matches.append(start+hi*(end-start))
    if not matches:
        return np.nan
    return target[1]-(min(matches) if lower else max(matches))


def contrast(members,scores,keys,arm,grid,coordinates,parameter,metric,lower):
    arms=[arm,*grid]
    data,ids=paired_matrix(members,scores,keys,arms,['pq',metric],return_sources=True)
    groups=defaultdict(list)
    for k in sorted(keys):
        groups[members[k]['source_id']].append(k)
    n=len(ids)
    row=dict(metric=metric,direction='lower' if lower else 'higher',unit='dB' if metric=='lsd' else 'MOS-LQO',
             arm=arm,parameter=parameter,grid_points=len(grid),target_sources=len(groups),target_pairs=len(keys),
             n_sources=n,n_pairs=sum(len(groups[sid]) for sid in ids),source_ids=' '.join(ids),seed=SEED,
             coverage='FULL' if n==len(groups) else ('PARTIAL' if n else 'MISSING'))
    if n==0:
        return dict(row,status='MISSING_INPUT',draws=0,k4_status='PENDING')
    sign=-1 if lower else 1
    indices=draws(n) if n>1 else np.empty((0,n),dtype=int)
    means=np.concatenate([data.mean(axis=0,keepdims=True),data[indices].mean(axis=1)])
    utility=means.copy()
    utility[:,:,1]*=sign
    delta=sign*matched_fidelity(utility[:,0],utility[:,1:])[:,0]
    support=np.isfinite(delta)
    counts=np.vstack([np.ones(n),np.column_stack([(indices==i).sum(axis=1) for i in range(n)])])
    independent=np.array([[[math.fsum(scores[k,a][m] for k in groups[sid])/len(groups[sid])
                            for m in ('pq',metric)] for a in arms] for sid in ids])
    independent=(counts@independent.reshape(n,-1)/n).reshape(means.shape)
    check=np.array([direct_delta(draw,lower) for draw in independent])
    common=support & np.isfinite(check)
    error=float(np.max(np.abs(delta[common]-check[common]),initial=0.))
    wins=sign*delta[1:]>0
    k4=(np.array_equal(support,np.isfinite(check)) and np.array_equal(wins,sign*check[1:]>0) and error<=1e-10)
    ok=support[1:]
    lo,hi=np.quantile(delta[1:][ok],[.025,.975]) if ok.any() else (None,None)
    solutions=point_crossings({},utility[:1],grid,delta[:1]*sign,coordinates,parameter,metric_names=[metric])
    roots=[dict(lo=r[parameter+'_lo'],hi=r[parameter+'_hi'],control_lo=sign*r[metric+'_at_lo'],
                control_hi=sign*r[metric+'_at_hi'],attains_best=r['strongest_'+metric])
           for r in solutions if r['status'] in ('POINT','PLATEAU')]
    return dict(row,status='SUPPORTED' if support[0] else 'OUTSIDE_SUPPORT',target_pq=means[0,0,0],
                target_value=means[0,0,1],matched_control_value=means[0,0,1]-delta[0] if support[0] else None,
                delta=delta[0] if support[0] else None,conditional_lo=lo,conditional_hi=hi,
                draws=len(indices),supported_draws=int(ok.sum()),missing_draws=int((~ok).sum()),
                favorable_draws=int(wins.sum()) if len(indices) else None,mean_crossings=json.dumps(roots,separators=(',',':')),
                max_abs_difference=error,k4_status='MATCH' if k4 else 'REVIEW')


def summarize(spec,scores,out):
    plan=spec['matched_spectral']
    members,arm=spec['rows'],plan['arm']
    _,vocal,focus=population(members)
    blend=blend_grid(spec)
    controls=[('BLEND',blend,[BLEND_ALPHA[a] for a in blend],'alpha')]
    present={a.rpartition('_w')[0] for _,a in scores}
    for family in ('IAD_SONIC',*ABLATIONS):
        if family in present:
            controls.append((family,[f'{family}_w{w:04d}' for w in STRENGTHS],[w/1000 for w in STRENGTHS],'w'))
    rows=[]
    for scope,keys in [('DEV_FIT32',members),('FOCUS_union',focus),('vocal_panel',vocal)]:
        for reference,grid,positions,coordinate in controls:
            for metric in ('lsd','visqol'):
                row=contrast(members,scores,keys,arm,grid,positions,coordinate,metric,lower=metric=='lsd')
                rows.append(dict(scope=scope,reference=reference,freeze_commit=plan['freeze_commit'],**row))
    out.mkdir(exist_ok=True)
    write(out/'matched_lsd_visqol.csv',rows)
