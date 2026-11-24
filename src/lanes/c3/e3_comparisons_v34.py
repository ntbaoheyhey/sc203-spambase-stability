"""Paired E3 contrasts on all DEV_FIT32 and on the locked FOCUS population."""
from collections import Counter
import json

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import BLEND_ALPHA, TYPES, blend_grid, operating_grid, paired_matrix, population, practical_families, write
from matched_power_v34 import METRICS, crossing_fractions, matched_fidelity

PROMPT_VOCAL = 'IAD_PLABELS_VSTEM_SONIC'
ABLATIONS = ('IAD_PNULL_VSTEM_SONIC', 'IAD_PLABELS_VNULL_SONIC')
ABLATION_TYPES = ('dark', 'comp', 'volume')
STRENGTHS = (0,250,500,750,1000)


def correct_input_arm(arm):
    family, separator, strength = arm.rpartition('_w')
    if separator and strength.isdigit() and family != 'IAD_SONIC':
        return 'IAD_SONIC_w' + strength
    return None


def attribution_reference(arm, declared):
    correct = correct_input_arm(arm)
    if correct:
        return correct
    if arm.startswith('IAD_SONIC_w'):
        control = arm.replace('IAD_SONIC_w','IAD_S_SONIC_w',1)
        if declared is None or control in declared:
            return control
    return None


def practical_references(arm, declared=None):
    references = ['S', 'X', 'Cv_FLOAT', 'M1', 'DFT0_SONIC', *attribution_references(arm,declared)]
    family, marker, strength = arm.rpartition('_w')
    if marker and strength.isdigit() and strength != '0000':
        references.append(family+'_w0000')
    return references


def attribution_references(arm, declared):
    counterpart = attribution_reference(arm, declared)
    references = [counterpart] if counterpart else []
    family, _, w = arm.rpartition('_w')
    if family == PROMPT_VOCAL and w.isdigit():
        for ref in ('IAD_SONIC_w0250', *(f'{ablation}_w{w}' for ablation in ABLATIONS)):
            if ref not in references and (declared is None or ref in declared):
                references.append(ref)
    return references


def curve_roots(means, coordinates):
    """Parameter bounds by draw and segment, including flat intervals at the target."""
    roots = np.full((len(means),len(coordinates)-1,2),np.nan)
    for k, lo, hi in crossing_fractions(means[:,0],means[:,1:]):
        roots[:,k,0] = (1-lo)*coordinates[k] + lo*coordinates[k+1]
        roots[:,k,1] = (1-hi)*coordinates[k] + hi*coordinates[k+1]
    return roots


def point_crossings(prefix, means, grid, gaps, coordinates=None, parameter='alpha',metric_names=METRICS[1:]):
    if means is None:
        return [dict(prefix,status='MISSING')]
    if coordinates is None:
        coordinates = [BLEND_ALPHA[a] for a in grid]
    roots = curve_roots(means,coordinates)[0]
    intervals = {tuple(pair) for pair in roots if np.isfinite(pair).all()}
    if not intervals:
        return [dict(prefix,status='OUTSIDE_SUPPORT',target_pq=means[0,0,0])]
    reported, rows = set(), []
    best = means[0,0,1:] - gaps
    for k,(lo,hi) in enumerate(roots):
        if not np.isfinite(lo) or (lo,hi) in reported:
            continue
        if lo == hi and any(a < b and a <= lo <= b for a,b in intervals):
            continue
        reported.add((lo,hi))
        left, right = grid[k:k+2]
        row = dict(prefix,status='PLATEAU' if lo<hi else 'POINT',target_pq=means[0,0,0],left=left,right=right)
        row[parameter+'_lo'],row[parameter+'_hi'] = lo,hi
        for j,m in enumerate(metric_names):
            f = np.interp([lo,hi],coordinates[k:k+2],means[0,k+1:k+3,j+1])
            row[m+'_at_lo'],row[m+'_at_hi'] = f
            row['strongest_'+m] = bool(np.isclose(f.max(),best[j],rtol=0,atol=1e-12))
        rows.append(row)
    return rows


