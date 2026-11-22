"""Independent PQ/fast check of the point frozen in C2-147, from per-variant observations."""
import json
import math
from collections import defaultdict

import numpy as np

from blend_k4_v34 import mean_crossings
from e0_focus_v34 import write
from iad_s_k4_v34 import match_one
from scalar_k4_v34 import DRAWS, METRICS, SEED, locked_focus


def check_fields(result, published, exact, numeric, errors=(), *, tolerance=1e-10):
    agrees = all(str(result[k]) == str(published.get(k)) for k in exact)
    distances = list(errors)
    for key in numeric:
        value, old = result[key], published.get(key)
        if value is None or old in ('',None):
            agrees &= value is None and old in ('',None)
        else:
            distances.append(abs(float(value)-float(old)))
    error = max(distances, default=0.)
    result.update(max_abs_difference=error, k4_status='MATCH' if agrees and all(math.isfinite(d) for d in distances) and error<=tolerance else 'REVIEW')


def bounds(values):
    if not len(values):
        return None,None
    return tuple(np.percentile(values,[2.5,97.5]))


def verify_e3_reference(spec, root, out):
    from blend_k4_v34 import panel_means
    from iad_s_k4_v34 import strength_intervals
    from scalar_k4_v34 import ARMS, read_component_batch

    members, plan, old = spec['members'], spec['frozen_e3_k4'], spec['reported']
    assert spec['e3_grid']==ARMS
    raw = read_component_batch(root,spec['original'],spec['lock'],members,ARMS,expected_plan=spec['e3_plan'])
    raw.update(read_component_batch(root,plan['batch'],spec['lock'],members,plan['batch_arms'],expected_plan=plan['plan_id']))
    _, focus = locked_focus(members)
    means,n = panel_means(focus,members,raw,[plan['arm']])
    assert (n,len(focus))==(28,140)
    target,curve = means[:,-1],means[:,:-1]
    gaps = np.asarray([match_one(t,c) for t,c in zip(target,curve)])
    supported = np.isfinite(gaps[1:]).all(axis=1)
    wins = int((supported & (gaps[1:]>0).all(axis=1)).sum())
    roots = strength_intervals(target[0,0],curve[0])
    previous_roots = old['mean_crossings_e3_w']
    root_errors = [abs(a-b) for pair,previous in zip(roots,previous_roots) for a,b in zip(pair,previous)]
    rows = []
    for j, metric in enumerate(METRICS[1:]):
        lo,hi = bounds(gaps[1:,j][supported])
        row = dict(scope='FOCUS_union',arm=plan['arm'],reference='E3_matched_PQ',metric=metric,
                   n_sources=n,n_pairs=len(focus),seed=SEED,draws=len(supported),target_pq=target[0,0],
                   mean_e3_w_intervals=json.dumps(roots),supported_draws=int(supported.sum()),
                   missing_crossings=int((~supported).sum()),joint_fidelity_wins=wins,
                   delta=float(gaps[0,j]) if roots else None,conditional_lo=lo,conditional_hi=hi,
                   freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'],
                   c3_source_commit=plan['published_commit'],c2_result_sha256=spec['report_sha256'],
                   candidate_ref=plan['batch'],candidate_plan=plan['plan_id'],e3_ref=spec['original'],e3_plan=spec['e3_plan'])
        check_fields(row,dict(old,**old[metric]),
                     ('n_sources','n_pairs','seed','draws','supported_draws','missing_crossings','joint_fidelity_wins'),
                     ('target_pq','delta','conditional_lo','conditional_hi'),root_errors)
        if len(roots)!=len(previous_roots):
            row['k4_status']='REVIEW'
        rows.append(row)
    out.mkdir(exist_ok=True)
    write(out/'frozen_e3_reference_k4.csv',rows)


