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


STEM_MODELS = ('htdemucs', 'scnet_small', 'melband_kj')


def read_stem_distances(root, members, inputs, n_pairs):
    distances, clean_pins, arm_pins, recipes = {}, {}, {}, set()
    for ref, arms in inputs:
        path = mounted(root, ref, 'vocal_panel/distances.jsonl')
        status = json.loads(path.with_name('result.json').read_text())
        assert status['status']=='COMPLETE' and not status['failures'] and set(status['models'])==set(STEM_MODELS)
        seen = set()
        with path.open() as stream:
            for record in map(json.loads, stream):
                key, arm, model = record['row_id'], record['arm'], record['model']
                if arm not in arms:
                    continue
                assert model in STEM_MODELS and members[key]['source_id']==record['source_id'] and members[key]['vocal_label']=='vocal'
                assert clean_pins.setdefault(key, record['clean_sha'])==record['clean_sha']
                assert arm_pins.setdefault((key,arm), record['arm_sha'])==record['arm_sha']
                identity = (key, arm, model)
                point = (record['distance'], record['floor'])
                assert identity not in seen and all(map(math.isfinite, point))
                seen.add(identity)
                prior = distances.setdefault(identity, point)
                if not all(math.isclose(x, y, rel_tol=0, abs_tol=1e-10) for x,y in zip(prior, point)):
                    raise ValueError('Conflicting shared stem measurement '+str(identity))
                recipes.add(record['recipe'])
        assert len(seen)==n_pairs*len(arms)*len(STEM_MODELS)
    assert len(recipes)==1
    return distances


def recovery_fields(ratios, supported):
    good = supported & np.isfinite(ratios[1:])
    undefined = int((supported & ~good).sum())
    lo,hi = interval(ratios[1:][good]) if not undefined else (None,None)
    point = ratios[0] if np.isfinite(ratios[0]) else None
    return dict(undefined_den_on_supported_draws=undefined,recovery_gain=point,
                conditional_lo_recovery=lo,conditional_hi_recovery=hi,
                delta_r_pp=None if point is None else 100*point,
                lo_pp=None if lo is None else 100*lo,hi_pp=None if hi is None else 100*hi)


def source_curves(groups, scores, distances, arms, mix_metrics=('pq',)):
    curves = np.empty((len(groups),len(arms),len(mix_metrics)+len(STEM_MODELS)))
    for i,sid in enumerate(sorted(groups)):
        group = groups[sid]
        for j,name in enumerate(arms):
            curves[i,j,:len(mix_metrics)] = [math.fsum(scores[k,name][m] for k in group)/len(group) for m in mix_metrics]
            # Maximizing negative distance picks the closest control for each separator.
            curves[i,j,len(mix_metrics):] = [-math.fsum(distances[k,name,m][0] for k in group)/len(group) for m in STEM_MODELS]
    return curves