def focus_source_rows(members,scores,focus,grid):
    groups = {}
    for k in sorted(focus):
        groups.setdefault(members[k]['source_id'],[]).append(k)
    strengths = (0,250,500,750,1000)
    families = ['IAD_SONIC','IAD_S_SONIC','IAD_SHUFFLE_SONIC']
    families.extend(sorted(practical_families(arm for _,arm in scores) - set(families)))
    arms = grid + [f'{family}_w{w:04d}' for family in families for w in strengths]
    result = []
    for sid,keys in sorted(groups.items()):
        for arm in arms:
            metrics = (*METRICS, 'visqol') if arm.startswith('IAD_') else METRICS
            for metric in metrics:
                values = [scores[k,arm][metric] for k in keys if scores.get((k,arm),{}).get(metric) is not None]
                result.append(dict(scope='FOCUS_union',source_id=sid,arm=arm,metric=metric,n_variants=len(keys),
                                   n_eligible=len(values),value=np.mean(values) if values else None,
                                   complete=len(keys)==len(values),grid_points=len(grid)))
    return result


def dft0_pq_covariances(members,scores,focus,arms=None):
    results = []
    arms = operating_grid({}) if arms is None else arms
    for scope,keys in [('DEV_FIT32',set(members)),('FOCUS_union',focus)]:
        groups = Counter(members[k]['source_id'] for k in keys)
        for arm in arms:
            candidate = 'e3' if arm.startswith('IAD_SONIC_w') else 'candidate'
            var_key, cov_key = 'variance_'+candidate, 'covariance_'+candidate+'_dft0'
            values,ids = paired_matrix(members,scores,keys,[arm,'DFT0_SONIC'],['pq'],return_sources=True)
            n = len(ids)
            row = dict(scope=scope,arm=arm,reference='DFT0_SONIC',dft0_w=1,n_sources=n,
                       n_pairs=sum(groups[s] for s in ids),target_sources=len(groups),target_pairs=len(keys),
                       mean_delta=None,lo=None,hi=None,sd_delta=None,
                       **{var_key:None,'variance_dft0':None,cov_key:None},draws=0,seed=20261120)
            if n:
                diffs = values[:,0,0]-values[:,1,0]
                row['mean_delta'] = float(diffs.mean())
                if n>1:
                    cov = np.cov(values[:,:,0],rowvar=False,ddof=1)
                    lo,hi = np.quantile(diffs[draws(n)].mean(axis=1),[.025,.975])
                    row.update(lo=lo,hi=hi,sd_delta=diffs.std(ddof=1),variance_dft0=cov[1,1],
                               draws=len(draws(n)),**{var_key:cov[0,0],cov_key:cov[0,1]})
            results.append(row)
    return results