def endpoint_crossing_check(target_pq, curve, column, reported):
    """Rebuild the mean-curve roots and their endpoint-specific maxima from scalar segments."""
    from iad_s_k4_v34 import crossing_segments
    segments = {}
    for i,left,right in crossing_segments(target_pq,curve):
        lo,hi = (i+left)/(len(curve)-1),(i+right)/(len(curve)-1)
        start,stop = curve[i:i+2,column]
        segments[lo,hi] = (start+left*(stop-start),start+right*(stop-start))
    plateaus = [(lo,hi) for lo,hi in segments if lo<hi]
    intervals = sorted((lo,hi) for lo,hi in segments if lo<hi or not any(a<=lo<=b for a,b in plateaus))
    best = max((max(pair) for pair in segments.values()),default=None)
    strongest, measured = set(), []
    for lo,hi in intervals:
        low_value,high_value = segments[lo,hi]
        low_wins,high_wins = abs(low_value-best)<=1e-12,abs(high_value-best)<=1e-12
        measured.append((lo,hi,low_value,high_value,bool(low_wins or high_wins)))
        if low_wins or high_wins:
            strongest.add((lo if low_wins else hi,hi if high_wins else lo))
    prior = sorted(reported,key=lambda r:(r['w_lo'],r['w_hi']))
    structure = len(prior)==len(measured)
    errors = []
    fields = ('w_lo','w_hi','fidelity_at_w_lo','fidelity_at_w_hi')
    for values,old in zip(measured,prior):
        structure &= values[-1]==old['attains_maximum']
        errors.extend(abs(v-float(old[k])) for v,k in zip(values[:4],fields))
    return sorted(strongest),structure,errors


def matched_ablation_rows(means, prefix, family, published, *, verify_crossings=False):
    """Check every crossing on each draw, including draws whose mean-curve counterpart is absent."""
    from iad_s_k4_v34 import strength_intervals

    target, curve = means[:,0], means[:,1:]
    differences = np.asarray([match_one(t,c) for t,c in zip(target,curve)])
    keep = np.isfinite(differences[1:]).all(axis=1)
    wins = int((keep & (differences[1:]>0).all(axis=1)).sum())
    roots = strength_intervals(target[0,0],curve[0])
    matched_ref = family+'_AT_MATCHED_PQ'
    rows = []
    counts = ('n_sources','n_pairs','seed','draws','status','coverage')
    for j,metric in enumerate(METRICS[1:]):
        lo,hi = bounds(differences[1:,j][keep])
        row = dict(prefix,reference=matched_ref,metric=metric,status='SUPPORTED' if roots else 'OUTSIDE_SUPPORT',
                   mean_delta=float(differences[0,j]) if roots else None,conditional_lo=lo,conditional_hi=hi,
                   target_pq=target[0,0],mean_w_intervals=json.dumps(roots),supported_draws=int(keep.sum()),
                   undefined_draws=int((~keep).sum()),joint_wins=wins)
        old = published[matched_ref,metric]
        exact = counts+('supported_draws','undefined_draws','joint_wins')
        structure, errors = True, []
        if verify_crossings:
            best,structure,errors = endpoint_crossing_check(target[0,0],curve[0],j+1,json.loads(old['mean_control_crossings']))
            row.update(strongest_w_intervals=json.dumps(best),joint_supported_draws=int(keep.sum()),
                       crossing_check='MATCH' if structure and max(errors,default=0.)<=1e-10 else 'REVIEW')
            exact += ('scope','label','arm','reference','metric','target_sources','target_pairs','grid_points','joint_supported_draws')
        check_fields(row,old,exact,('mean_delta','conditional_lo','conditional_hi','target_pq'),errors)
        if not structure:
            row['k4_status']='REVIEW'
        rows.append(row)
    return rows


def ablation_rows(means, prefix, family, published):
    rows = matched_ablation_rows(means,prefix,family,published)
    target,curve = means[:,0],means[:,1:]
    counts = ('n_sources','n_pairs','seed','draws','status','coverage')
    strength = prefix['arm'].rsplit('_w',1)[1]
    grid_strengths = (0,250,500,750,1000)
    same_w = family+'_w'+strength
    fixed = target[:,0]-curve[:,grid_strengths.index(int(strength)),0]
    lo,hi = bounds(fixed[1:])
    row = dict(prefix,reference=same_w,metric='pq',status='FULL',mean_delta=fixed[0],lo=lo,hi=hi)
    check_fields(row,published[same_w,'pq'],counts,('mean_delta','lo','hi'))
    return [*rows,row]


def song_differences_at_panel_pq(values, *, panel=None, directions=(1,1,-1)):
    """Apply each endpoint's strongest panel crossing to every song; ties keep the lowest w."""
    from iad_s_k4_v34 import crossing_segments

    if not np.isfinite(values).all():
        raise ValueError('Incomplete paired source grid')
    if panel is None:
        panel=values.mean(axis=0)
    if len(directions)!=values.shape[2]-1:
        raise ValueError('Expected one comparison direction for each endpoint')
    target,curve=panel[0],panel[1:]
    roots=sorted({(i,f) for i,lo,hi in crossing_segments(target[0],curve) for f in (lo,hi)})
    if not roots:
        return target[0],None,None
    scores=np.array([(1-f)*curve[i,1:]+f*curve[i+1,1:] for i,f in roots])
    selected=np.argmax(scores*np.asarray(directions),axis=0)
    weights=[];differences=[]
    for j,index in enumerate(selected,start=1):
        i,f=roots[index]
        weights.append((i+f)/(len(curve)-1))
        control=(1-f)*values[:,i+1,j]+f*values[:,i+2,j]
        differences.append(values[:,0,j]-control)
    return target[0],weights,np.column_stack(differences)


