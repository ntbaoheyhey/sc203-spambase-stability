"""Locked FOCUS membership, E0 dispersion and PQ matching on Kaggle."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

METRICS = ['mel_ssim','mmsnr','pq']
TYPES = ['dark','xband','comp','volume']
BLENDS = ['S'] + [f'BLEND_{i:02}' for i in range(1,10)] + ['X']
BLEND_ALPHA = {arm: i / 10 for i, arm in enumerate(BLENDS)}
BLEND_ALPHA.update({f'BLEND_A{i:03}': i / 100 for i in (5, 15, 25, 35, 45)})
FROZEN_BLENDS = sorted(BLEND_ALPHA, key=BLEND_ALPHA.get)
SEED=20261120
DRAWS=10000


def operating_grid(spec):
    """Use the five delivered strengths of the candidate named for this E0 run."""
    family = spec.get('e0_candidate_family', 'IAD_SONIC')
    return [f'{family}_w{w:04d}' for w in (0, 250, 500, 750, 1000)]


def practical_families(arms):
    families = set()
    for arm in arms:
        family, marker, strength = arm.rpartition('_w')
        if marker and strength.isdigit() and arm.startswith('IAD') and not arm.startswith('IAD_ORACLE'):
            families.add(family)
    return families


def blend_grid(spec):
    points = spec.get('grid_points', 11)
    if points == 11:
        return BLENDS
    if points == 16:
        return FROZEN_BLENDS
    raise ValueError(f'Unknown blend grid with {points} knots')


def write(path,rows):
    if not rows: return
    with path.open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader();w.writerows(rows)


def population(rows):
    singles={k for k,r in rows.items() if len(r['types'])==1 and not r['hidden_clipping'][0]}
    vocal={k for k,r in rows.items() if r['vocal_label']=='vocal'}
    focus={k for k in singles if rows[k]['types'][0] in TYPES} | vocal
    assert len({rows[k]['source_id'] for k in focus})==28
    return singles,vocal,focus


def paired_matrix(rows, scores, ids, arms, metrics, *, return_sources=False):
    """Average the same eligible variants for every arm, preserving the source pairing."""
    by_source = defaultdict(list)
    for key in ids:
        by_source[rows[key]['source_id']].append(key)
    values, sources = [], []
    for source in sorted(by_source):
        keys = sorted(by_source[source])
        if any(scores.get((k,a),{}).get(m) is None for k in keys for a in arms for m in metrics):
            continue
        values.append([[np.mean([scores[k,a][m] for k in keys]) for m in metrics] for a in arms])
        sources.append(source)
    matrix = np.array(values).reshape(-1, len(arms), len(metrics))
    return (matrix, sources) if return_sources else matrix


def n_required(sd, margin, alpha):
    from scipy.stats import nct, t
    if sd<=0 or margin<=0: return None
    def power(n):
        return nct.sf(t.ppf(1-alpha,n-1),n-1,np.sqrt(n)*margin/sd)
    lo,hi=2,2
    while power(hi)<.8 and hi<65536: hi*=2
    if power(hi)<.8: return None
    while lo<hi:
        mid=(lo+hi)//2
        if power(mid)>=.8: hi=mid
        else: lo=mid+1
    return lo


def covariance_rows(differences, arm, reference, metrics):
    """Use the same complete sources for every entry of a reported covariance block."""
    n = len(differences)
    if n < 2:
        return []
    matrix = np.atleast_2d(np.cov(differences, rowvar=False, ddof=1))
    return [dict(population='FOCUS_union', comparison=arm+'-'+reference, common_metrics='+'.join(metrics),
                 n=n, metric_1=left, metric_2=right, covariance=matrix[i,j])
            for i,left in enumerate(metrics) for j,right in enumerate(metrics)]


def practical_covariances(members, scores, focus, arms, *, include_sd_ci=False):
    result = []
    for arm in arms:
        for ref,metrics in [('S', [*METRICS, 'kl']), ('S', ['visqol', 'kl']), ('DFT0_SONIC', METRICS)]:
            common = paired_matrix(members,scores,focus,[arm,ref],metrics)
            diffs = common[:,0,:]-common[:,1,:]
            block = covariance_rows(diffs,arm,ref,metrics)
            if include_sd_ci and block:
                n=len(diffs)
                indices=np.random.default_rng(SEED).integers(n,size=(DRAWS,n))
                sd=np.std(diffs,axis=0,ddof=1)
                lo,hi=np.quantile(np.std(diffs[indices],axis=1,ddof=1),[.025,.975],axis=0)
                for row in block:
                    i,j=[metrics.index(row[k]) for k in ('metric_1','metric_2')]
                    denom=sd[i]*sd[j]
                    row.update(sd_1=sd[i],sd_1_lo=lo[i],sd_1_hi=hi[i],sd_2=sd[j],sd_2_lo=lo[j],sd_2_hi=hi[j],
                               correlation=float(np.clip(row['covariance']/denom,-1.,1.)) if denom else None,
                               sd_ci_draws=DRAWS,sd_ci_seed=SEED)
            result.extend(block)
    return result


def source_draws(n):
    return np.random.default_rng(SEED).integers(n, size=(DRAWS,n))


def absolute_panel_scores(spec):
    """Bootstrap the published per-song means on the exact two C1-156 masks."""
    members = spec['rows']
    _,vocal,focus = population(members)
    masks = {'FOCUS_union':focus, 'vocal_panel':vocal}
    counts = {label:Counter(members[key]['source_id'] for key in keys) for label,keys in masks.items()}
    assert [(len(counts[s]),len(keys)) for s,keys in masks.items()] == [(28,140),(17,119)]
    arms = operating_grid(spec)
    values = defaultdict(dict)
    for row in spec['panel_source_means']:
        label,arm,metric,sid = (row[k] for k in ('scope','arm','metric','source_id'))
        if label not in counts or sid not in counts[label] or arm not in arms or metric not in METRICS:
            raise ValueError('Source row outside the requested H-C1 panel')
        cell = values[label,arm,metric]
        n = counts[label][sid]
        if sid in cell or row['complete']!='True' or int(row['n_eligible'])!=n or int(row['n_variants'])!=n:
            raise ValueError(f'Duplicate or incomplete source mean for {label} {arm} {metric} {sid}')
        cell[sid] = float(row['value'])

    rows = []
    for label,groups in counts.items():
        ids = sorted(groups)
        sample = source_draws(len(ids))
        pairs = sum(groups.values())
        for arm in arms:
            for metric in METRICS:
                cell = values[label,arm,metric]
                if cell.keys()!=groups.keys():
                    raise ValueError(f'Missing source in {label} {arm} {metric}')
                points = np.array([cell[sid] for sid in ids])
                if not np.isfinite(points).all():
                    raise ValueError(f'Nonfinite source mean in {label} {arm} {metric}')
                lo,hi = np.quantile(points[sample].mean(axis=1), [.025,.975])
                rows.append(dict(stratum='population',label=label,eligible_sources=len(ids),eligible_pairs=pairs,
                                 arm=arm,reference='ABSOLUTE',metric=metric,n=len(ids),n_pairs=pairs,
                                 mean=points.mean(),lo=lo,hi=hi))
    return rows


def main(spec,out):
    if 'panel_source_means' in spec:
        out.mkdir(exist_ok=True)
        write(out/'focus_scores.csv',absolute_panel_scores(spec))
        return
    rows=spec['rows']; scores={(k,a):v for k,a,v in spec['data']}
    grid = blend_grid(spec)
    single,vocal,focus=population(rows)
    all_arms=list(dict.fromkeys(spec['expected']+[a for k,a in scores]))
    selected=['mel_ssim','mmsnr','lsd','kl','pq','visqol']
    labels=sorted({t for r in rows.values() for t in r['types']})
    strata={('locked_single',lab):{k for k in single if rows[k]['types']==[lab]} for lab in labels}
    strata.update({('population','DEV_FIT32'):set(rows),('population','FOCUS_union'):focus,
                   ('population','vocal_panel'):vocal})
    result,covs,planning,matched,noise=[],[],[],[],[]
    out.mkdir(exist_ok=True)
    draws_by_n={}
    def draws(n):
        if n not in draws_by_n:
            draws_by_n[n]=source_draws(n)
        return draws_by_n[n]
    for (kind,label),ids in strata.items():
        pairs_by_source=Counter(rows[k]['source_id'] for k in ids)
        for a in all_arms:
            refs=(None,)
            if a in ('S','Cv_FLOAT','C_ORACLE_ROUNDTRIP','X'):
                refs=(None,'C')
            elif a in ('DFT0_SONIC','POST'):
                refs=(None,'S','X')
            for metric in selected:
                for ref in refs:
                    arms=[a] if ref is None else [a,ref]
                    mat,sources=paired_matrix(rows,scores,ids,arms,[metric],return_sources=True)
                    x=mat[:,0,0]
                    if ref: x=x-mat[:,1,0]
                    n=len(x)
                    ci=np.quantile(x[draws(n)].mean(axis=1),[.025,.975]) if n>1 else [None,None]
                    result.append(dict(stratum=kind,label=label,eligible_sources=len(pairs_by_source),
                        eligible_pairs=len(ids),arm=a,reference=ref or 'ABSOLUTE',metric=metric,n=n,
                        n_pairs=sum(pairs_by_source[s] for s in sources),mean=float(x.mean()) if n else None,lo=ci[0],hi=ci[1]))
    for a in grid[1:]:
        for metrics in (METRICS[:2],METRICS):
            m=paired_matrix(rows,scores,focus,[a,'S'],metrics)
            if len(m)<2: continue
            d=m[:,0,:]-m[:,1,:]
            covs.extend(covariance_rows(d,a,'S',metrics))
            for i,m1 in enumerate(metrics):
                sd=float(d[:,i].std(ddof=1))
                alpha=.0125 if m1=='pq' else .0125/4
                effects={'mel_ssim':[.03,.045], 'mmsnr':[.5,.75], 'pq':[.025,.05,.075]}[m1]
                for effect in effects:
                    planning.append(dict(population='FOCUS_union',variance_proxy=a+'-S',n_fit=len(m),metric=m1,
                          paired_sd=sd,true_distance_from_null=effect,alpha=alpha,power=.8,
                          planned_n=n_required(sd,effect,alpha),available_gate_sources=256))
    # Preserve the observed fast block while complementary ViSQOL or DFT0 is incomplete.
    practical = sorted(a for a in all_arms if a.startswith(spec.get('e0_candidate_family','IAD_SONIC')+'_w'))
    covs.extend(practical_covariances(rows,scores,focus,practical))
    for r in spec['pq_repeats']:
        noise.append(r)
    for arm in [a for a in all_arms if a.startswith('IAD') or a=='C_ORACLE_ROUNDTRIP']:
        m=paired_matrix(rows,scores,focus,[arm]+grid,METRICS)
        n=len(m)
        if n<2:
            matched.append(dict(arm=arm,n_sources=n,status='NEED_PAIRED_PQ_CURVE')); continue
        point=m.mean(axis=0); boot=m[draws(n)].mean(axis=1)
        crossings=0
        for k,(left,right) in enumerate(zip(grid,grid[1:])):
            l,r=point[k+1],point[k+2]
            denom=r[2]-l[2]
            if not min(l[2],r[2])<=point[0,2]<=max(l[2],r[2]):continue
            crossings+=1
            if denom==0:
                matched.append(dict(arm=arm,n_sources=n,status='FLAT_SEGMENT_AT_TARGET',left=left,right=right,
                                    alpha_lower=BLEND_ALPHA[left],alpha_upper=BLEND_ALPHA[right],pq_target=point[0,2]))
                continue
            lam=(point[0,2]-l[2])/denom
            den=boot[:,k+2,2]-boot[:,k+1,2]
            frac=np.divide(boot[:,0,2]-boot[:,k+1,2],den,out=np.full(DRAWS,np.nan),where=den!=0)
            valid=(frac>=0)&(frac<=1)
            # Per-source influence includes variability of the PQ interpolation weight.
            q=m[:,0,2]-(1-lam)*m[:,k+1,2]-lam*m[:,k+2,2]
            for j,metric in enumerate(METRICS[:2]):
                linear=m[:,0,j]-(1-lam)*m[:,k+1,j]-lam*m[:,k+2,j]
                influence=linear-q*((r[j]-l[j])/denom)
                dboot=boot[:,0,j]-(1-frac)*boot[:,k+1,j]-frac*boot[:,k+2,j]
                ci=np.quantile(dboot,[.025,.975]) if valid.all() else (None,None)
                matched.append(dict(arm=arm,n_sources=n,metric=metric,status='INSIDE_FIXED_SEGMENT' if valid.all() else 'UNSUPPORTED_DRAWS',
                    left=left,right=right,matched_alpha=BLEND_ALPHA[left]+lam*(BLEND_ALPHA[right]-BLEND_ALPHA[left]),mean_gap=float(linear.mean()),
                    lo=ci[0],hi=ci[1],undefined_draws=int((~valid).sum()),
                    paired_sd_fixed_weight=linear.std(ddof=1),linearized_sd=influence.std(ddof=1),
                    pq_target=point[0,2],minimum_grid_pq=point[1:,2].min(),maximum_grid_pq=point[1:,2].max()))
        if not crossings:
            matched.append(dict(arm=arm,n_sources=n,status='NO_IDENTIFIABLE_SEGMENT',pq_target=point[0,2],
                           minimum_grid_pq=point[1:,2].min(),maximum_grid_pq=point[1:,2].max()))
    write(out/'focus_scores.csv',result)
    write(out/'focus_covariance.csv',covs)
    write(out/'focus_planning.csv',planning)
    write(out/'matched_pq.csv',[dict(r,grid_points=len(grid)) for r in matched])
    write(out/'pq_repeatability.csv',noise)
    print('FOCUS complete',len(result),len(covs),len(matched),flush=True)
