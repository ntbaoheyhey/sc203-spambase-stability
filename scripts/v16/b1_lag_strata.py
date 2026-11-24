"""Descriptive lag-stratum arithmetic; never alters the fixed Holm family."""
import math
import numpy as np
from b1_analysis_contract import BRANCHES,GROUPS,SCALARS,METRICS,members,index_scores,validate_manifest
from b1_complete_analysis import join_embeddings
from b1_statistics import paired_summary
from target_guard import target_guard


def original_flags(rows,diagnostics):
    identities={r['sample_id']:r['source_id'] for r in rows}
    pairs={sid:set() for sid in identities};flags={sid:False for sid in identities}
    for d in diagnostics:
        sid=d['sample_id'];pair=d['pair']
        if (sid not in identities or d['source_id']!=identities[sid] or
                pair not in ('input_vae','vae_sonicmaster') or pair in pairs[sid]):
            raise ValueError('Original unique lag pairs and exact source identities required')
        pairs[sid].add(pair)
        if str(d['silent_or_edge']) not in ('True','False'):
            raise ValueError('Explicit original silent/edge flag required')
        flags[sid]|=(str(d['silent_or_edge'])=='True' or
            any(abs(int(d[k]))>1 for k in ('mono_lag','left_lag','right_lag')))
    if any(p!={'input_vae','vae_sonicmaster'} for p in pairs.values()):
        raise ValueError('Both original pairs required for every sample')
    return flags


def describe(rows,scores,embeddings,flags,frechet,*,scope,checkpoint=None):
    validate_manifest(rows,scope)
    if scope=='official_test':
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
    table=index_scores(rows,scores)
    vectors=join_embeddings(rows,embeddings)
    if set(flags)!={r['sample_id'] for r in rows} or any(type(v) is not bool for v in flags.values()):
        raise ValueError('One immutable Boolean flag per sample required')
    positions={r['sample_id']:i for i,r in enumerate(rows)}
    groups=[]
    for flagged in (False,True):
        cohort=[r for r in rows if flags[r['sample_id']]==flagged]
        for group in GROUPS:
            if checkpoint:checkpoint()
            subset=members(cohort,group,'fad_clap')
            base=dict(stratum='flagged' if flagged else 'unflagged',group=group,
                samples=len(subset),sources=len({r['source_id'] for r in subset}),
                status='DESCRIPTIVE' if subset else 'NO_REGISTERED_SAMPLES')
            means=[];contrasts=[]
            for metric in METRICS:
                selected=members(cohort,group,metric)
                if metric=='fad_clap':continue
                ids=[r['sample_id'] for r in selected]
                src=[r['source_id'] for r in selected]
                for branch in BRANCHES:
                    vals=[table[sid,branch,metric] for sid in ids]
                    means.append(dict(metric=metric,branch=branch,samples=len(ids),
                        value=float(np.mean(vals)) if vals else None))
                    for comparator in ('sonicmaster','input'):
                        if not ids:
                            contrast=dict(n_samples=0,n_sources=0,delta_method_minus_comparator=None,
                                ci_low=None,ci_high=None,status='NO_REGISTERED_SAMPLES')
                        else:
                            stat=paired_summary(ids,src,vals,[table[sid,comparator,metric] for sid in ids],
                                metric in ('ssim','pq'))
                            # Descriptive intervals only: no p-value, selection, or method-win field.
                            contrast={k:stat[k] for k in ('n_samples','n_sources','mean_method','mean_comparator',
                                'delta_method_minus_comparator','ci_low','ci_high','seed','bootstrap_resamples')}
                            contrast['status']='DESCRIPTIVE_PERCENTILE_INTERVAL' if stat['ci_low'] is not None else 'INSUFFICIENT_SOURCES'
                        contrasts.append(dict(metric=metric,method=branch,comparator=comparator,**contrast))
            fad={};guards={}
            if subset:
                ix=[positions[r['sample_id']] for r in subset]
                for branch in BRANCHES:
                    value=float(frechet(vectors[branch][ix],vectors['clean'][ix])) if len(ix)>=2 else None
                    if value is not None and not math.isfinite(value):raise ValueError('Nonfinite stratum FAD')
                    fad[branch]=dict(point=value,ci_low=None,ci_high=None,
                        status='DESCRIPTIVE_POINT_NO_INTERVAL' if value is not None else 'INSUFFICIENT_SAMPLES')
                errors={b:{r['sample_id']:{a:table[r['sample_id'],b,a] for a in r['attributes']}
                    for r in subset} for b in BRANCHES}
                guards={b:target_guard(subset,errors['input'],errors['sonicmaster'],errors[b],include_clip=True)
                    for b in BRANCHES}
            else:
                fad={b:dict(point=None,ci_low=None,ci_high=None,status='NO_REGISTERED_SAMPLES') for b in BRANCHES}
            groups.append(dict(**base,means=means,contrasts=contrasts,fad=fad,target_guard=guards))
    return dict(scope=scope,status='DESCRIPTIVE_COMPLETE',samples=len(rows),
        flagged_samples=sum(flags.values()),unflagged_samples=len(rows)-sum(flags.values()),
        groups=groups,original_holm_family_modified=False,inferential_tests_added=0,
        scientific_verdict=None,selected_method=None,
        limitations=['Lag strata contain different source/effect mixtures; not a causal lag effect.',
            'Percentile source-bootstrap intervals are descriptive, not simultaneous.',
            'FAD is a point estimate only; no bootstrap or bias-corrected FAD interval is supplied.',
            'Guards use their own stratum input-error denominators for description only.',
            'No subset replaces the complete-cohort seven-criterion verdict.'])
