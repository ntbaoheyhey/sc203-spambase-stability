"""Measure the blend vocal reference at the frozen candidate's whole-mix PQ."""
import json
import math
from collections import defaultdict

import numpy as np

from blend_k4_v34 import mean_crossings, mix_stem_counts, vocal_matched_gains
from e0_focus_v34 import BLEND_ALPHA, blend_grid, write
from matched_power_v34 import METRICS, matched_fidelity
from scalar_k4_v34 import DRAWS, SEED, mounted


def interval(values):
    if not len(values):
        return None,None
    return tuple(float(x) for x in np.percentile(values,[2.5,97.5]))


def difference(left,right):
    if not np.array_equal(np.isfinite(left),np.isfinite(right)):
        return math.inf
    valid=np.isfinite(left)
    return np.max(np.abs(left[valid]-right[valid]),initial=0.)


def e3_stem_draws(curves, s_minus_floor, sample, fixed_knot):
    """Use the same source multiplicities for the PQ crossing, stem distances and normalization."""
    from iad_s_k4_v34 import match_one, strength_intervals
    n=len(curves)
    counts=np.vstack([np.ones(n),np.column_stack([(sample==i).sum(axis=1) for i in range(n)])])
    means=(counts@curves.reshape(n,-1)/n).reshape(-1,*curves.shape[1:])
    denominator=counts@s_minus_floor/n
    target,control=means[:,0],means[:,1:]
    matched=np.array([match_one(t,c) for t,c in zip(target,control)])
    fixed=target[:,1:]-control[:,fixed_knot,1:]
    roots=strength_intervals(target[0,0],control[0])
    return target[0,0],roots,denominator,{'matched_pq':matched,'same_w':fixed}


