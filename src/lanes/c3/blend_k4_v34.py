"""Check the full-cohort practical matched-blend estimates from original component records."""
import csv
import io
import json
import math
from collections import defaultdict

import numpy as np

from e0_focus_v34 import BLEND_ALPHA, blend_grid
from iad_s_k4_v34 import crossing_segments, match_one
from matched_power_v34 import matched_fidelity
from scalar_k4_v34 import ARMS, DRAWS, METRICS, SEED, mounted, read_component_batch, read_practical_e3, read_table


def panel_means(keys, members, observations, grid, *, candidates=ARMS, metrics=METRICS):
    groups = defaultdict(list)
    for key in sorted(keys):
        groups[members[key]['source_id']].append(key)
    sources = sorted(groups)
    arms = [*candidates, *grid]
    values = np.empty((len(sources), len(arms), len(metrics)))
    for i, sid in enumerate(sources):
        variants = groups[sid]
        for j, arm in enumerate(arms):
            values[i,j] = [math.fsum(observations[k,arm][m] for k in variants) / len(variants) for m in metrics]
    assert np.isfinite(values).all()
    n = len(sources)
    sampled = np.random.Generator(np.random.PCG64(SEED)).integers(n, size=(DRAWS,n))
    counts = np.zeros((DRAWS+1,n), dtype=np.int16)
    counts[0] = 1
    np.add.at(counts[1:], (np.arange(DRAWS)[:,None], sampled), 1)
    return (counts @ values.reshape(n,-1) / n).reshape(DRAWS+1,len(arms),len(metrics)), n


def mean_crossings(target, curve, grid, metric_index):
    """Preserve all crossing intervals and the strongest matching blend for this metric."""
    candidates = {}
    for i,left,right in crossing_segments(target[0],curve):
        width = BLEND_ALPHA[grid[i+1]]-BLEND_ALPHA[grid[i]]
        a,b = BLEND_ALPHA[grid[i]]+left*width,BLEND_ALPHA[grid[i]]+right*width
        start,end = curve[i,metric_index],curve[i+1,metric_index]
        candidates[a,b]=max(start+left*(end-start),start+right*(end-start))
    plateaus = [(a,b) for a,b in candidates if a<b]
    intervals = sorted((a,b) for a,b in candidates if a<b or not any(x<=a<=y for x,y in plateaus))
    strongest = max(candidates.values(),default=None)
    best = [p for p in intervals if abs(candidates[p]-strongest)<=1e-12]
    return intervals,best,strongest


def vocal_matched_gains(means, floors):
    """Columns after PQ are minus the stem distances. The strongest crossing minimizes distance."""
    gaps=np.asarray([match_one(draw[0],draw[1:]) for draw in means])
    denominators=-means[:,1,1:]-floors
    supported=np.isfinite(gaps).all(axis=1)
    assert np.array_equal(supported,np.isfinite(gaps).any(axis=1))
    recovery=np.divide(gaps,denominators,out=np.full_like(gaps,np.nan),where=denominators>0)
    return gaps,denominators,recovery,supported