def stem_grid_rows(plan, groups, scores, distances, grid, sample, release, reference, stems, previous=None):
    from frozen_operating_k4_v35 import check_fields
    ids,arm = sorted(groups),plan['arm']
    n_pairs = sum(map(len, groups.values()))
    curves = source_curves(groups,scores,distances,[arm,*grid])
    s_minus_floor = np.array([[math.fsum(distances[k,'S',m][0]-distances[k,'S',m][1] for k in groups[sid])/len(groups[sid])
                              for m in STEM_MODELS] for sid in ids])
    fixed_knot, = [i for i,a in enumerate(grid) if a.rsplit('_w',1)[1]==arm.rsplit('_w',1)[1]]
    pq, roots, denominator, gains = e3_stem_draws(curves, s_minus_floor, sample, fixed_knot)
    reported = {(r['comparison'],r['model']): r for r in release['rows']}
    rows, masks = [], {}
    for mode,gain in gains.items():
        support = np.isfinite(gain).all(axis=1)
        keep = support[1:]
        wins = keep & (gain[1:]>0).all(axis=1)
        ratio = np.divide(gain,denominator,out=np.full_like(gain,np.nan),where=denominator>0)
        masks[mode] = (keep,wins,ratio)
        for j,model in enumerate(STEM_MODELS):
            row = dict(comparison=mode,model=model,arm=arm,reference=reference,n_sources=len(ids),n_pairs=n_pairs,
                       target_mix_pq=pq,point_supported=bool(support[0]),draws=len(sample),seed=SEED,
                       supported_draws=int(keep.sum()),missing_draws=int((~keep).sum()),all_three_closer_draws=int(wins.sum()))
            row.update(recovery_fields(ratio[:,j],keep))
            root_field = 'mean_e3_w_intervals' if reference=='E3' else 'mean_control_w_intervals'
            row[root_field] = json.dumps(roots) if mode=='matched_pq' else None
            row.update(freeze_commit=plan['freeze_commit'],c2_report_commit=release['commit'],original_stems=stems)
            old = reported[mode,model]
            assert old['source_ids'].split()==ids
            extra = []
            if mode=='matched_pq':
                intervals = json.loads(old['mean_crossing_intervals'])[reference]
                assert len(intervals)==len(roots)
                extra = [abs(x-y) for a,b in zip(intervals,roots) for x,y in zip(a,b)]
            elif previous is not None:
                for column,field in [('mean','recovery_gain'),('lo','conditional_lo_recovery'),('hi','conditional_hi_recovery')]:
                    value,prior = row[field],previous[model][column]
                    if value is None or prior=='':
                        extra.append(0. if value is None and prior=='' else math.inf)
                    else:
                        extra.append(abs(float(prior)-value))
            check_fields(row,old,('comparison','model','reference','n_sources','n_pairs','point_supported','draws','seed',
                         'supported_draws','missing_draws','all_three_closer_draws','undefined_den_on_supported_draws'),
                         ('target_mix_pq','recovery_gain','conditional_lo_recovery','conditional_hi_recovery'),extra)
            rows.append(row)
    return rows,masks


def joint_stem_rows(masks, check, common, source_ids):
    from frozen_operating_k4_v35 import check_fields
    expected = check['joint']
    first,second = expected['first_control'],expected['second_control']
    assert {first,second}==set(masks)
    first_support,first_wins,first_ratio = masks[first]['matched_pq']
    second_support,second_wins,second_ratio = masks[second]['matched_pq']
    assert len(first_support)==len(second_support)==common['draws']
    both = first_support & second_support
    row = dict(common,first_control=first,second_control=second,
               supported_draws=int(both.sum()),missing_draws=int((~both).sum()),
               all_three_closer_draws=int((both & first_wins & second_wins).sum()),
               draws_first_only=int((first_support & ~second_support).sum()),
               draws_second_only=int((second_support & ~first_support).sum()),
               draws_both=int(both.sum()),draws_neither=int((~first_support & ~second_support).sum()))
    check_fields(row,expected,('n_sources','n_pairs','draws','seed','first_control','second_control','supported_draws',
                 'missing_draws','all_three_closer_draws','draws_first_only','draws_second_only','draws_both','draws_neither'),
                 ('target_mix_pq',))
    counts_status = row['k4_status']
    minimum = np.minimum(first_ratio,second_ratio)
    published = {r['model']:r for r in check['joint_rows']}
    results = []
    for j,model in enumerate(STEM_MODELS):
        old = published[model]
        assert old['source_ids'].split()==source_ids
        result = dict(row,model=model,reference='joint',comparison='matched_pq',joint_counts_k4=counts_status)
        result.update(recovery_fields(minimum[:,j],both))
        check_fields(result,old,('model','reference','comparison','n_sources','n_pairs','draws','seed','supported_draws',
                     'missing_draws','all_three_closer_draws','undefined_den_on_supported_draws'),
                     ('target_mix_pq','recovery_gain','conditional_lo_recovery','conditional_hi_recovery'),
                     [row['max_abs_difference']])
        if counts_status!='MATCH':
            result['k4_status']='REVIEW'
        results.append(result)
    return results