def verify_e3_stems(spec,root,out):
    from frozen_operating_k4_v35 import check_fields
    from scalar_k4_v34 import ARMS, read_component_batch, read_table

    members,plan=spec['members'],spec['freeze']
    arm=plan['arm']
    scores=read_component_batch(root,spec['original'],spec['lock'],members,ARMS,expected_plan=spec['e3_plan'])
    scores.update(read_component_batch(root,plan['batch'],spec['lock'],members,plan['batch_arms'],expected_plan=plan['plan_id']))
    groups=defaultdict(list)
    for key,m in sorted(members.items()):
        if m['vocal_label']=='vocal':
            groups[m['source_id']].append(key)
    ids=sorted(groups)
    assert len(ids)==17 and all(len(g)==7 for g in groups.values())
    models=('htdemucs','scnet_small','melband_kj')
    needed={'S',arm,*ARMS}
    ref=spec['stems']
    path=mounted(root,ref,'vocal_panel/distances.jsonl')
    status=json.loads(path.with_name('result.json').read_text())
    assert status['status']=='COMPLETE' and not status['failures'] and set(status['models'])==set(models)
    distances,clean_pins,arm_pins,recipes={},{},{},set()
    with path.open() as stream:
        for r in map(json.loads,stream):
            key,a,model=r['row_id'],r['arm'],r['model']
            if a not in needed:
                continue
            assert model in models and members[key]['source_id']==r['source_id'] and members[key]['vocal_label']=='vocal'
            assert clean_pins.setdefault(key,r['clean_sha'])==r['clean_sha']
            assert arm_pins.setdefault((key,a),r['arm_sha'])==r['arm_sha']
            assert (key,a,model) not in distances and all(math.isfinite(r[k]) for k in ('distance','floor'))
            distances[key,a,model]=(r['distance'],r['floor'])
            recipes.add(r['recipe'])
    assert len(recipes)==1 and len(distances)==119*len(needed)*len(models)
    curves=np.empty((len(ids),1+len(ARMS),1+len(models)))
    s_minus_floor=np.empty((len(ids),len(models)))
    for i,sid in enumerate(ids):
        g=groups[sid]
        for j,a in enumerate([arm,*ARMS]):
            curves[i,j,0]=math.fsum(scores[k,a]['pq'] for k in g)/len(g)
            curves[i,j,1:]=[-math.fsum(distances[k,a,m][0] for k in g)/len(g) for m in models]
        s_minus_floor[i]=[math.fsum(distances[k,'S',m][0]-distances[k,'S',m][1] for k in g)/len(g) for m in models]
    fixed_arm='IAD_SONIC_w'+arm.rsplit('_w',1)[1]
    sample=np.random.Generator(np.random.PCG64(SEED)).integers(len(ids),size=(DRAWS,len(ids)))
    pq,roots,den,gains=e3_stem_draws(curves,s_minus_floor,sample,ARMS.index(fixed_arm))
    release=spec['frozen_e3_stems_k4']
    reported={(r['comparison'],r['model']):r for r in release['rows']}
    previous={r['model']:r for r in read_table(path.with_name('vocal_paired.csv'))
              if r['arm']==arm and r['reference_arm']==fixed_arm and r['metric']=='recovery_delta'}
    rows=[]
    for mode,gain in gains.items():
        supported=np.isfinite(gain).all(axis=1)
        keep=supported[1:]
        wins=int((keep & (gain[1:]>0).all(axis=1)).sum())
        ratio=np.divide(gain,den,out=np.full_like(gain,np.nan),where=den>0.)
        for j,model in enumerate(models):
            good=keep & np.isfinite(ratio[1:,j])
            undefined=int((keep & ~good).sum())
            lo,hi=interval(ratio[1:,j][good]) if not undefined else (None,None)
            point=ratio[0,j] if np.isfinite(ratio[0,j]) else None
            row=dict(comparison=mode,model=model,arm=arm,reference='E3',n_sources=len(ids),n_pairs=119,
                     target_mix_pq=pq,point_supported=bool(supported[0]),draws=DRAWS,seed=SEED,
                     supported_draws=int(keep.sum()),missing_draws=int((~keep).sum()),all_three_closer_draws=wins,
                     undefined_den_on_supported_draws=undefined,recovery_gain=point,
                     conditional_lo_recovery=lo,conditional_hi_recovery=hi,
                     delta_r_pp=None if point is None else 100*point,
                     lo_pp=None if lo is None else 100*lo,hi_pp=None if hi is None else 100*hi,
                     mean_e3_w_intervals=json.dumps(roots) if mode=='matched_pq' else None,
                     freeze_commit=plan['freeze_commit'],c2_report_commit=release['commit'],original_stems=ref)
            old=reported[mode,model]
            assert old['source_ids'].split()==ids
            extra=[]
            if mode=='same_w':
                fixed=previous[model]
                for column,field in [('mean','recovery_gain'),('lo','conditional_lo_recovery'),('hi','conditional_hi_recovery')]:
                    value,prior=row[field],fixed[column]
                    if value is None or prior=='':
                        extra.append(0. if value is None and prior=='' else math.inf)
                    else:
                        extra.append(abs(float(prior)-value))
            else:
                intervals=json.loads(old['mean_crossing_intervals'])['E3']
                assert len(intervals)==len(roots)
                extra=[abs(x-y) for a,b in zip(intervals,roots) for x,y in zip(a,b)]
            check_fields(row,old,('comparison','model','n_sources','n_pairs','point_supported','draws','seed',
                         'supported_draws','missing_draws','all_three_closer_draws','undefined_den_on_supported_draws'),
                         ('target_mix_pq','recovery_gain','conditional_lo_recovery','conditional_hi_recovery'),extra)
            rows.append(row)
    out.mkdir(exist_ok=True)
    write(out/'frozen_e3_stems_k4.csv',rows)