def mix_stem_counts(mix, fixed, stems, sampled, stem_gaps, stem_support):
    """Cross the two published definitions and audit their draw-level alignment."""
    n = len(mix)
    assert fixed.shape==(n,2) and mix.shape[:2]==stems.shape[:2] and stems.shape[2]==4
    assert np.array_equal(mix[:,:,0],stems[:,:,0])
    # The mixture pipeline averages the resampled sources directly. The stem
    # pipeline supplies its independent loop over PQ crossings on the same source IDs.
    means = mix[sampled].mean(axis=1)
    gaps = matched_fidelity(means[:,0],means[:,1:])
    mix_support = np.isfinite(gaps).all(axis=1)
    fixed_win = (means[:,0,1:] > fixed[sampled].mean(axis=1)).all(axis=1)
    a = mix_support & (gaps>0).all(axis=1) & fixed_win
    b = stem_support & (stem_gaps>0).all(axis=1)
    assert len(sampled)==len(a)==len(b)
    # Reverse the two implementations for K4, including how sources are averaged.
    counts = np.column_stack([(sampled==i).sum(axis=1) for i in range(n)])
    check_means = (counts @ mix.reshape(n,-1)/n).reshape(means.shape)
    check_gaps = np.asarray([match_one(draw[0],draw[1:]) for draw in check_means])
    check_mix_support = np.isfinite(check_gaps).all(axis=1)
    check_a = check_mix_support & (check_gaps>0).all(axis=1) & (check_means[:,0,1:] > counts@fixed/n).all(axis=1)
    stem_means = stems[sampled].mean(axis=1)
    check_stems = matched_fidelity(stem_means[:,0],stem_means[:,1:])
    check_stem_support = np.isfinite(check_stems).all(axis=1)
    check_b = check_stem_support & (check_stems>0).all(axis=1)
    mismatches = (a!=check_a) | (b!=check_b) | (mix_support!=check_mix_support) | (stem_support!=check_stem_support)
    return dict(both=int((a & b).sum()),mix_only=int((a & ~b).sum()),stem_only=int((~a & b).sum()),
                neither=int((~a & ~b).sum()),mix_wins=int(a.sum()),stem_wins=int(b.sum()),
                mix_supported=int(mix_support.sum()),stem_supported=int(stem_support.sum()),
                both_supported=int((mix_support & stem_support).sum()),
                mix_only_supported=int((mix_support & ~stem_support).sum()),
                stem_only_supported=int((~mix_support & stem_support).sum()),
                neither_supported=int((~mix_support & ~stem_support).sum()),draw_mismatches=int(mismatches.sum()))


