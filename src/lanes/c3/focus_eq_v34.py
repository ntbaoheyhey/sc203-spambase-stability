"""Evaluate the delivered DeepAFx-ST EQ on the locked single dark/xband rows."""
from collections import Counter

import numpy as np
from threadpoolctl import threadpool_limits

from devfit32_fad_v34 import PairedFAD
from devfit32_tables_v34 import draws
from e0_focus_v34 import blend_grid, paired_matrix, write
from matched_power_v34 import METRICS, matched_fidelity


ARM = 'DEEPAFX_ST_EQ'
ATTR = {'dark':'attr.dark.abs_error_after', 'xband':'attr.xband.cosine_abs_error_after'}


def fad_rows(scope, keys, members, vectors, comparisons):
    ids = sorted({members[k]['source_id'] for k in keys})
    groups = {s: sorted(k for k in keys if members[k]['source_id']==s) for s in ids}
    support = {arm: {s for s,ks in groups.items() if all((k,a) in vectors for k in ks for a in ('C',arm))}
               for arm in [ARM,*comparisons]}
    estimates, plans = {}, {}

    def estimate(arm, sources):
        cache_key = arm, sources
        if cache_key in estimates:
            return estimates[cache_key]
        n = len(sources)
        if n not in plans:
            idx = draws(n)
            counts = np.zeros((len(idx),n), dtype=np.int16)
            np.add.at(counts,(np.arange(len(idx))[:,None],idx),1)
            plans[n] = counts
        clean, candidate = [], []
        for sid in sources:
            ks = groups[sid]
            c = vectors[ks[0],'C']
            assert all(np.array_equal(vectors[k,'C'],c) for k in ks)
            clean.append(c)
            candidate.append([vectors[k,arm] for k in ks])
        estimator = PairedFAD(candidate,clean)
        estimates[cache_key] = (estimator.point(np.ones(n,dtype=int)),
                                np.array([estimator.point(mult) for mult in plans[n]]))
        return estimates[cache_key]

    rows = []
    for ref in ['absolute',*comparisons]:
        common = support[ARM] if ref=='absolute' else support[ARM] & support[ref]
        sources = tuple(sorted(common))
        row = dict(scope=scope,arm=ARM,reference=ref,metric='FAD_CLAP',n_sources=len(common),
                   n_pairs=sum(len(groups[s]) for s in common),target_sources=len(ids),target_pairs=len(keys),
                   draws=0,seed=20261120,mean=None,lo=None,hi=None,status='INCOMPLETE_FAD_PANEL')
        if len(common)>=2:
            point, boot = estimate(ARM, sources)
            if ref != 'absolute':
                ref_point, ref_boot = estimate(ref, sources)
                point, boot = point-ref_point, boot-ref_boot
            lo, hi = np.quantile(boot,[.025,.975])
            row.update(mean=point,lo=lo,hi=hi,draws=len(boot),status='FULL' if len(common)==len(ids) else 'PARTIAL')
        rows.append(row)
    return rows


def summarize(spec, scores, vectors, out):
    members = spec['rows']
    assert spec['focus_pin'] == '0096927e2665a03bf21786d93b3a0c1c21c72ce6'
    singles = {k for k,r in members.items() if r['types'] in (['dark'],['xband']) and not r['hidden_clipping'][0]}
    assert len(singles)==17 and len({members[k]['source_id'] for k in singles})==16
    scopes = [('dark_xband',singles)] + [(t,{k for k in singles if members[k]['types']==[t]}) for t in ATTR]
    grid = blend_grid(spec)
    controls = ['S','X','M1',*grid[1:-1]]
    summaries, sources_table, fad = [], [], []
    for scope, keys in scopes:
        sizes = Counter(members[k]['source_id'] for k in keys)
        target = dict(scope=scope,arm=ARM,target_sources=len(sizes),target_pairs=len(keys),seed=20261120)
        metrics = ['mel_ssim','mmsnr','lsd','kl','pq','visqol']
        if scope in ATTR:
            metrics.append(ATTR[scope])
        for ref in ['absolute',*controls]:
            arms = [ARM] if ref=='absolute' else [ARM,ref]
            for metric in metrics:
                matrix, ids = paired_matrix(members,scores,keys,arms,[metric],return_sources=True)
                values = matrix[:,0,0] if ref=='absolute' else matrix[:,0,0]-matrix[:,1,0]
                n = len(ids)
                boot = values[draws(n)].mean(axis=1) if n>1 else np.array([])
                lo, hi = np.quantile(boot,[.025,.975]) if len(boot) else (None,None)
                row = dict(target,reference=ref,metric=metric,n_sources=n,n_pairs=sum(sizes[s] for s in ids),
                           mean=float(values.mean()) if n else None,lo=lo,hi=hi,draws=len(boot),
                           status='FULL' if n==len(sizes) else ('PARTIAL' if n else 'MISSING'))
                summaries.append(row)
                for sid, value in zip(ids,values):
                    sources_table.append(dict(scope=scope,arm=ARM,reference=ref,metric=metric,
                                              source_id=sid,n_variants=sizes[sid],value=float(value)))

        matrix, ids = paired_matrix(members,scores,keys,[ARM,*grid],METRICS,return_sources=True)
        n = len(ids)
        observed = matrix.mean(axis=0,keepdims=True) if n else None
        gaps = matched_fidelity(observed[:,0],observed[:,1:])[0] if n else [np.nan,np.nan]
        if n>1:
            sampled = matrix[draws(n)].mean(axis=1)
            boot = matched_fidelity(sampled[:,0],sampled[:,1:])
        else:
            boot = np.empty((0,2))
        for j,metric in enumerate(METRICS[1:]):
            valid = boot[np.isfinite(boot[:,j]), j]
            lo,hi = np.quantile(valid,[.025,.975]) if len(valid) else (None,None)
            supported = bool(np.isfinite(gaps[j]))
            unconditional = supported and len(valid)==len(boot) and len(valid)>0
            summaries.append(dict(target,reference='BLEND_AT_MATCHED_PQ',metric=metric,grid_points=len(grid),
                                  n_sources=n,n_pairs=sum(sizes[s] for s in ids),draws=len(boot),
                                  mean=gaps[j] if supported else None,lo=lo if unconditional else None,hi=hi if unconditional else None,
                                  conditional_lo=lo,conditional_hi=hi,supported_draws=len(valid),
                                  undefined_draws=len(boot)-len(valid),target_pq=float(observed[0,0,0]) if n else None,
                                  status='SUPPORTED' if supported else ('OUTSIDE_SUPPORT' if n else 'MISSING')))
        with threadpool_limits(limits=1):
            fad.extend(fad_rows(scope,keys,members,vectors,controls))
    out.mkdir(exist_ok=True)
    write(out/'focus_eq_summary.csv',summaries)
    write(out/'focus_eq_sources.csv',sources_table)
    write(out/'focus_eq_fad.csv',fad)
