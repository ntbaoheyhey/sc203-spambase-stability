"""Paired E3 contrasts on all DEV_FIT32 and on the locked FOCUS population."""
from collections import Counter

import numpy as np

from devfit32_tables_v34 import draws
from e0_focus_v34 import TYPES, paired_matrix, population, write
from matched_power_v34 import GRID, METRICS, matched_fidelity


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
    references = ['S', 'X', 'Cv_FLOAT', 'M1', 'DFT0_SONIC']
    counterpart = attribution_reference(arm,declared)
    if counterpart:
        references.append(counterpart)
    family, marker, strength = arm.rpartition('_w')
    if marker and strength.isdigit() and strength != '0000':
        references.append(family+'_w0000')
    return references


def summarize(spec, out):
    members = spec['rows']
    scores = {(key, arm): values for key, arm, values in spec['data']}
    declared = set(spec.get('expected', ())) | {arm for _,arm in scores}
    arms = sorted(arm for arm in declared if arm.startswith('IAD') and not arm.startswith('IAD_ORACLE'))
    iad_s_grid = [f'IAD_S_SONIC_w{w:04d}' for w in (0,250,500,750,1000)]
    has_iad_s = any(a in declared for a in iad_s_grid)
    singles, vocal, focus = population(members)
    scopes = [('DEV_FIT32', '', set(members)), ('FOCUS_union', '', focus), ('vocal_panel', '', vocal)]
    focus_locked = spec.get('focus_pin') == '0096927e2665a03bf21786d93b3a0c1c21c72ce6'
    if focus_locked:
        labels = sorted({label for row in members.values() for label in row['types']})
        scopes.extend(('type', label, {k for k,r in members.items() if label in r['types']}) for label in labels)
        scopes.extend(('locked_single', label, {k for k in singles if members[k]['types']==[label]}) for label in TYPES)
    rows = []
    for scope, label, ids in scopes:
        count_by_source = Counter(members[key]['source_id'] for key in ids)
        for arm in arms:
            def coverage(sources):
                coverage_status = 'FULL' if len(sources)==len(count_by_source) else ('PARTIAL' if sources else 'MISSING')
                return dict(scope=scope, label=label, arm=arm, coverage=coverage_status, n_sources=len(sources), target_sources=len(count_by_source),
                            n_pairs=sum(count_by_source[s] for s in sources), target_pairs=len(ids))

            for reference in practical_references(arm,declared):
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

            matched_controls = [('BLEND_AT_MATCHED_PQ', GRID)]
            if has_iad_s and arm.startswith('IAD_SONIC_w') and scope in ('DEV_FIT32','FOCUS_union'):
                matched_controls.append(('IAD_S_AT_MATCHED_PQ', iad_s_grid))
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
                for j,metric in enumerate(METRICS[1:]):
                    valid = estimates[np.isfinite(estimates[:,j]), j]
                    missing = len(estimates)-len(valid)
                    ci = np.quantile(valid,[.025,.975]) if len(valid) else (None,None)
                    supported = bool(np.isfinite(gaps[j]))
                    boot_se = float(valid.std(ddof=1)) if len(valid)>1 else None
                    rows.append(dict(coverage(sources), reference=reference, metric=metric,
                                     mean_delta=float(gaps[j]) if supported else None,
                                     target_pq=float(means[0,0,0]) if n else None,
                                     min_grid_pq=float(means[0,1:,0].min()) if n else None,
                                     max_grid_pq=float(means[0,1:,0].max()) if n else None,
                                     lo=ci[0] if supported and missing==0 else None,
                                     hi=ci[1] if supported and missing==0 else None,
                                     conditional_lo=ci[0],conditional_hi=ci[1],
                                     bootstrap_se=boot_se if supported and missing==0 else None,
                                     conditional_se=boot_se,
                                     draws=len(estimates), supported_draws=len(valid), undefined_draws=missing, seed=20261120,
                                     status='SUPPORTED' if supported else ('OUTSIDE_SUPPORT' if n else 'MISSING')))
    write(out/'e3_paired.csv',rows or [dict(status='NO_PRACTICAL_ARM_SCORES_YET')])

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
                references = ['S']
                counterpart = attribution_reference(arm,declared)
                if counterpart:
                    references.append(counterpart)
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