def verify_source_counts(raw,members,focus,target,grid,report):
    groups=defaultdict(list)
    for key in sorted(focus):
        groups[members[key]['source_id']].append(key)
    ids=sorted(groups)
    metrics=(*METRICS,'lsd')
    values=np.array([[[math.fsum(raw[key,arm][m] for key in groups[sid])/len(groups[sid])
                       for m in metrics] for arm in [target,*grid]] for sid in ids])
    pq,weights,delta=song_differences_at_panel_pq(values)
    family=grid[0].rsplit('_w',1)[0]
    previous=report['controls'][family]
    old={r['source_id']:r for r in previous['rows']}
    assert set(old)==set(ids) and (len(ids),len(focus))==(28,140)
    assert all(int(old[s]['n_variants'])==len(groups[s]) for s in ids)
    row=dict(scope='FOCUS_union',arm=target,reference=family,n_sources=len(ids),n_pairs=len(focus),
             target_pq=pq,c2_report_commit=report['commit'])
    if delta is None:
        return dict(row,status='NO_PANEL_PQ_CROSSING',both_higher_sources=None,lower_lsd_sources=None,k4_status='REVIEW')
    prior_deltas=np.array([[float(old[s]['delta_'+m]) for m in metrics[1:]] for s in ids])
    prior_weights=np.array([[float(old[s]['control_w_'+m]) for m in metrics[1:]] for s in ids])
    both=int(np.all(delta[:,:2]>0,axis=1).sum())
    lower_lsd=int((delta[:,2]<0).sum())
    mismatched=int(np.any(np.sign(delta)!=np.sign(prior_deltas),axis=1).sum())
    error=max(abs(pq-previous['target_pq']),np.max(np.abs(delta-prior_deltas)),
              np.max(np.abs(np.asarray(weights)-prior_weights)))
    agrees=(both==previous['both'] and lower_lsd==previous['lower_lsd'] and mismatched==0 and error<=1e-10)
    return dict(row,status='SUPPORTED',both_higher_sources=both,lower_lsd_sources=lower_lsd,
                sign_mismatched_sources=mismatched,max_abs_difference=error,k4_status='MATCH' if agrees else 'REVIEW')


def spectral_adjustment_rows(means, grid, prefix, report, *, metrics=('kl','lsd')):
    """Difference of matched and fixed deltas on the same source draw, in native metric units."""
    from iad_s_k4_v34 import strength_intervals

    units = {'kl':'raw_KL','lsd':'dB','visqol':'MOS-LQO'}
    directions = np.array([1 if metric=='visqol' else -1 for metric in metrics])
    suffix = prefix['arm'].rsplit('_w',1)[1]
    fixed_index, = (i for i,a in enumerate(grid,1) if a.endswith('_w'+suffix))
    fixed = means[:,0,1:] - means[:,fixed_index,1:]
    # Higher utility means higher ViSQOL or a lower spectral error.
    utility = means.copy()
    utility[:,:,1:] *= directions
    matched = directions*np.array([match_one(draw[0],draw[1:]) for draw in utility])
    target_pq,weights,_ = song_differences_at_panel_pq(means[:1],directions=directions)
    roots = strength_intervals(target_pq,means[0,1:])
    published = {(r['metric'],r['comparison']):r for r in report['rows'] if r['control']==prefix['control']}
    rows = []
    for j,metric in enumerate(metrics):
        keep = np.isfinite(matched[1:,j])
        fixed_lo,fixed_hi = bounds(fixed[1:,j])
        matched_lo,matched_hi = bounds(matched[1:,j][keep])
        change = matched[:,j] - fixed[:,j]
        change_lo,change_hi = bounds(change[1:][keep])
        point = weights is not None
        row = dict(prefix, metric=metric, unit=units[metric],
                   comparison='matched_panel_pq',target_w=int(suffix)/1000,target_panel_pq=target_pq,
                   fixed_w=int(suffix)/1000, control_w=weights[j] if point else None,
                   mean_pq_crossings=json.dumps(roots),point_supported=point,
                   fixed_delta=fixed[0,j],fixed_lo=fixed_lo,fixed_hi=fixed_hi,
                   matched_delta=matched[0,j] if point else None,matched_lo=matched_lo,matched_hi=matched_hi,
                   match_minus_fixed=change[0] if point else None,match_minus_fixed_lo=change_lo,match_minus_fixed_hi=change_hi,
                   supported_draws=int(keep.sum()),missing_crossings=int((~keep).sum()),
                   favorable_draws=int((directions[j]*matched[1:,j][keep]>0).sum()),report_commit=report['commit'])
        old_fixed = published[metric,'same_w']
        old_match = published[metric,'matched_panel_pq']
        old = dict(old_match, fixed_w=old_fixed['control_w'],fixed_delta=old_fixed['delta'],
                   fixed_lo=old_fixed['lo'],fixed_hi=old_fixed['hi'],matched_delta=old_match['delta'],
                   matched_lo=old_match['lo'],matched_hi=old_match['hi'])
        check_fields(row,old,('scope','control','metric','unit','comparison','n_sources','n_pairs','seed','draws',
                              'supported_draws','missing_crossings','favorable_draws'),
                     ('target_w','target_panel_pq','fixed_w','control_w','fixed_delta','fixed_lo','fixed_hi',
                      'matched_delta','matched_lo','matched_hi','match_minus_fixed','match_minus_fixed_lo','match_minus_fixed_hi'))
        rows.append(row)
    return rows


