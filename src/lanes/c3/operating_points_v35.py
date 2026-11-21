"""Paired operating points on DEV_FIT panels and the FOCUS selection guards for C2-141."""
from collections import Counter

import numpy as np

from devfit32_fad_v34 import PairedFAD
from devfit32_tables_v34 import draws
from e0_focus_v34 import DRAWS, SEED, blend_grid, operating_grid, paired_matrix, population, write
from e3_comparisons_v34 import ABLATIONS, PROMPT_VOCAL, STRENGTHS, point_crossings
from joint_power_v34 import KL_MARGIN, PQ_MARGIN, TYPE_ENDPOINTS
from matched_power_v34 import METRICS, matched_fidelity


def interval(values):
    if not len(values):
        return None, None
    return tuple(float(x) for x in np.quantile(values, [.025,.975]))


def fidelity_result(matrix, grid, prefix):
    """Columns are candidate, fixed DFT0, then the ordered frozen grid starting at S."""
    if prefix['n_sources'] != prefix['target_sources'] or prefix['n_pairs'] != prefix['target_pairs']:
        status = 'INCOMPLETE_FOCUS' if prefix.get('scope','FOCUS_union') == 'FOCUS_union' else 'INCOMPLETE_PANEL'
        row = dict(prefix, status=status, planned_draws=DRAWS, draws=0, joint_wins=None)
        return row, [dict(prefix, status=status)]
    assert grid[0] == 'S' and matrix.shape == (prefix['n_sources'],len(grid)+2,len(METRICS))
    assert np.isfinite(matrix).all()
    source_draws = draws(len(matrix))
    means = np.concatenate([matrix.mean(axis=0, keepdims=True), matrix[source_draws].mean(axis=1)])
    target, fixed, curve = means[:,0], means[:,1], means[:,2:]
    gaps = matched_fidelity(target, curve)
    fixed_gaps = target[:,1:] - fixed[:,1:]
    supported = np.isfinite(gaps[1:]).all(axis=1)
    blend_wins = supported & (gaps[1:] > 0).all(axis=1)
    fixed_wins = (fixed_gaps[1:] > 0).all(axis=1)
    wins = int((blend_wins & fixed_wins).sum())
    roots = point_crossings(prefix, np.concatenate([target[:1,None,:],curve[:1]],axis=1),grid,gaps[0])
    point_ok = np.isfinite(gaps[0]).all()
    row = dict(prefix, status='SUPPORTED' if point_ok else 'OUTSIDE_MEAN_CURVE', target_pq=target[0,0],
               s_pq=curve[0,0,0], dft0_pq=fixed[0,0], mean_pq_roots=sum(r['status'] in ('POINT','PLATEAU') for r in roots),
               planned_draws=DRAWS, draws=len(supported), supported_draws=int(supported.sum()),
               missing_crossings=int((~supported).sum()), both_beat_blend=int(blend_wins.sum()),
               both_beat_dft0=int(fixed_wins.sum()), joint_wins=wins, joint_win_rate=wins/len(supported))
    for j, metric in enumerate(METRICS[1:]):
        blend_key, fixed_key = 'blend_'+metric, 'dft0_'+metric
        row[blend_key] = float(gaps[0,j]) if point_ok else None
        row[blend_key+'_conditional_lo'], row[blend_key+'_conditional_hi'] = interval(gaps[1:,j][supported])
        row[fixed_key] = fixed_gaps[0,j]
        row[fixed_key+'_lo'], row[fixed_key+'_hi'] = interval(fixed_gaps[1:,j])
        row[fixed_key+'_conditional_lo'], row[fixed_key+'_conditional_hi'] = interval(fixed_gaps[1:,j][supported])
    return row, roots


def guard_result(prefix, metric, reference, sense, margin, groups, complete, values, samples):
    target = [g for g in groups if g]
    row = dict(prefix, metric=metric, reference=reference, direction=sense, point_margin=margin,
               target_sources=len(target), target_pairs=sum(map(len,target)), n_sources=len(complete),
               n_pairs=sum(len(groups[i]) for i in complete), delta=None, lo=None, hi=None,
               supported_draws=0, planned_draws=DRAWS, point_pass=None, status='MISSING')
    if len(complete) == len(target) and target:
        finite = samples[np.isfinite(samples)]
        lo, hi = interval(finite)
        row.update(delta=values, lo=lo, hi=hi, supported_draws=len(finite),
                   point_pass=bool(values > margin if sense=='lower' else values < margin), status='COMPLETE')
    return row