def summarize(spec,scores,out):
    plan=spec['frozen_vocal_controls']
    arm,models=plan['arm'],plan['models']
    grid=blend_grid(spec)
    assert len(grid)==16 and grid[0]=='S' and all(plan['alpha'][a]==BLEND_ALPHA[a] for a in grid)
    groups=defaultdict(list)
    for key,member in sorted(spec['rows'].items()):
        if member['vocal_label']=='vocal':
            groups[member['source_id']].append(key)
    ids=sorted(groups)
    n=len(ids)
    assert n==17 and all(len(keys)==7 for keys in groups.values()) and len(models)==3
    stems={(k,a,m):(d,f) for k,a,m,d,f in plan['distances']}
    old_stems={(sid,a,m):(d,f) for sid,a,m,d,f in plan['published_stems']}
    old_pq={(sid,a):v for sid,a,v in plan['published_pq']}
    curves=np.empty((n,1+len(grid),1+len(models)))
    prior=np.empty_like(curves)
    floors=np.empty((n,len(models)))
    old_floors=np.empty_like(floors)
    mix=np.empty((n,1+len(grid),len(METRICS)))
    fixed=np.empty((n,2))
    for i,sid in enumerate(ids):
        keys=groups[sid]
        for j,name in enumerate([arm,*grid]):
            # Column zero carries the target mix PQ and the observed S stems as the reference for recovery.
            stem_arm='S' if j==0 else name
            mix[i,j]=[math.fsum(scores[k,name][m] for k in keys)/len(keys) for m in METRICS]
            curves[i,j,0]=mix[i,j,0]
            curves[i,j,1:]=[-math.fsum(stems[k,stem_arm,m][0] for k in keys)/len(keys) for m in models]
            prior[i,j,0]=old_pq[sid,name]
            prior[i,j,1:]=[-old_stems[sid,stem_arm,m][0] for m in models]
        floors[i]=[math.fsum(stems[k,'S',m][1] for k in keys)/len(keys) for m in models]
        old_floors[i]=[old_stems[sid,'S',m][1] for m in models]
        fixed[i]=[math.fsum(scores[k,'DFT0_SONIC'][m] for k in keys)/len(keys) for m in METRICS[1:]]
    assert all(np.isfinite(a).all() for a in (curves,prior,floors,old_floors,mix,fixed))
    sample=np.random.default_rng(SEED).integers(n,size=(DRAWS,n))
    counts=np.vstack([np.ones(n),np.column_stack([(sample==i).sum(axis=1) for i in range(n)])])
    means=(counts@curves.reshape(n,-1)/n).reshape(-1,*curves.shape[1:])
    gap,den,ratio,support=vocal_matched_gains(means,counts@floors/n)
    s_distance=-means[:,1,1:]
    matched=s_distance+gap
    gain,recovery=-gap,-ratio
    # Rebuild the crossings independently from the published per-source measurements.
    legacy=np.concatenate((prior.mean(axis=0,keepdims=True),prior[sample].mean(axis=1)))
    legacy_floor=np.vstack((old_floors.mean(axis=0),old_floors[sample].mean(axis=1)))
    legacy_gap=matched_fidelity(legacy[:,0],legacy[:,1:])
    legacy_s=-legacy[:,1,1:]
    legacy_den=legacy_s-legacy_floor
    legacy_match=legacy_s+legacy_gap
    legacy_ratio=np.divide(-legacy_gap,legacy_den,out=np.full_like(legacy_gap,np.nan),where=legacy_den>0)
    error=max(difference(matched,legacy_match),difference(den,legacy_den),difference(recovery,legacy_ratio),
              difference(means[:,0,0],legacy[:,0,0]),difference(curves,prior),difference(floors,old_floors))
    mix_means=mix[sample].mean(axis=1)
    mix_gap=matched_fidelity(mix_means[:,0],mix_means[:,1:])
    mix_support=np.isfinite(mix_gap).all(axis=1)
    mix_pass=mix_support & (mix_gap>0).all(axis=1) & (mix_means[:,0,1:]>fixed[sample].mean(axis=1)).all(axis=1)
    checked=(error<=1e-10 and np.array_equal(mix_support,support[1:])
             and int(mix_pass.sum())==plan['published_mix_wins'] and int(mix_support.sum())==plan['published_support']
             and abs(means[0,0,0]-plan['published_target_pq'])<=1e-10)
    rows=[]
    valid=support[1:]
    for j,model in enumerate(models):
        roots,best,_=mean_crossings(means[0,0],means[0,1:],grid,j+1)
        distance_lo,distance_hi=interval(matched[1:,j][valid])
        gain_lo,gain_hi=interval(gain[1:,j][valid])
        undefined=int(np.count_nonzero(valid & (den[1:,j]<=0)))
        ratio_lo,ratio_hi=interval(recovery[1:,j][valid]) if not undefined else (None,None)
        rows.append(dict(scope='vocal_panel',target_arm=arm,reference='BLEND_AT_MATCHED_PQ',model=model,
            n_sources=n,n_pairs=sum(map(len,groups.values())),nodes=len(grid),target_mix_pq=means[0,0,0],
            point_supported=bool(support[0]),alpha_intervals=json.dumps(roots),strongest_alpha_intervals=json.dumps(best),
            s_distance=s_distance[0,j],floor=s_distance[0,j]-den[0,j],denominator=den[0,j],
            blend_distance=matched[0,j] if support[0] else None,conditional_lo_distance=distance_lo,
            conditional_hi_distance=distance_hi,gain_over_s=gain[0,j] if support[0] else None,
            conditional_lo_gain=gain_lo,conditional_hi_gain=gain_hi,
            blend_recovery=recovery[0,j] if support[0] and den[0,j]>0 else None,
            conditional_lo_recovery=ratio_lo,conditional_hi_recovery=ratio_hi,
            draws=DRAWS,seed=SEED,supported_draws=int(valid.sum()),missing_draws=DRAWS-int(valid.sum()),
            undefined_den_on_supported_draws=undefined,mix_joint_wins=int(mix_pass.sum()),
            max_abs_difference=error if math.isfinite(error) else None,k4_status='MATCH' if checked else 'REVIEW'))
    out.mkdir(exist_ok=True)
    write(out/'frozen_vocal_controls.csv',rows)
    np.savez_compressed(out/'frozen_vocal_draws.npz',arm=arm,freeze_commit=plan['freeze_commit'],
        checkpoint_sha256=plan['checkpoint_sha256'],recipe=plan['recipe'],split_lock=spec['lock'],seed=SEED,
        ids=ids,models=models,grid=grid,sample=sample,curves=curves,floors=floors,mix=mix,fixed=fixed,
        support=support,matched_distance=matched,s_distance=s_distance,denominator=den,mix_pass=mix_pass,
        k4_status=rows[0]['k4_status'])