def matched_song_masks(curves, selections):
    """Choose controls on the resampled panel, then compare all five endpoints for each original song."""
    from frozen_operating_k4_v35 import song_differences_at_panel_pq
    passed = np.zeros((len(selections),len(curves)),dtype=bool)
    supported = np.zeros(len(selections),dtype=bool)
    point_weights = None
    directions = np.ones(curves.shape[2]-1)
    for draw,indices in enumerate(selections):
        panel = curves[indices].mean(axis=0)
        _,weights,gains = song_differences_at_panel_pq(curves,panel=panel,directions=directions)
        if weights is None:
            continue
        supported[draw] = True
        passed[draw] = (gains>0).all(axis=1)
        if draw==0:
            point_weights = weights
    return supported,passed,point_weights


def verify_vocal_mix_source_counts(plan, groups, scores, distances, grids, sample, check, out):
    from frozen_operating_k4_v35 import check_fields
    ids = sorted(groups)
    n = len(ids)
    selections = np.vstack((np.arange(n),sample))
    report = check['report']
    metrics = ('mel_ssim','mmsnr',*STEM_MODELS)
    masks,weights,reported_flags,weight_errors = {},{},{},{}
    n_pairs = sum(map(len, groups.values()))
    target_pq = math.fsum(math.fsum(scores[k,plan['arm']]['pq'] for k in groups[s])/len(groups[s]) for s in ids)/n
    for name,grid in grids.items():
        curves = source_curves(groups,scores,distances,[plan['arm'],*grid],mix_metrics=('pq',*metrics[:2]))
        support,flags,point_weights = matched_song_masks(curves,selections)
        masks[name] = (support,flags)
        weights[name] = point_weights
        by_source = {r['source_id']:r for r in report['songs'] if r['control']==name}
        assert set(by_source)==set(ids) and all(int(by_source[s]['n_variants'])==len(groups[s]) for s in ids)
        bools = {'True': True, 'False': False}
        reported_flags[name] = np.array([bools[by_source[s]['point_supported']] and bools[by_source[s]['all_five']]
                                         for s in ids])
        errors = []
        for s in ids:
            row = by_source[s]
            if bools[row['point_supported']]!=bool(support[0]):
                errors.append(math.inf)
            elif point_weights is not None:
                errors.extend(abs(w-float(row['control_w_'+metric])) for w,metric in zip(point_weights,metrics))
        weight_errors[name] = errors
    first,second = 'no-prompt','no-vocal'
    masks['both'] = (masks[first][0] & masks[second][0],masks[first][1] & masks[second][1])
    reported_flags['both'] = reported_flags[first] & reported_flags[second]
    weight_errors['both'] = [*weight_errors[first],*weight_errors[second]]
    rows = []
    for name,(supported,flags) in masks.items():
        # Count each occurrence of a song in its draw, including repeated source IDs.
        totals = np.take_along_axis(flags,selections,axis=1).sum(axis=1)
        keep = supported[1:]
        lo,hi = interval(totals[1:][keep]/n)
        observed = int(totals[0]) if supported[0] else None
        winners = [sid for sid,won in zip(ids,flags[0]) if won]
        mismatches = int(np.count_nonzero(flags[0]!=reported_flags[name]))
        relevant = weights if name=='both' else {name:weights[name]}
        row = dict(control=name,comparison='matched_pq',outcome='all_five',arm=plan['arm'],
                   target_w=plan['weight'],freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'],
                   c2_report_commit=report['commit'],n_sources=n,n_pairs=n_pairs,target_panel_pq=target_pq,
                   point_supported=bool(supported[0]),observed_sources=observed,fraction=observed/n if observed is not None else None,
                   conditional_lo=lo,conditional_hi=hi,draws=len(sample),seed=SEED,supported_draws=int(keep.sum()),
                   missing_draws=int((~keep).sum()),observed_source_ids=' '.join(winners),
                   point_control_weights=json.dumps({k:dict(zip(metrics,v)) if v is not None else None for k,v in relevant.items()}),
                   source_flag_mismatches=mismatches)
        old = dict(report['rows'][name],target_panel_pq=report['target_pq'])
        old['observed_sources'] = int(old['observed_sources']) if old['observed_sources']!='' else None
        check_fields(row,old,('control','comparison','outcome','n_sources','n_pairs','observed_sources','draws',
                     'seed','supported_draws','missing_draws'),('target_panel_pq','fraction','conditional_lo','conditional_hi'),
                     weight_errors[name])
        if mismatches:
            row['k4_status']='REVIEW'
        rows.append(row)
    write(out/'frozen_vocal_mix_source_counts_k4.csv',rows)