def scalar_guard(prefix, arm, reference, metric, sense, margin, groups, scores, counts):
    changes = np.full(len(groups), np.nan)
    for i,keys in enumerate(groups):
        if keys and all(scores.get((k,a),{}).get(metric) is not None for k in keys for a in (arm,reference)):
            changes[i] = np.mean([scores[k,arm][metric]-scores[k,reference][metric] for k in keys])
    complete = np.flatnonzero(np.isfinite(changes))
    denom = counts @ np.isfinite(changes).astype(float)
    samples = np.divide(counts @ np.nan_to_num(changes), denom, out=np.full(len(counts),np.nan), where=denom>0)
    point = changes[complete].mean() if len(complete) else None
    return guard_result(prefix,metric,reference,sense,margin,groups,complete,point,samples)


def fad_guard(prefix, arm, groups, vectors, counts, cache):
    from threadpoolctl import threadpool_limits
    complete = [i for i,g in enumerate(groups) if all((k,a) in vectors for k in g for a in ('C','S',arm))]
    point, samples = None, np.array([])
    if len(complete) == len(groups):
        clean = [vectors[g[0],'C'] for g in groups]
        assert all(np.array_equal(clean[i],vectors[k,'C']) for i,g in enumerate(groups) for k in g)
        with threadpool_limits(limits=1):
            for a in ('S',arm):
                if a not in cache:
                    model = PairedFAD([[vectors[k,a] for k in g] for g in groups],clean)
                    cache[a] = (model.point(np.ones(len(groups))), np.asarray([model.point(c) for c in counts]))
        point = cache[arm][0] - cache['S'][0]
        samples = cache[arm][1] - cache['S'][1]
    return guard_result(prefix,'fad_clap','S','upper',.02,groups,complete,point,samples)


def export_round_two_inputs(members, scores, aliases, out):
    """Export source means and original single-xband variants for C2's contribution analysis."""
    singles, vocal, focus = population(members)
    families = {a.rpartition('_w')[0] for _,a in scores}
    arms = [('S',None),('DFT0_SONIC',None)]
    for family in ('IAD_SONIC',PROMPT_VOCAL,*ABLATIONS):
        if family in families:
            arms.extend((f'{family}_w{w:04d}', w/1000) for w in STRENGTHS)
    metrics = (*METRICS,'visqol','lsd','kl')
    sources = []
    for scope, keys in [('DEV_FIT32',members),('FOCUS_union',focus),('vocal_panel',vocal)]:
        groups = {}
        for key in sorted(keys):
            groups.setdefault(members[key]['source_id'],[]).append(key)
        for sid, group in sorted(groups.items()):
            for arm, _ in arms:
                for metric in metrics:
                    values = [scores[k,arm][metric] for k in group if scores.get((k,arm),{}).get(metric) is not None]
                    complete = len(values) == len(group)
                    sources.append(dict(scope=scope,source_id=sid,arm=arm,metric=metric,n_variants=len(values),
                                        n_eligible=len(group),complete=complete,value=np.mean(values) if complete else None))
    xband = sorted(k for k in singles if members[k]['types']==['xband'])
    counts = Counter(members[k]['source_id'] for k in xband)
    assert len(xband)==9 and len(counts)==8
    variants = []
    for k in xband:
        sid = members[k]['source_id']
        for arm,w in arms:
            values = scores.get((k,arm),{})
            variants.append(dict(row_id=k,source_id=sid,arm=arm,w=w,n_variants=counts[sid],
                                 pcm_alias_of=aliases.get((k,arm)),
                                 **{m:values.get(m) for m in (*metrics,TYPE_ENDPOINTS['xband'])}))
    write(out/'round_two_source_arm_metric.csv',sources)
    write(out/'round_two_xband_variants.csv',variants)