def verify_vocal_blend(spec,raw,grid,out):
    plan=spec['vocal_blend_k4']
    models,arm=plan['models'],plan['arm']
    assert len(grid)==16 and grid[0]=='S' and all(BLEND_ALPHA[a]==plan['alpha'][a] for a in grid)
    distances={(k,a,m):(d,f) for k,a,m,d,f in plan['distances']}
    groups=defaultdict(list)
    for key,member in sorted(spec['rows'].items()):
        if member['vocal_label']=='vocal':
            groups[member['source_id']].append(key)
    ids=sorted(groups)
    n=len(ids)
    assert n==17 and all(len(keys)==7 for keys in groups.values())
    arms=[arm,*grid]
    cube=np.empty((n,len(arms),1+len(models)))
    floors=np.empty((n,len(models)))
    for i,sid in enumerate(ids):
        keys=groups[sid]
        for j,name in enumerate(arms):
            cube[i,j,0]=math.fsum(raw[k,name]['pq'] for k in keys)/len(keys)
            cube[i,j,1:]=[-math.fsum(distances[k,name,m][0] for k in keys)/len(keys) for m in models]
        floors[i]=[math.fsum(distances[k,'S',m][1] for k in keys)/len(keys) for m in models]
    assert np.isfinite(cube).all() and np.isfinite(floors).all()
    sampled=np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
    counts=np.vstack((np.ones(n,dtype=int),np.column_stack([(sampled==i).sum(axis=1) for i in range(n)])))
    means=(counts @ cube.reshape(n,-1)/n).reshape(DRAWS+1,len(arms),1+len(models))
    gaps,den,recovery,ok=vocal_matched_gains(means,counts @ floors/n)
    valid=ok[1:]
    support=int(valid.sum())
    assert ok[0] and support and np.all(den[ok]>0)
    all_closer=int((gaps[1:][valid]>0).all(axis=1).sum())
    expected={r['model']:r for r in plan['reported']}
    rows=[]
    for j,model in enumerate(models):
        intervals,best,matched=mean_crossings(means[0,0],means[0,1:],grid,j+1)
        lo,hi=np.percentile(recovery[1:,j][valid],[2.5,97.5])
        d_lo,d_hi=np.percentile(gaps[1:,j][valid],[2.5,97.5])
        row=dict(model=model,arm=arm,reference='blend',n_sources=n,n_pairs=sum(map(len,groups.values())),
                 blend_nodes=len(grid),target_mix_pq=means[0,0,0],alpha_intervals=json.dumps(intervals),
                 strongest_alpha_intervals=json.dumps(best),e3_distance=-means[0,0,j+1],
                 matched_control_distance=-matched,denominator=den[0,j],distance_gain=gaps[0,j],
                 conditional_lo_distance=d_lo,conditional_hi_distance=d_hi,recovery_gain=recovery[0,j],
                 conditional_lo_recovery=lo,conditional_hi_recovery=hi,draws=DRAWS,seed=SEED,
                 supported_draws=support,missing_draws=DRAWS-support,all_three_closer_draws=all_closer,
                 undefined_den_on_supported_draws=int((den[1:,j][valid]<=0).sum()))
        saved=expected[model]
        equal=saved['point_supported']=='True' and saved['source_ids'].split()==ids
        equal &= all(int(saved[field])==row[field] for field in ('n_sources','n_pairs','blend_nodes','draws','seed',
                     'supported_draws','missing_draws','all_three_closer_draws','undefined_den_on_supported_draws'))
        roots=json.loads(saved['mean_crossing_intervals'])['blend']
        equal &= len(roots)==len(intervals)
        errors=[abs(a-b) for x,y in zip(roots,intervals) for a,b in zip(x,y)]
        errors.extend(abs(row[k]-float(saved[k])) for k in ('target_mix_pq','e3_distance','matched_control_distance',
                      'denominator','distance_gain','conditional_lo_distance','conditional_hi_distance',
                      'recovery_gain','conditional_lo_recovery','conditional_hi_recovery'))
        row.update(max_abs_difference=max(errors),k4_status='MATCH' if equal and max(errors)<=1e-10 else 'REVIEW')
        rows.append(row)
    with (out/'vocal_blend_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    if spec.get('mix_vocal_joint_k4'):
        mix = np.asarray([[[math.fsum(raw[k,a][m] for k in groups[sid])/len(groups[sid]) for m in METRICS]
                           for a in [*arms,'DFT0_SONIC']] for sid in ids])
        assert np.isfinite(mix).all()
        joint = mix_stem_counts(mix[:,:-1],mix[:,-1,1:],cube,sampled,gaps[1:],valid)
        published = spec['mix_vocal_joint_k4']['reported']
        match = (all(r['k4_status']=='MATCH' for r in rows) and joint['draw_mismatches']==0
                 and all(joint[k]==v for k,v in published.items()))
        assert sum(joint[k] for k in ('both','mix_only','stem_only','neither'))==DRAWS
        assert sum(joint[k] for k in ('both_supported','mix_only_supported','stem_only_supported','neither_supported'))==DRAWS
        row = dict(scope='vocal_panel',arm=arm,fixed_control='DFT0_SONIC',dft0_w=1,blend_nodes=len(grid),
                   models=' '.join(models),n_sources=n,n_pairs=sum(map(len,groups.values())),draws=DRAWS,seed=SEED,
                   **joint,**{'reported_'+k:v for k,v in published.items()},k4_status='MATCH' if match else 'REVIEW')
        with (out/'mix_vocal_joint_k4.csv').open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=row);writer.writeheader();writer.writerow(row)