def verify_e3_stems(spec, root, out):
    from scalar_k4_v34 import ARMS, read_component_batch, read_table
    members,plan,lock = spec['members'],spec['freeze'],spec['lock']
    scores = read_component_batch(root,spec['original'],lock,members,ARMS,expected_plan=spec['e3_plan'])
    scores.update(read_component_batch(root,plan['batch'],lock,members,plan['batch_arms'],expected_plan=plan['plan_id']))
    groups = defaultdict(list)
    for key,member in sorted(members.items()):
        if member['vocal_label']=='vocal':
            groups[member['source_id']].append(key)
    assert len(groups)==17 and all(len(group)==7 for group in groups.values())
    sample = np.random.Generator(np.random.PCG64(SEED)).integers(len(groups),size=(DRAWS,len(groups)))
    arm, ref = plan['arm'], spec['stems']
    out.mkdir(exist_ok=True)
    check = spec.get('vocal_mix_sources_k4') or spec.get('ablation_stems_k4')
    if not check:
        distances = read_stem_distances(root,members,[(ref,{'S',arm,*ARMS})],119)
        fixed_arm = 'IAD_SONIC_w'+arm.rsplit('_w',1)[1]
        previous = {r['model']:r for r in read_table(mounted(root,ref,'vocal_panel/vocal_paired.csv'))
                    if r['arm']==arm and r['reference_arm']==fixed_arm and r['metric']=='recovery_delta'}
        rows,_ = stem_grid_rows(plan,groups,scores,distances,ARMS,sample,spec['frozen_e3_stems_k4'],'E3',ref,previous)
        write(out/'frozen_e3_stems_k4.csv',rows)
        return
    grids = {}
    for control in check['controls']:
        family,batch = control['family'],control['ref']
        grid = [f'{family}_w{w:04d}' for w in (0,250,500,750,1000)]
        scores.update(read_component_batch(root,batch,lock,members,grid[1:],expected_plan=control['plan_id']))
        manifest = json.loads(mounted(root,batch,'batch_v34/result.json').read_text())
        aliases = {tuple(alias) for alias in manifest['pcm_aliases']}
        assert aliases=={(key,grid[0],ARMS[0]) for key in members}
        for key,alias,original in aliases:
            scores[key,alias] = scores[key,original]
        grids[control['name']] = grid
    ablation_ref = check['stems']
    control_arms = {'S'}.union(*grids.values())
    distances = read_stem_distances(root,members,[(ref,{'S',arm}),(ablation_ref,control_arms)],119)
    if spec.get('vocal_mix_sources_k4'):
        verify_vocal_mix_source_counts(plan,groups,scores,distances,grids,sample,check,out)
        return
    rows, masks = [], {}
    for control in check['controls']:
        name = control['name']
        part, masks[name] = stem_grid_rows(plan,groups,scores,distances,grids[name],sample,control['report'],
                                          control['reference'],ref)
        for row in part:
            row.update(control=name,control_stems=ablation_ref)
        rows.extend(part)
    common = dict(arm=arm,freeze_commit=plan['freeze_commit'],n_sources=len(groups),n_pairs=sum(map(len,groups.values())),
                  draws=len(sample),seed=SEED,target_mix_pq=rows[0]['target_mix_pq'],joint_report_commit=check['joint_commit'],
                  joint_report_sha256=check['joint_sha256'])
    joint = joint_stem_rows(masks,check,common,sorted(groups))
    write(out/'frozen_ablation_stems_k4.csv',rows)
    write(out/'frozen_ablation_stems_joint_k4.csv',joint)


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