def panel_fad_guard(prefix, groups, row):
    """Use the same paired FOCUS FAD contrast that was calculated for the panel table."""
    target = len(groups),sum(map(len,groups))
    if (row['scope']!='FOCUS_union' or row['arm']!=prefix['arm'] or row['reference']!='S'
            or row['design']!='paired_variants_equal_source' or row['seed']!=SEED
            or (row['target_sources'],row['target_pairs'])!=target):
        raise ValueError('FAD contrast does not match the FOCUS guard')
    complete = row['status']=='COMPLETE'
    if complete:
        if ((row['n_sources'],row['n_pairs'])!=target or row['draws']!=DRAWS
                or not np.isfinite([row['mean'],row['lo'],row['hi']]).all()):
            raise ValueError('Incomplete paired FAD contrast marked complete')
    elif (row['status']!='INSUFFICIENT_COMPLETE_SOURCES' or row['draws']!=0
          or any(row[k] is not None for k in ('mean','lo','hi'))):
        raise ValueError('Unexpected FAD coverage or estimate')
    return dict(prefix,metric='fad_clap',reference='S',direction='upper',point_margin=.02,
                target_sources=target[0],target_pairs=target[1],n_sources=row['n_sources'],n_pairs=row['n_pairs'],
                planned_draws=DRAWS,supported_draws=row['draws'],delta=row['mean'],lo=row['lo'],hi=row['hi'],
                point_pass=bool(row['mean']<.02) if complete else None,status='COMPLETE' if complete else 'MISSING')


def summarize(spec, scores, vectors, out, aliases=None, *, panel_fad=None):
    members = spec['rows']
    grid = blend_grid(spec)
    assert len(grid) == 16
    _,vocal,focus = population(members)
    masks = {'FOCUS_union':focus, 'DEV_FIT32':set(members), 'vocal_panel':vocal}
    targets = {'FOCUS_union':(28,140), 'DEV_FIT32':(32,224), 'vocal_panel':(17,119)}
    panels = spec.get('operating_panels') or ['FOCUS_union']
    out.mkdir(exist_ok=True)
    if spec.get('round_two_inputs'):
        export_round_two_inputs(members,scores,aliases or {},out)
    operating, roots = [], []
    controls = ['DFT0_SONIC',*grid]
    for scope in panels:
        keys = masks[scope]
        sizes = Counter(members[k]['source_id'] for k in keys)
        assert (len(sizes),len(keys)) == targets[scope]
        for arm in operating_grid(spec)[1:]:
            matrix, ids = paired_matrix(members,scores,keys,[arm,*controls],METRICS,return_sources=True)
            description = dict(scope=scope,arm=arm,seed=SEED,n_sources=len(ids),n_pairs=sum(sizes[i] for i in ids),
                               target_sources=len(sizes),target_pairs=len(keys))
            row, solutions = fidelity_result(matrix,grid,description)
            operating.append(row)
            roots.extend(solutions)
    write(out/'operating_points.csv',operating)
    write(out/'operating_crossings.csv',roots)
    if 'FOCUS_union' not in panels:
        return
    source_ids = sorted({members[k]['source_id'] for k in focus})
    groups = [sorted(k for k in focus if members[k]['source_id']==sid) for sid in source_ids]
    subset = {label:[[k for k in g if members[k]['types']==[label] and not members[k]['hidden_clipping'][0]]
                     for g in groups] for label in TYPE_ENDPOINTS}
    counts = np.asarray([np.bincount(row,minlength=len(groups)) for row in draws(len(groups))])
    guards, fad_cache = [], {}
    panel_rows = {} if panel_fad is None else {r['arm']:r for r in panel_fad if r['scope']=='FOCUS_union' and r['reference']=='S'}
    for arm in operating_grid(spec)[1:]:
        prefix = dict(scope='FOCUS_union', arm=arm, seed=SEED)
        for metric, ref, sense, margin in [('pq','DFT0_SONIC','lower',-PQ_MARGIN),
                                            ('visqol','S','lower',-.02), ('kl','S','upper',KL_MARGIN)]:
            guards.append(scalar_guard(prefix,arm,ref,metric,sense,margin,groups,scores,counts))
        for label, metric in TYPE_ENDPOINTS.items():
            guards.append(scalar_guard(dict(prefix,mask='locked_single_'+label),arm,'S',metric,'upper',spec['type_margins'][label],
                                       subset[label],scores,counts))
        guard = (fad_guard(prefix,arm,groups,vectors,counts,fad_cache) if panel_fad is None
                 else panel_fad_guard(prefix,groups,panel_rows[arm]))
        guards.append(guard)
    write(out/'operating_guards.csv',guards)