def summarize(spec, out, *, target_arms=None):
    members = spec['rows']
    scores = {(key, arm): values for key, arm, values in spec['data']}
    declared = set(spec.get('expected', ())) | {arm for _,arm in scores}
    practical = {arm for arm in declared if arm.startswith('IAD') and not arm.startswith('IAD_ORACLE')}
    if target_arms is not None and not set(target_arms)<=practical:
        raise ValueError('A requested practical arm is absent from the scoring plan')
    arms = sorted(practical if target_arms is None else set(target_arms))
    iad_s_grid = [f'IAD_S_SONIC_w{w:04d}' for w in (0,250,500,750,1000)]
    has_iad_s = any(a in declared for a in iad_s_grid)
    singles, vocal, focus = population(members)
    if spec.get('dft0_covariance'):
        write(out/'e3_dft0_pq_covariance.csv',dft0_pq_covariances(members,scores,focus,operating_grid(spec)))
    scopes = [('DEV_FIT32', '', set(members)), ('FOCUS_union', '', focus), ('vocal_panel', '', vocal)]
    focus_locked = spec.get('focus_pin') == '0096927e2665a03bf21786d93b3a0c1c21c72ce6'
    if focus_locked:
        labels = sorted({label for row in members.values() for label in row['types']})
        scopes.extend(('type', label, {k for k,r in members.items() if label in r['types']}) for label in labels)
        scopes.extend(('locked_single', label, {k for k in singles if members[k]['types']==[label]}) for label in TYPES)
    only_types = bool(spec.get('ablation_types_only'))
    if only_types:
        if not focus_locked or arms != [PROMPT_VOCAL+'_w0500']:
            raise ValueError('C2-163 needs the locked single-error masks and the frozen prompt-vocal arm')
        scopes = [panel for panel in scopes if panel[0]=='locked_single' and panel[1] in ABLATION_TYPES]
    rows, crossings, draw_roots = [], [], {}
    for scope, label, ids in scopes:
        count_by_source = Counter(members[key]['source_id'] for key in ids)
        for arm in arms:
            def coverage(sources):
                coverage_status = 'FULL' if len(sources)==len(count_by_source) else ('PARTIAL' if sources else 'MISSING')
                return dict(scope=scope, label=label, arm=arm, coverage=coverage_status, n_sources=len(sources), target_sources=len(count_by_source),
                            n_pairs=sum(count_by_source[s] for s in sources), target_pairs=len(ids))

            direct_references = () if only_types else practical_references(arm,declared)
            for reference in direct_references:
                for metric in ('mel_ssim','mmsnr','lsd','kl','pq','visqol'):
                    data, sources = paired_matrix(members,scores,ids,[arm,reference],[metric],return_sources=True)
                    diff = data[:,0,0] - data[:,1,0]
                    n = len(sources)
                    point = float(diff.mean()) if n else None
                    ci = np.quantile(diff[draws(n)].mean(axis=1), [.025,.975]) if n>1 else (None,None)
                    rows.append(dict(coverage(sources), reference=reference, metric=metric, mean_delta=point,
                                     lo=ci[0], hi=ci[1], draws=10000 if n>1 else 0, seed=20261120,
                                     paired_source_sd=float(diff.std(ddof=1)) if n>1 else None,
                                     status='FULL' if n==len(count_by_source) else ('PARTIAL' if n else 'MISSING')))

            matched_controls = [] if only_types else [('BLEND_AT_MATCHED_PQ', blend_grid(spec))]
            if has_iad_s and arm.startswith('IAD_SONIC_w') and scope in ('DEV_FIT32','FOCUS_union'):
                matched_controls.append(('IAD_S_AT_MATCHED_PQ', iad_s_grid))
            large_panel = scope in ('DEV_FIT32', 'FOCUS_union', 'vocal_panel')
            frozen_single = (scope == 'locked_single' and label in ABLATION_TYPES
                             and arm == PROMPT_VOCAL + '_w0500')
            if arm.startswith(PROMPT_VOCAL+'_w') and (large_panel or frozen_single):
                for family in ABLATIONS:
                    curve = [f'{family}_w{w:04d}' for w in STRENGTHS]
                    if any(a in declared for a in curve):
                        matched_controls.append((family+'_AT_MATCHED_PQ',curve))
            for reference, grid in matched_controls:
                data, sources = paired_matrix(members,scores,ids,[arm]+grid,METRICS,return_sources=True)
                n = len(sources)
                if n:
                    means = data.mean(axis=0,keepdims=True)
                    gaps = matched_fidelity(means[:,0,:], means[:,1:,:])[0]
                else:
                    gaps = np.array([np.nan,np.nan])
                if n>1:
                    sampled = data[draws(n)].mean(axis=1)
                    estimates = matched_fidelity(sampled[:,0,:], sampled[:,1:,:])
                else:
                    estimates = np.empty((0,2))
                ablation_roots = None
                if reference in (family+'_AT_MATCHED_PQ' for family in ABLATIONS) and n:
                    ablation_roots = point_crossings({},means,grid,gaps,[w/1000 for w in STRENGTHS],'w')
                    joint_supported = np.isfinite(estimates).all(axis=1)
                    joint_wins = int(np.count_nonzero(joint_supported & (estimates > 0).all(axis=1)))
                if (spec.get('export_blend_crossings') and scope in ('DEV_FIT32','FOCUS_union')
                        and arm.startswith('IAD_SONIC_w') and reference=='BLEND_AT_MATCHED_PQ'):
                    prefix = dict(coverage(sources),grid_points=len(grid))
                    crossings.extend(point_crossings(prefix,means if n else None,grid,gaps))
                    if n>1:
                        key = scope+'__'+arm
                        draw_roots[key] = curve_roots(sampled,[BLEND_ALPHA[a] for a in grid])
                        draw_roots[key+'__sources'] = np.asarray(sources)
                for j,metric in enumerate(METRICS[1:]):
                    valid = estimates[np.isfinite(estimates[:,j]), j]
                    missing = len(estimates)-len(valid)
                    ci = np.quantile(valid,[.025,.975]) if len(valid) else (None,None)
                    supported = bool(np.isfinite(gaps[j]))
                    boot_se = float(valid.std(ddof=1)) if len(valid)>1 else None
                    details = {}
                    if ablation_roots is not None:
                        solutions = [dict(w_lo=r['w_lo'],w_hi=r['w_hi'],fidelity_at_w_lo=r[metric+'_at_lo'],
                                          fidelity_at_w_hi=r[metric+'_at_hi'],attains_maximum=r['strongest_'+metric])
                                     for r in ablation_roots if r['status'] in ('POINT','PLATEAU')]
                        details['mean_control_crossings'] = json.dumps(solutions,separators=(',',':'))
                        details['joint_supported_draws'] = int(joint_supported.sum())
                        details['joint_wins'] = joint_wins if len(estimates) else None
                    rows.append(dict(coverage(sources), reference=reference, metric=metric,
                                     mean_delta=float(gaps[j]) if supported else None,
                                     grid_points=len(grid), target_pq=float(means[0,0,0]) if n else None,
                                     min_grid_pq=float(means[0,1:,0].min()) if n else None,
                                     max_grid_pq=float(means[0,1:,0].max()) if n else None,
                                     lo=ci[0] if supported and missing==0 else None,
                                     hi=ci[1] if supported and missing==0 else None,
                                     conditional_lo=ci[0],conditional_hi=ci[1],
                                     bootstrap_se=boot_se if supported and missing==0 else None,
                                     conditional_se=boot_se,
                                     draws=len(estimates), supported_draws=len(valid), undefined_draws=missing, seed=20261120,
                                     status='SUPPORTED' if supported else ('OUTSIDE_SUPPORT' if n else 'MISSING'),
                                     **details))
    if only_types:
        if len(rows) != len(ABLATION_TYPES) * len(ABLATIONS) * len(METRICS[1:]):
            raise ValueError('C2-163 needs both ablation curves on all three masks')
        write(out/'ablation_matched_types.csv',rows)
        return
    write(out/'e3_paired.csv',rows or [dict(status='NO_PRACTICAL_ARM_SCORES_YET')])
    if spec.get('export_blend_crossings'):
        write(out/'e3_blend_crossings.csv',crossings or [dict(status='MISSING')])
        write(out/'focus_source_arm_metric.csv',focus_source_rows(members,scores,focus,blend_grid(spec)))
        np.savez_compressed(out/'e3_blend_draw_roots.npz',seed=20261120,
                            alphas=[BLEND_ALPHA[a] for a in blend_grid(spec)],**draw_roots)

    if not focus_locked:
        return
    attributes = sorted({m for v in scores.values() for m in v if m.startswith('attr.')})
    by_type = []
    for metric in attributes:
        label = metric.split('.')[1]
        for scope, ids in [('type', {k for k in members if label in members[k]['types']}),
                           ('locked_single', {k for k in singles if members[k]['types']==[label]})]:
            eligible = Counter(members[k]['source_id'] for k in ids)
            target = len(eligible)
            for arm in arms:
                references = ['S',*attribution_references(arm,declared)]
                for reference in references:
                    data, sources = paired_matrix(members,scores,ids,[arm,reference],[metric],return_sources=True)
                    n = len(sources)
                    values = data[:,0,0]-data[:,1,0]
                    ci = np.quantile(values[draws(n)].mean(axis=1),[.025,.975]) if n>1 else (None,None)
                    by_type.append(dict(scope=scope,label=label,arm=arm,reference=reference,metric=metric,n_sources=n,
                                        target_sources=target,n_pairs=sum(eligible[s] for s in sources),target_pairs=len(ids),
                                        delta_error=float(values.mean()) if n else None,
                                        paired_source_sd=float(values.std(ddof=1)) if n>1 else None,
                                        lo=ci[0],hi=ci[1],draws=10000 if n>1 else 0,seed=20261120))
    write(out/'e3_type_errors.csv',by_type or [dict(status='NO_PRACTICAL_ARM_SCORES_YET')])