def verify_visqol_adjustment(spec,scores,out):
    from blend_k4_v34 import panel_means
    plan = spec['visqol_adjustment_k4']
    members = spec['rows']
    _,focus = locked_focus(members)
    rows = []
    for control in spec['controls']:
        grid = [f"{control['family']}_w{w:04d}" for w in (0,250,500,750,1000)]
        means,n = panel_means(focus,members,scores,grid,candidates=[plan['arm']],metrics=('pq','visqol'))
        assert (n,len(focus),len(means))==(28,140,DRAWS+1)
        prefix = dict(scope='FOCUS_union',coverage='FULL',arm=plan['arm'],control=control['name'],
                      n_sources=n,n_pairs=len(focus),seed=SEED,draws=DRAWS,split_lock=spec['lock'],
                      freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'])
        rows.extend(spectral_adjustment_rows(means,grid,prefix,plan['report'],metrics=('visqol',)))
    out.mkdir(exist_ok=True)
    write(out/'frozen_visqol_pq_adjust_k4.csv',rows)


def verify_ablation_references(spec, root, out):
    from blend_k4_v34 import panel_means
    from scalar_k4_v34 import ARMS, mounted, read_component_batch, read_table

    members,plan,lock = spec['members'],spec['frozen_ablation_k4'],spec['lock']
    target = plan['arm']
    raw = read_component_batch(root,spec['original'],lock,members,ARMS,expected_plan=spec['e3_plan'])
    raw.update(read_component_batch(root,plan['batch'],lock,members,plan['batch_arms'],expected_plan=plan['plan_id']))
    source_counts=spec.get('source_count_report')
    type_report=spec.get('ablation_type_report')
    spectral_report=spec.get('spectral_adjustment_report')
    if not (source_counts or type_report or spectral_report):
        comparison = read_table(mounted(root,spec['published'],'devfit32/e3_paired.csv'))
        reported = {(r['reference'],r['metric']):r for r in comparison
                    if r['scope']=='FOCUS_union' and not r['label'] and r['arm']==target}
    singles,focus = locked_focus(members)
    if type_report:
        sizes = {'dark':(8,8),'comp':(5,7),'volume':(17,18)}
        masks = {label:{k for k in singles if members[k]['types']==[label]} for label in sizes}
        by_type = {label:{(r['reference'],r['metric']):r for r in type_report['rows'] if r['label']==label} for label in sizes}
    rows = []
    for control in spec['controls']:
        family,ref = control['family'],control['ref']
        grid = [f'{family}_w{w:04d}' for w in (0,250,500,750,1000)]
        raw.update(read_component_batch(root,ref,lock,members,grid[1:],expected_plan=control['plan_id']))
        manifest = json.loads(mounted(root,ref,'batch_v34/result.json').read_text())
        aliases = {tuple(alias) for alias in manifest['pcm_aliases']}
        assert aliases == {(key,grid[0],ARMS[0]) for key in members}
        for key,alias,original in aliases:
            raw[key,alias] = raw[key,original]
        if source_counts:
            rows.append(verify_source_counts(raw,members,focus,target,grid,source_counts))
            continue
        if type_report:
            for label,keys in masks.items():
                means,n = panel_means(keys,members,raw,grid,candidates=[target])
                assert (n,len(keys))==sizes[label] and len(means)==DRAWS+1
                prefix = dict(scope='locked_single',label=label,coverage='FULL',arm=target,
                              n_sources=n,n_pairs=len(keys),target_sources=n,target_pairs=len(keys),grid_points=len(grid),
                              seed=SEED,draws=DRAWS,freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'],
                              candidate_ref=plan['batch'],candidate_plan=plan['plan_id'],control_ref=ref,control_plan=control['plan_id'],
                              split_lock=lock,report_commit=type_report['commit'])
                rows.extend(matched_ablation_rows(means,prefix,family,by_type[label],verify_crossings=True))
            continue
        metrics = ('pq','kl','lsd') if spectral_report else METRICS
        means,n = panel_means(focus,members,raw,grid,candidates=[target],metrics=metrics)
        assert (n,len(focus),len(means))==(28,140,DRAWS+1)
        prefix = dict(scope='FOCUS_union',coverage='FULL',arm=target,n_sources=n,n_pairs=len(focus),
                      seed=SEED,draws=DRAWS,freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'],
                      candidate_ref=plan['batch'],control_ref=ref,control_plan=control['plan_id'],published_ref=spec['published'])
        if spectral_report:
            prefix.update(control=control['name'],split_lock=lock,e3_ref=spec['original'])
            rows.extend(spectral_adjustment_rows(means,grid,prefix,spectral_report))
        else:
            rows.extend(ablation_rows(means,prefix,family,reported))
    out.mkdir(exist_ok=True)
    filename='frozen_ablation_source_counts.csv' if source_counts else 'frozen_ablation_k4.csv'
    if type_report:
        filename='frozen_ablation_types_k4.csv'
    if spectral_report:
        filename='frozen_spectral_pq_adjust_k4.csv'
    write(out/filename,rows)


def verify_ablation_attributes(spec, root, out):
    from scalar_k4_v34 import mounted, read_component_batch, read_table, source_estimate

    members,plan,lock = spec['members'],spec['ablation_attributes_k4'],spec['lock']
    arm = plan['arm']
    target = read_component_batch(root,plan['batch'],lock,members,plan['batch_arms'],expected_plan=plan['plan_id'])
    singles,focus = locked_focus(members)
    published = spec['published']
    attributes = read_table(mounted(root,published,'devfit32/e3_type_errors.csv'))
    kl = read_table(mounted(root,published,'devfit32/e3_paired.csv'))
    reported = {(r['reference'],r['metric']):r for r in attributes if r['scope']=='locked_single' and r['arm']==arm}
    reported.update({(r['reference'],'kl'):r for r in kl
                     if r['scope']=='FOCUS_union' and r['label']=='' and r['metric']=='kl' and r['arm']==arm})
    masks = {metric:(limit['label'],{k for k in singles if members[k]['types']==[limit['label']]})
             for metric,limit in plan['limits'].items() if 'label' in limit}
    masks['kl']=('',focus)
    expected={'dark':(8,8),'xband':(8,9),'comp':(5,7),'volume':(17,18),'':(28,140)}
    assert {label for label,_ in masks.values()}==set(expected)
    rows=[]
    for control in spec['controls']:
        family=control['family']
        reference=family+'_w'+arm.rsplit('_w',1)[1]
        arms=[f'{family}_w{w:04d}' for w in (250,500,750,1000)]
        batch=read_component_batch(root,control['ref'],lock,members,arms,expected_plan=control['plan_id'])
        fixed={key:batch[key,reference] for key in members}
        for metric,(label,keys) in masks.items():
            values=source_estimate(keys,members,target,fixed,arm,metric,True)
            assert (values['n_sources'],values['n_pairs'])==expected[label]
            row=dict(arm=arm,reference=reference,scope='locked_single' if label else 'FOCUS_union',
                     label=label,metric=metric,draws=DRAWS,seed=SEED,**values,
                     freeze_commit=plan['freeze_commit'],checkpoint_sha256=plan['checkpoint'],
                     candidate_ref=plan['batch'],control_ref=control['ref'],published_ref=published)
            old=reported[reference,metric]
            check_fields(row,dict(old,mean=old['delta_error' if label else 'mean_delta']),
                         ('scope','label','arm','reference','metric','n_sources','n_pairs','draws','seed'),('mean','lo','hi'))
            rows.append(row)
    out.mkdir(exist_ok=True)
    write(out/'frozen_ablation_attributes_k4.csv',rows)


def verify_point(plan, raw, grid, scope, groups, sample, old, published_roots):
    arm = plan['arm']
    n = len(groups)
    controls = [arm,'DFT0_SONIC',*grid]
    values = np.asarray([[[math.fsum(raw[k,a][m] for k in keys)/len(keys) for m in METRICS]
                          for a in controls] for keys in groups])
    assert np.isfinite(values).all()
    counts = np.vstack([np.ones(n,dtype=int),np.column_stack([(sample==i).sum(axis=1) for i in range(n)])])
    means = (counts @ values.reshape(n,-1)/n).reshape(-1,len(controls),len(METRICS))
    target, fixed, curves = means[:,0], means[:,1], means[:,2:]
    matched = np.asarray([match_one(a,c) for a,c in zip(target,curves)])
    direct = target[:,1:] - fixed[:,1:]
    supported = np.isfinite(matched[1:]).all(axis=1)
    blend_win = supported & (matched[1:]>0).all(axis=1)
    fixed_win = (direct[1:]>0).all(axis=1)
    joint = int((blend_win & fixed_win).sum())
    result = dict(scope=scope,arm=arm,seed=SEED,n_sources=n,n_pairs=sum(map(len,groups)),
                  draws=len(sample),target_pq=target[0,0],dft0_pq=fixed[0,0],s_pq=curves[0,0,0],
                  status='SUPPORTED' if np.isfinite(matched[0]).all() else 'OUTSIDE_MEAN_CURVE',
                  supported_draws=int(supported.sum()),missing_crossings=int((~supported).sum()),
                  both_beat_blend=int(blend_win.sum()),both_beat_dft0=int(fixed_win.sum()),
                  joint_wins=joint,joint_win_rate=joint/len(sample))
    numeric = ['target_pq','dft0_pq','s_pq','joint_win_rate']
    errors = []
    roots_match = True
    for j,metric in enumerate(METRICS[1:]):
        blend_key, fixed_key = 'blend_'+metric, 'dft0_'+metric
        result[blend_key] = matched[0,j] if np.isfinite(matched[0,j]) else None
        result[blend_key+'_conditional_lo'],result[blend_key+'_conditional_hi'] = bounds(matched[1:,j][supported])
        result[fixed_key] = direct[0,j]
        result[fixed_key+'_lo'],result[fixed_key+'_hi'] = bounds(direct[1:,j])
        result[fixed_key+'_conditional_lo'],result[fixed_key+'_conditional_hi'] = bounds(direct[1:,j][supported])
        numeric.extend((blend_key,blend_key+'_conditional_lo',blend_key+'_conditional_hi',fixed_key,
                        fixed_key+'_lo',fixed_key+'_hi',fixed_key+'_conditional_lo',fixed_key+'_conditional_hi'))
        intervals, strongest, _ = mean_crossings(target[0],curves[0],grid,j+1)
        result['mean_pq_roots'] = len(intervals)
        result['alpha_intervals'] = json.dumps(intervals)
        result['strongest_alpha_'+metric] = json.dumps(strongest)
        valid = [r for r in published_roots if r['status'] in ('POINT','PLATEAU')]
        for current, reported in [(intervals,valid),(strongest,[r for r in valid if r['strongest_'+metric]=='True'])]:
            expected = sorted((float(r['alpha_lo']),float(r['alpha_hi'])) for r in reported)
            roots_match &= len(current) == len(expected)
            errors.extend(abs(x-y) for a,b in zip(current,expected) for x,y in zip(a,b))
    exact = ('scope','arm','seed','n_sources','n_pairs','draws','status','supported_draws','missing_crossings',
             'both_beat_blend','both_beat_dft0','joint_wins','mean_pq_roots')
    check_fields(result,old,exact,numeric,errors)
    if not roots_match:
        result['k4_status'] = 'REVIEW'
    return result


def verify_guards(plan, members, raw, groups, sample):
    published = {r['metric']:r for r in plan['guards']}
    assert len(published)==len(plan['guards'])==8 and set(published)==set(plan['limits'])|{'visqol','fad_clap'}
    result = []
    for metric,limit in plan['limits'].items():
        changes = np.full(len(groups),np.nan)
        n_target = pairs = scored_pairs = 0
        label = limit.get('label')
        for i,all_keys in enumerate(groups):
            keys = [k for k in all_keys if not label or (members[k]['types']==[label] and not members[k]['hidden_clipping'][0])]
            if not keys:
                continue
            n_target += 1
            pairs += len(keys)
            left = [raw[k,plan['arm']].get(metric) for k in keys]
            right = [raw[k,limit['reference']].get(metric) for k in keys]
            if all(v is not None and math.isfinite(v) for v in left+right):
                changes[i] = math.fsum(x-y for x,y in zip(left,right))/len(keys)
                scored_pairs += len(keys)
        valid = np.isfinite(changes)
        row=dict(scope='FOCUS_union',arm=plan['arm'],seed=SEED,metric=metric,reference=limit['reference'],
                 direction=limit['direction'],point_margin=limit['margin'],target_sources=n_target,target_pairs=pairs,
                 n_sources=int(valid.sum()),n_pairs=scored_pairs,planned_draws=len(sample),supported_draws=0,
                 delta=None,lo=None,hi=None,point_pass=None,status='MISSING')
        if n_target and row['n_sources']==n_target:
            point=math.fsum(changes[valid])/n_target
            sampled = changes[sample]
            denominator = np.isfinite(sampled).sum(axis=1)
            keep = denominator>0
            lo,hi = bounds(np.nansum(sampled[keep],axis=1)/denominator[keep])
            row.update(status='COMPLETE',delta=point,lo=lo,hi=hi,supported_draws=int(keep.sum()),
                       point_pass=bool(point>limit['margin'] if limit['direction']=='lower' else point<limit['margin']))
        exact = ['scope','arm','seed','metric','reference','direction','target_sources','target_pairs','n_sources',
                 'n_pairs','planned_draws','supported_draws','status','point_pass']
        if label:
            row['mask']='locked_single_'+label
            exact.append('mask')
        check_fields(row,published[metric],exact,('delta','lo','hi','point_margin'))
        result.append(row)
    for metric in ('visqol','fad_clap'):
        previous=published[metric]
        assert previous['status']=='MISSING' and not previous['point_pass']
        result.append(dict(scope='FOCUS_union',arm=plan['arm'],seed=SEED,metric=metric,reference='S',
                           status='MISSING',k4_status='PENDING_QUALITY',n_sources=0,n_pairs=0,
                           target_sources=len(groups),target_pairs=sum(map(len,groups))))
    return result


def verify_frozen(plan, members, raw, grid, out):
    _,focus=locked_focus(members)
    panels={'FOCUS_union':focus,'DEV_FIT32':set(members),'vocal_panel':{k for k,r in members.items() if r['vocal_label']=='vocal'}}
    published={r['scope']:r for r in plan['points']}
    assert len(plan['points'])==3 and published.keys()==panels.keys()
    points, guards = [], []
    for scope,keys in panels.items():
        by_source=defaultdict(list)
        for k in sorted(keys):
            by_source[members[k]['source_id']].append(k)
        groups=[by_source[sid] for sid in sorted(by_source)]
        n=len(groups)
        sample=np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
        roots=[r for r in plan['roots'] if r['scope']==scope]
        points.append(verify_point(plan,raw,grid,scope,groups,sample,published[scope],roots))
        if scope=='FOCUS_union':
            guards=verify_guards(plan,members,raw,groups,sample)
    for row in points+guards:
        row.update(weight=plan['weight'],checkpoint_sha256=plan['checkpoint'],freeze_commit=plan['freeze_commit'],
                   published_commit=plan['published_commit'])
    out.mkdir(exist_ok=True)
    write(out/'frozen_operating_k4.csv',points)
    write(out/'frozen_guard_k4.csv',guards)


def verify_quality(plan, members, raw, vectors, out):
    """Check ViSQOL by explicit source draws and FAD by thin SVD on the original CLAP features."""
    from fad_k4_v34 import paired_fad_values
    from scalar_k4_v34 import read_table

    arm = plan['arm']
    _, focus = locked_focus(members)
    by_source = defaultdict(list)
    for key in sorted(focus):
        by_source[members[key]['source_id']].append(key)
    groups = [by_source[s] for s in sorted(by_source)]
    n = len(groups)
    assert (n,len(focus))==(28,140)
    draws = np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
    published = {r['metric']:r for r in read_table(out/'operating_guards.csv')
                 if r['scope']=='FOCUS_union' and r['arm']==arm}
    rows = []
    for metric,sense,margin in [('visqol','lower',-.02),('fad_clap','upper',.02)]:
        if metric=='visqol':
            complete = [g for g in groups if all(raw.get((k,a),{}).get(metric) is not None for k in g for a in (arm,'S'))]
        else:
            complete = [g for g in groups if all((k,a) in vectors for k in g for a in (arm,'S','C'))]
        row = dict(plan,scope='FOCUS_union',reference='S',metric=metric,seed=SEED,planned_draws=DRAWS,
                   target_sources=n,target_pairs=len(focus),n_sources=len(complete),n_pairs=sum(map(len,complete)),
                   direction=sense,point_margin=margin,supported_draws=0,status='MISSING',
                   delta=None,lo=None,hi=None,point_pass=None)
        old = published[metric]
        if len(complete)<n:
            row['k4_status'] = 'PENDING_QUALITY' if old['status']=='MISSING' else 'REVIEW'
            rows.append(row)
            continue
        if metric=='visqol':
            differences = np.array([math.fsum(raw[k,arm][metric]-raw[k,'S'][metric] for k in group)/len(group)
                                    for group in groups])
            point = differences.mean()
            sampled = differences[draws].mean(axis=1)
        else:
            fad = paired_fad_values(groups,vectors,(arm,'S'),draws)
            delta = fad[arm]-fad['S']
            point,sampled = delta[0],delta[1:]
        assert np.isfinite(point) and np.isfinite(sampled).all()
        lo,hi = bounds(sampled)
        row.update(status='COMPLETE',delta=point,lo=lo,hi=hi,supported_draws=len(sampled),
                   point_pass=bool(point>margin if sense=='lower' else point<margin))
        check_fields(row,old,('arm','scope','metric','reference','seed','direction','status','planned_draws',
                              'supported_draws','target_sources','target_pairs','n_sources','n_pairs','point_pass'),
                     ('delta','lo','hi','point_margin'),tolerance=1e-8 if metric=='fad_clap' else 1e-10)
        rows.append(row)
    write(out/'frozen_quality_k4.csv',rows)


def verify_ablation_fad(plan, members, vectors, published, out):
    """Check full minus each ablation at the frozen strength without using cached FAD draws."""
    from e3_comparisons_v34 import ABLATIONS
    from fad_k4_v34 import paired_fad_values

    arm = plan['arm']
    strength = arm.rsplit('_w',1)[1]
    controls = [f'{family}_w{strength}' for family in ABLATIONS]
    old = {(r['scope'],r['reference']):r for r in published if r['arm']==arm and r['reference'] in controls}
    _,focus = locked_focus(members)
    vocal = [key for key,m in members.items() if m['vocal_label']=='vocal']
    rows = []
    for scope, keys in [('DEV_FIT32',members),('FOCUS_union',focus),('vocal_panel',vocal)]:
        by_source = defaultdict(list)
        for key in sorted(keys):
            by_source[members[key]['source_id']].append(key)
        groups = [by_source[sid] for sid in sorted(by_source)]
        panel = {}
        for control in controls:
            complete = [group for group in groups if all((key,a) in vectors for key in group for a in ('C',arm,control))]
            panel[control] = dict(plan,scope=scope,reference=control,metric='fad_clap',comparison='same_w',
                                  design='paired_variants_equal_source',seed=SEED,planned_draws=DRAWS,
                                  target_sources=len(groups),target_pairs=len(keys),n_sources=len(complete),
                                  n_pairs=sum(map(len,complete)),status='INSUFFICIENT_COMPLETE_SOURCES',
                                  draws=0,mean=None,lo=None,hi=None)
        ready = [control for control,r in panel.items() if r['n_sources']==len(groups)]
        if ready:
            draws = np.random.Generator(np.random.PCG64(SEED)).integers(len(groups),size=(DRAWS,len(groups)))
            fad = paired_fad_values(groups,vectors,[arm,*ready],draws)
            for control in ready:
                delta = fad[arm]-fad[control]
                lo,hi = bounds(delta[1:])
                panel[control].update(status='COMPLETE',draws=len(draws),mean=delta[0],lo=lo,hi=hi)
        for control,row in panel.items():
            check_fields(row,old.get((scope,control),{}),('scope','arm','reference','design','seed','target_sources',
                         'target_pairs','n_sources','n_pairs','status','draws'),('mean','lo','hi'),tolerance=1e-8)
            if row['status']=='INSUFFICIENT_COMPLETE_SOURCES' and row['k4_status']=='MATCH':
                row['k4_status']='PENDING_QUALITY'
            rows.append(row)
    write(out/'frozen_ablation_fad_k4.csv',rows)