def pair_target(plan,root,out):
    """Join the measured frozen stems to the privately retained reference draws."""
    with np.load(mounted(root,plan['control_ref'],'devfit32/frozen_vocal_draws.npz'),allow_pickle=False) as archive:
        cache={k:archive[k] for k in archive.files}
    for field in ('arm','checkpoint_sha256','freeze_commit','split_lock'):
        if str(cache[field])!=plan[field]:
            raise ValueError('Different frozen vocal reference: '+field)
    if int(cache['seed'])!=SEED or str(cache['k4_status'])!='MATCH':
        raise ValueError('The reference draws must match their original inputs')
    ids,models=cache['ids'].tolist(),cache['models'].tolist()
    groups=defaultdict(list)
    for key,(sid,_,_) in sorted(plan['pins'].items()):
        groups[sid].append(key)
    assert ids==sorted(groups) and len(ids)==17 and all(len(keys)==7 for keys in groups.values())
    scores={}
    for ref in plan['target_refs']:
        with mounted(root,ref,'vocal_panel/distances.jsonl').open() as stream:
            for line in stream:
                r=json.loads(line)
                if r['arm']!=plan['arm']:
                    continue
                key,model=r['row_id'],r['model']
                if model not in models or r['recipe']!=str(cache['recipe']) or (
                        r['source_id'],r['clean_sha'],r['arm_sha'])!=tuple(plan['pins'][key]):
                    raise ValueError('Target distance differs in source, waveform or separator')
                value=r['distance']
                if value is not None:
                    if not math.isfinite(value) or scores.setdefault((key,model),value)!=value:
                        raise ValueError('Conflicting target distance for '+key+' and '+model)
    target=np.full((len(ids),len(models)),np.nan)
    sources=[]
    for i,sid in enumerate(ids):
        for j,model in enumerate(models):
            measured=[scores[k,model] for k in groups[sid] if (k,model) in scores]
            if len(measured)==7:
                target[i,j]=math.fsum(measured)/7
            sources.append(dict(source_id=sid,arm=plan['arm'],model=model,n_scored=len(measured),n_eligible=7,
                                candidate_distance=target[i,j] if len(measured)==7 else None))
    out.mkdir(exist_ok=True)
    write(out/'frozen_vocal_sources.csv',sources)
    use=np.isfinite(target).all(axis=1)
    n=int(use.sum())
    meta=dict(scope='vocal_panel',arm=plan['arm'],target_sources=17,target_pairs=119,n_sources=n,n_pairs=7*n,
              source_ids=' '.join(sid for sid,keep in zip(ids,use) if keep),seed=SEED,draws=DRAWS if n>=2 else 0,
              coverage='FULL' if n==17 else 'PARTIAL')
    if n<2:
        pending=dict(meta,k4_status='INSUFFICIENT_COMMON_SOURCES')
        write(out/'frozen_vocal_paired.csv',[dict(pending,model=m) for m in models])
        write(out/'frozen_mix_vocal_joint.csv',[pending])
        return
    curves=cache['curves'][use].copy()
    candidate=target[use]
    floors=cache['floors'][use]
    if n==17:
        sample=cache['sample']
        valid=cache['support']
        blend=cache['matched_distance']
        s=cache['s_distance']
        denominator=cache['denominator']
    else:
        # A completed subset has its own target PQ and crossings on its own shared source draws.
        sample=np.random.default_rng(SEED).integers(n,size=(DRAWS,n))
        primary=np.concatenate((curves.mean(axis=0,keepdims=True),curves[sample].mean(axis=1)))
        gap=matched_fidelity(primary[:,0],primary[:,1:])
        valid=np.isfinite(gap).all(axis=1)
        s=-primary[:,1,1:]
        blend=s+gap
        denominator=s-np.vstack((floors.mean(axis=0),floors[sample].mean(axis=1)))
    target_d=np.vstack((candidate.mean(axis=0),candidate[sample].mean(axis=1)))
    gain=blend-target_d
    gain_r=np.divide(gain,denominator,out=np.full_like(gain,np.nan),where=denominator>0)
    absolute_r=np.divide(s-target_d,denominator,out=np.full_like(gain,np.nan),where=denominator>0)
    # Independent K4 starts from the source curves and the actual candidate distances.
    curves[:,0,1:]=-candidate
    counts=np.vstack([np.ones(n),np.column_stack([(sample==i).sum(axis=1) for i in range(n)])])
    means=(counts@curves.reshape(n,-1)/n).reshape(-1,*curves.shape[1:])
    checked_gain,checked_den,checked_ratio,checked_valid=vocal_matched_gains(means,counts@floors/n)
    error=max(difference(gain,checked_gain),difference(denominator,checked_den),difference(gain_r,checked_ratio))
    joint=mix_stem_counts(cache['mix'][use],cache['fixed'][use],curves,sample,checked_gain[1:],checked_valid[1:])
    checked=(np.array_equal(valid,checked_valid) and error<=1e-10 and joint['draw_mismatches']==0)
    if n==17:
        checked=checked and joint['mix_wins']==int(cache['mix_pass'].sum())
    common=dict(meta,target_mix_pq=means[0,0,0],point_supported=bool(valid[0]),
                supported_draws=int(valid[1:].sum()),missing_draws=int((~valid[1:]).sum()),
                all_three_closer_draws=joint['stem_wins'],max_abs_difference=error if math.isfinite(error) else None,
                k4_status='MATCH' if checked else 'REVIEW')
    rows=[]
    for j,model in enumerate(models):
        ok=valid[1:]
        bad=int((ok & (denominator[1:,j]<=0)).sum())
        lo,hi=interval(gain[1:,j][ok])
        rlo,rhi=interval(gain_r[1:,j][ok]) if bad==0 else (None,None)
        alo,ahi=interval(absolute_r[1:,j]) if np.all(denominator[1:,j]>0) else (None,None)
        rows.append(dict(common,model=model,candidate_distance=target_d[0,j],s_distance=s[0,j],
            floor=s[0,j]-denominator[0,j],denominator=denominator[0,j],
            candidate_recovery=absolute_r[0,j] if denominator[0,j]>0 else None,lo_candidate_recovery=alo,hi_candidate_recovery=ahi,
            matched_blend_distance=blend[0,j] if valid[0] else None,distance_gain=gain[0,j] if valid[0] else None,
            conditional_lo_distance=lo,conditional_hi_distance=hi,
            recovery_gain=gain_r[0,j] if valid[0] and denominator[0,j]>0 else None,
            conditional_lo_recovery=rlo,conditional_hi_recovery=rhi,undefined_den_on_supported_draws=bad))
    write(out/'frozen_vocal_paired.csv',rows)
    write(out/'frozen_mix_vocal_joint.csv',[dict(common,**joint)])
