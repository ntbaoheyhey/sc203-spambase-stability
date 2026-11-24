# Selected-analysis adapter; fixed campaign sources remain immutable.
"""Transparent implementation of the seven locked criteria.

This does not authorize official scoring, select a branch, or reinterpret
unadjusted percentile intervals as simultaneous/Holm-adjusted intervals.
"""
import math

from b1_selected_contract import METHODS, BRANCHES, METRICS, GROUPS, planned_family, key
from target_guard import ATTRIBUTES


def state(value, evidence):
    return dict(status='NOT_EVALUABLE' if value is None else 'PASS' if value else 'FAIL',evidence=evidence)


def finite(value):
    return not isinstance(value,bool) and isinstance(value,(int,float)) and math.isfinite(value)


def evaluate_rules(report, *, scope):
    if scope == 'official_test':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
        if report.get('samples') != 1400 or report.get('sources') != 200 or not report.get('verified_collection') or not report.get('verified_selected_freeze'):
            raise RuntimeError('Complete verified official collection required')
    elif scope != 'synthetic':
        raise RuntimeError('Explicit generated or official fixed-test scope required')
    if report.get('scope') != scope:
        raise RuntimeError('Report scope differs from requested rule scope')
    if report.get('aggregate_estimators_complete') is not True or report.get('family_size')!=2300:
        raise ValueError('Complete scalar, FAD and guard analysis required')
    contrasts={r['contrast_id']:r for r in report['contrasts']}
    if len(contrasts)!=len(report['contrasts']) or set(contrasts)!={key(c) for c in planned_family()}:
        raise ValueError('Every preregistered contrast must appear exactly once')
    means={(r['group'],r['metric'],r['branch']):r for r in report['means']}
    expected={(g,m,b) for g in GROUPS for m in METRICS for b in (*BRANCHES,'oracle_upper_bound')}
    if len(means)!=len(report['means']) or set(means)!=expected:
        raise ValueError('Every registered summary cell is required, including absent groups')
    guards={r['group']:r for r in report['guard_groups']}
    fads={r['group']:r for r in report['fad_groups']}
    if len(guards)!=len(report['guard_groups']) or len(fads)!=len(report['fad_groups']) or set(guards)!=set(GROUPS) or set(fads)!=set(GROUPS):
        raise ValueError('Every guard and FAD group required')
    for group in report['guard_groups']:
        if any(g['denominator_scope'] != 'frozen_official_val' for g in group['branches'].values()):
            raise ValueError('Selected guards must use frozen validation normalizers')
    for row in report['means']:
        if row['n_samples'] and row['metric']!='fad_clap' and not finite(row['mean']):
            raise ValueError('Present scalar group has no finite mean')
    def contrast(group,metric,method,comparator):
        return contrasts[key((group,metric,method,comparator))]
    outcomes=[]
    for method in METHODS:
        for group in GROUPS:
            ssim=contrast(group,'ssim',method,'sonicmaster')
            n=ssim['n_samples']; sources=ssim['n_sources']
            pq=contrast(group,'pq',method,'sonicmaster')
            km=means[group,'kl_x1000',method]['mean']
            ks=means[group,'kl_x1000','sonicmaster']['mean']
            interval={k:ssim.get(k) for k in ('delta_method_minus_comparator','ci_low','ci_high','holm')}
            c1=state(ssim['ci_low']>0 if finite(ssim.get('ci_low')) else None,interval)
            dpq=pq.get('delta_method_minus_comparator')
            c2=state(dpq>=-.10 if finite(dpq) else None,
                {k:pq.get(k) for k in ('delta_method_minus_comparator','ci_low','ci_high','holm')})
            c3=state(km<=1.05*ks if finite(km) and finite(ks) else None,
                dict(method=km,sonicmaster=ks,limit=None if not finite(ks) else 1.05*ks,unit='KLx1000'))
            fidelity=[]
            for metric in ('ssim','mr_stft','lsd'):
                pairs=[contrast(group,metric,method,b) for b in ('input','blend_0p5')]
                bounds=[p.get('ci_low' if metric=='ssim' else 'ci_high') for p in pairs]
                passes=None if not all(finite(v) for v in bounds) else all(v>0 if metric=='ssim' else v<0 for v in bounds)
                fidelity.append(dict(metric=metric,passes_both=passes,comparisons=[
                    {k:p.get(k) for k in ('comparator','delta_method_minus_comparator','ci_low','ci_high','holm')} for p in pairs]))
            c4=state(True if any(r['passes_both'] is True for r in fidelity) else
                None if any(r['passes_both'] is None for r in fidelity) else False,
                dict(rule='One common fidelity metric has an improvement CI against both X and blend0.5',metrics=fidelity))
            c5=state(True,dict(registered_groups=len(GROUPS),all_means_retained=True,
                all_contrasts_retained=True,absent_groups_reported=True))
            guard=guards[group]['branches'].get(method)
            if guard is None:
                c6=state(None,dict(reason='No samples in registered group'))
            else:
                included=[r for r in guard['attributes'] if r['n'] and r['included']]
                avg=guard['average_normalized_deterioration']
                eligible=[r for r in included if r['n']>=10 and r['sources']>=5]
                known=finite(avg) and all(finite(r['normalized_deterioration']) for r in included)
                passes=avg<=.02 and all(r['normalized_deterioration']<=.05 for r in eligible) if known else None
                c6=state(passes,dict(average=avg,eligible_attributes=[r['attribute'] for r in eligible],
                    per_attribute=guard['attributes'],include_clip=guard['include_clip'],
                    denominator_scope=guard['denominator_scope']))
            res=contrast(group,'ssim',method,'vrg_residual_1')
            dg=next((r for r in guards[group]['contrasts'] if r['method']==method and r['comparator']=='vrg_residual_1'),None)
            ds=res.get('delta_method_minus_comparator'); gain=None if dg is None else dg['point']
            c7=state((ds>=0 and gain<=0 and (ds>0 or gain<0)) if finite(ds) and finite(gain) else None,
                dict(ssim_delta=ds,guard_delta=gain,ssim_ci=[res.get('ci_low'),res.get('ci_high')],
                    guard_ci=None if dg is None else [dg['ci_low'],dg['ci_high']],
                    interpretation='Point dominance: at least one strict improvement and neither point worsens; intervals reported separately'))
            criteria={str(i):c for i,c in enumerate((c1,c2,c3,c4,c5,c6,c7),start=1)}
            statuses=[c['status'] for c in criteria.values()]
            status='NO_REGISTERED_SAMPLES' if not n else 'FAIL' if 'FAIL' in statuses else 'NOT_EVALUABLE' if 'NOT_EVALUABLE' in statuses else 'PASS'
            outcomes.append(dict(method=method,group=group,n_samples=n,n_sources=sources,
                criteria=criteria,status=status,label=('Synthetic rule outcome, not method evidence'
                    if scope == 'synthetic' else 'Locked selected-test criteria; inspect all seven requirements')))
    partial=[]; stop_rules=[]
    for method in METHODS:
        types=[r for r in outcomes if r['method']==method and r['group'].startswith('attribute:')]
        partial.append(dict(method=method,types_meeting_criteria_1_to_4=[r['group'].split(':')[1]
            for r in types if r['n_samples'] and all(r['criteria'][str(i)]['status']=='PASS' for i in range(1,5))],
            interpretation='Literal partial-win diagnostic only; criteria6/7 failures remain visible and no route is selected'))
        deltas=[contrast(r['group'],'ssim',method,'sonicmaster').get('delta_method_minus_comparator') for r in types]
        pqds=[contrast(r['group'],'pq',method,'sonicmaster').get('delta_method_minus_comparator') for r in types]
        complete=len(types)==len(ATTRIBUTES) and all(r['n_samples'] for r in types)
        small=all(v<.02 for v in deltas) if complete and all(finite(v) for v in deltas) else None
        badpq=all(v<-.10 for v in pqds) if complete and all(finite(v) for v in pqds) else None
        stop_rules.append(dict(method=method,all_19_types_present=complete,
            gain_below_0p02_every_type=small,pq_drop_over_0p10_every_type=badpq,
            triggered=(small or badpq) if small is not None and badpq is not None else None,
            automatic_direction_change=False))
    return dict(scope=scope,scientific_verdict=None if scope=='synthetic' else
        {method: next(r['status'] for r in outcomes if r['method']==method and r['group']=='All')
         for method in METHODS},method_selected=False,groups=outcomes,
        partial_diagnostics=partial,stop_diagnostics=stop_rules,
        multiplicity='Separate selected family: all2300 Holm slots retained; original fixed4600 untouched. Criteria1/4 use the locked unadjusted percentile CIs; these are not simultaneous intervals.',
        limitation=('Rule implementation only. Complete official execution, its gates and evidence provenance are still required.'
            if scope=='synthetic' else 'Frozen selected-test rule assessment only; no route/configuration is selected. '
            'All per-type outcomes, uncertainty and multiplicity limitations must be reported.'))
