"""Partition the frozen FOCUS fidelity contrast at its pooled PQ crossing by source label."""
import numpy as np

from e0_focus_v34 import write
from iad_s_k4_v34 import crossing_segments
from scalar_k4_v34 import DRAWS, METRICS, SEED, locked_focus, mounted, read_table


def partition(values, vocal, sample):
    """Return the group contributions at the strongest pooled control for each metric."""
    n, arms, metrics = values.shape
    counts = np.zeros((len(sample)+1,n),dtype=int)
    counts[0] = 1
    np.add.at(counts[1:], (np.arange(len(sample))[:,None],sample),1)
    flat = values.reshape(n,-1)
    total = (counts @ flat / n).reshape(-1,arms,metrics)
    parts = np.stack([(counts[:,mask] @ flat[mask] / n).reshape(total.shape)
                      for mask in (vocal,~vocal)],axis=1)
    mass = np.column_stack([counts[:,mask].sum(axis=1)/n for mask in (vocal,~vocal)])
    gaps = np.full((len(total),2),np.nan)
    contributions = np.full((len(total),2,2),np.nan)  # draw, label, fidelity
    positions = np.full((len(total),2),np.nan)
    ties = np.zeros((len(total),2),dtype=bool)
    for draw,means in enumerate(total):
        target,curve = means[0],means[1:]
        roots = {}
        for segment,lo,hi in crossing_segments(target[0],curve):
            for fraction in (lo,hi):
                roots.setdefault(segment+fraction,(segment,fraction))
        if not roots:
            continue
        # Ascending w selects the first of multiple equally strong controls.
        knots = sorted(roots)
        controls = np.array([(1-f)*curve[k,1:]+f*curve[k+1,1:] for k,f in (roots[x] for x in knots)])
        for metric,j in enumerate((1,2)):
            best = int(np.argmax(controls[:,metric]))
            k,f = roots[knots[best]]
            positions[draw,metric] = knots[best]/(len(curve)-1)
            ties[draw,metric] = np.count_nonzero(controls[:,metric]==controls[best,metric])>1
            gaps[draw,metric] = target[j]-controls[best,metric]
            parts_at_draw = parts[draw,:,:,j]
            contributions[draw,:,metric] = (parts_at_draw[:,0]-(1-f)*parts_at_draw[:,k+1]
                                              -f*parts_at_draw[:,k+2])
    return gaps,contributions,mass,positions,ties


def interval(x):
    x = x[np.isfinite(x)]
    return tuple(np.quantile(x,[.025,.975])) if len(x) else (None,None)


def summarize(spec,root,out):
    plan=spec['ablation_vocal_strata']
    members=spec['members']
    _,focus=locked_focus(members)
    ids=sorted({members[k]['source_id'] for k in focus})
    groups=[[k for k in sorted(focus) if members[k]['source_id']==sid] for sid in ids]
    labels=[]
    for group in groups:
        label,={members[k]['vocal_label'] for k in group}
        labels.append(label)
    vocal=np.asarray(labels)=='vocal'
    assert set(labels)=={'vocal','instrumental'} and (len(ids),len(focus),vocal.sum())==(28,140,17)
    sizes={sid:len(group) for sid,group in zip(ids,groups)}
    families=('IAD_PNULL_VSTEM_SONIC','IAD_PLABELS_VNULL_SONIC')
    grids={family:[f'{family}_w{w:04d}' for w in (0,250,500,750,1000)] for family in families}
    needed={plan['arm'],*(arm for grid in grids.values() for arm in grid)}
    sources=read_table(mounted(root,plan['source_ref'],'devfit32/round_two_source_arm_metric.csv'))
    raw={}
    for row in sources:
        if row['scope']=='FOCUS_union' and row['metric'] in METRICS and row['arm'] in needed:
            sid=row['source_id']
            key=(sid,row['arm'],row['metric'])
            assert key not in raw and row['complete']=='True' and int(row['n_variants'])==int(row['n_eligible'])==sizes[sid]
            raw[key]=float(row['value'])
    checked=read_table(mounted(root,plan['k4_ref'],'k4/frozen_ablation_k4.csv'))
    prior={(r['reference'],r['metric']):r for r in checked if r['arm']==plan['arm'] and r['k4_status']=='MATCH'}
    sample=np.random.default_rng(SEED).integers(len(ids),size=(DRAWS,len(ids)))
    result=[]
    for family,grid in grids.items():
        arms=[plan['arm'],*grid]
        values=np.array([[[raw[sid,a,m] for m in METRICS] for a in arms] for sid in ids])
        assert np.isfinite(values).all()
        gaps,parts,mass,positions,ties=partition(values,vocal,sample)
        supported=np.isfinite(gaps[1:]).all(axis=1)
        wins=int((supported & (gaps[1:]>0).all(axis=1)).sum())
        err=np.abs(parts.sum(axis=1)-gaps)
        reconstruction=float(np.max(err[np.isfinite(err)],initial=0.))
        for j,metric in enumerate(METRICS[1:]):
            ref=prior[family+'_AT_MATCHED_PQ',metric]
            lo,hi=interval(gaps[1:,j])
            assert ref['freeze_commit']==plan['freeze_commit'] and (ref['n_sources'],ref['n_pairs'],ref['seed'])==('28','140',str(SEED))
            assert int(ref['supported_draws'])==supported.sum() and int(ref['joint_wins'])==wins
            for val,k in [(gaps[0,j],'mean_delta'),(lo,'conditional_lo'),(hi,'conditional_hi')]:
                if val is None or not np.isfinite(val):
                    assert ref[k]==''
                else:
                    assert abs(val-float(ref[k]))<=1e-10
            assert reconstruction<=1e-10
            for g,label in enumerate(('vocal','instrumental')):
                y=parts[:,g,j]
                inside=np.divide(y,mass[:,g],out=np.full_like(y,np.nan),where=mass[:,g]>0)
                clo,chi=interval(y[1:])
                glo,ghi=interval(inside[1:])
                pairs=sum(len(group) for group,v in zip(groups,labels) if v==label)
                result.append(dict(arm=plan['arm'],control=family,metric=metric,label=label,
                                   source_count=labels.count(label),pair_count=pairs,focus_sources=len(ids),
                                   focus_pairs=len(focus),target_pq=values[:,0,0].mean(),
                                   control_w=positions[0,j] if np.isfinite(positions[0,j]) else None,
                                   focus_delta=ref['mean_delta'],contribution=y[0] if np.isfinite(y[0]) else None,
                                   contribution_lo=clo,contribution_hi=chi,within_delta=inside[0] if np.isfinite(inside[0]) else None,
                                   within_lo=glo,within_hi=ghi,within_draws=int(np.isfinite(inside[1:]).sum()),
                                   draws=DRAWS,seed=SEED,supported_draws=int(supported.sum()),joint_wins=wins,
                                   tied_best_draws=int(ties[1:,j].sum()),reconstruction_error=reconstruction,
                                   focus_k4='MATCH',freeze_commit=plan['freeze_commit']))
    out.mkdir(exist_ok=True)
    write(out/'ablation_vocal_strata.csv',result)