def verify(spec, root, out):
    members, plan = spec['rows'], spec['blend_k4']
    raw = {(k,a): dict(v) for k,a,v in plan['grid']}
    grid = blend_grid(spec)
    conflicts = {}
    for ref in plan['blend_batches']:
        if ref in spec.get('transported_scores',{}):
            source = io.StringIO(spec['transported_scores'][ref])
            meta = {}
        else:
            path = mounted(root,ref,'batch_v34/scores.jsonl')
            result_path = path.with_name('result.json')
            meta = json.loads(result_path.read_text()) if result_path.is_file() else {}
            source = path.open()
        if meta:
            assert meta['split_lock'] == spec['lock'] and meta['status'] in ('COMPLETE','PARTIAL')
        plan_id = meta.get('plan_id')
        seen = set()
        with source as stream:
            for line in stream:
                r = json.loads(line)
                component = r['component']
                if component not in ('pq','fast') or r['arm'] not in grid[1:-1]:
                    continue
                key, arm = r['row_id'], r['arm']
                if plan_id is None:
                    plan_id = r['plan_id']
                assert r['plan_id'] == plan_id and r['source_id'] == members[key]['source_id']
                assert (key,arm,component) not in seen
                seen.add((key,arm,component))
                slot = raw.setdefault((key,arm), {})
                for metric in (('pq',) if component == 'pq' else METRICS[1:]):
                    value = r['values'][metric]
                    assert math.isfinite(value)
                    previous = slot.setdefault(metric,value)
                    difference = abs(previous-value)
                    if difference > 1e-10:
                        cell = key,arm,metric
                        conflicts[cell] = max(conflicts.get(cell,0.),difference)
    missing = [(k,a,m) for k in members for a in grid for m in METRICS if m not in raw.get((k,a),{})]
    if conflicts:
        example = max(conflicts, key=conflicts.get)
        rows = [dict(k4_status='REVIEW_CONFLICTING_ORIGINAL', conflicting_cells=len(conflicts),
                     max_abs_difference=conflicts[example], example_row=example[0], example_arm=example[1],
                     example_metric=example[2])]
    elif missing:
        rows = [dict(k4_status='INCOMPLETE_GRID', missing_pq_cells=sum(m=='pq' for _,_,m in missing),
                     missing_fidelity_cells=sum(m!='pq' for _,_,m in missing),
                     affected_sources=len({members[k]['source_id'] for k,_,_ in missing}))]
    else:
        if spec.get('frozen_scalar_k4'):
            from frozen_operating_k4_v35 import verify_frozen
            frozen=spec['frozen_scalar_k4']
            raw.update(read_component_batch(root,frozen['batch'],spec['lock'],members,frozen['batch_arms'],
                                            expected_plan=frozen['plan_id']))
            raw.update(read_component_batch(root,frozen['fixed'],spec['lock'],members,['DFT0_SONIC']))
            if spec.get('frozen_power_k4'):
                from frozen_power_k4_v35 import verify_design_power
                verify_design_power(spec,frozen,members,raw,grid,out)
            else:
                verify_frozen(frozen,members,raw,grid,out)
            return
        raw.update(read_practical_e3(root, plan['e3'], spec['lock'], members))
        if spec.get('vocal_blend_k4'):
            if spec.get('mix_vocal_joint_k4'):
                raw.update(read_component_batch(root,spec['mix_vocal_joint_k4']['dft0'],spec['lock'],members,['DFT0_SONIC']))
            verify_vocal_blend(spec,raw,grid,out)
            return
        focus = {k for k,r in members.items() if r['vocal_label'] == 'vocal' or
                 (r['types'] in (['dark'],['xband'],['comp'],['volume']) and not r['hidden_clipping'][0])}
        rows = []
        for scope, keys in [('DEV_FIT32', set(members)), ('FOCUS_union', focus)]:
            means, n = panel_means(keys,members,raw,grid)
            assert (n,len(keys)) == ((32,224) if scope == 'DEV_FIT32' else (28,140))
            curves = means[:,len(ARMS):]
            for j, arm in enumerate(ARMS):
                if plan.get('selected_arm',arm)!=arm:
                    continue
                targets = means[:,j]
                gaps = np.asarray([match_one(t,c) for t,c in zip(targets,curves)])
                valid = np.isfinite(gaps[1:,0])
                assert np.array_equal(valid,np.isfinite(gaps[1:,1]))
                support = int(valid.sum())
                defined = bool(np.isfinite(gaps[0,0]))
                for m, metric in enumerate(METRICS[1:]):
                    lo, hi = np.percentile(gaps[1:,m][valid], [2.5,97.5]) if support else (None,None)
                    rows.append(dict(scope=scope, arm=arm, reference='BLEND_AT_MATCHED_PQ', metric=metric,
                                     n_sources=n, n_pairs=len(keys), draws=DRAWS, seed=SEED,
                                     target_pq=targets[0,0], min_grid_pq=curves[0,:,0].min(), max_grid_pq=curves[0,:,0].max(),
                                     mean_delta=gaps[0,m] if defined else None,
                                     conditional_lo=lo, conditional_hi=hi,
                                     lo=lo if defined and support==DRAWS else None, hi=hi if defined and support==DRAWS else None,
                                     supported_draws=support, undefined_draws=DRAWS-support,
                                     point_status='SUPPORTED' if defined else 'OUTSIDE_SUPPORT'))
                    if plan.get('published'):
                        roots,best,fidelity=mean_crossings(targets[0],curves[0],grid,m+1)
                        rows[-1].update(alpha_intervals=json.dumps(roots),strongest_alpha_intervals=json.dumps(best),
                                        strongest_blend_fidelity=fidelity)
        # The exploratory table is opened only after all independent estimates and intervals exist.
        table = mounted(root,plan['published'],'devfit32/e3_paired.csv') if plan.get('published') else out/'e3_paired.csv'
        primary = {(r['scope'],r['arm'],r['metric']):r for r in read_table(table)
                   if not r['label'] and r['reference']=='BLEND_AT_MATCHED_PQ'}
        published_crossings=read_table(table.with_name('e3_blend_crossings.csv')) if plan.get('published') else []
        for r in rows:
            original = primary[r['scope'],r['arm'],r['metric']]
            same = (original['status'] == r['point_status'] and original['coverage'] == 'FULL'
                    and int(original.get('grid_points', 11)) == len(grid))
            same &= all(int(original[k])==r[k] for k in ('n_sources','n_pairs','draws','seed','supported_draws','undefined_draws'))
            errors = []
            if plan.get('published'):
                matches=[x for x in published_crossings if x['scope']==r['scope'] and x['arm']==r['arm']
                         and not x['label'] and x.get('alpha_lo')]
                field='strongest_'+r['metric']
                for key,groups in [('alpha_intervals',matches),
                                   ('strongest_alpha_intervals',[x for x in matches if x[field]=='True'])]:
                    saved=sorted((float(x['alpha_lo']),float(x['alpha_hi'])) for x in groups)
                    computed=json.loads(r[key])
                    same &= len(saved)==len(computed)
                    errors.extend(abs(a-b) for x,y in zip(saved,computed) for a,b in zip(x,y))
                if matches:
                    strongest=max(float(x[r['metric']+'_at_'+side]) for x in matches for side in ('lo','hi'))
                    if r['strongest_blend_fidelity'] is None:
                        same=False
                    else:
                        errors.append(abs(r['strongest_blend_fidelity']-strongest))
            for field in ('mean_delta','lo','hi','conditional_lo','conditional_hi','target_pq','min_grid_pq','max_grid_pq'):
                if r[field] is None or original[field] == '':
                    same &= r[field] is None and original[field] == ''
                else:
                    errors.append(abs(float(original[field])-r[field]))
            error = max(errors, default=0.)
            r.update(max_abs_difference=error, k4_status='MATCH' if same and error<=1e-10 else 'REVIEW')
    for row in rows:
        row['grid_points'] = len(grid)
    filenames=['vocal_blend_k4.csv' if spec.get('vocal_blend_k4') else 'e3_blend_k4.csv']
    if spec.get('mix_vocal_joint_k4'):filenames=['mix_vocal_joint_k4.csv']
    if spec.get('frozen_scalar_k4'):filenames=['frozen_operating_k4.csv','frozen_guard_k4.csv']
    if spec.get('frozen_power_k4'):filenames=['frozen_design_power_k4.csv']
    for name in filenames:
        with (out/name).open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
