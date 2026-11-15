"""TRAIN ear calibration and validation; science is executed on Kaggle only.

Records are canonicalized to candidate-vs-reference before this module.
The first randomized presentation is the observation; a separate reverse
presentation audits order consistency. Missingness never becomes absence.
"""
import math
import numpy as np

CONTROLS=('gain_plus0.5','gain_minus0.5','shift_plus1','shift_minus1','PCM16')


def finite(value):
    return isinstance(value,(int,float,np.number)) and math.isfinite(float(value))


def paired_auc(positive,negative,n_bootstrap=2000,seed=20261115):
    positive=np.asarray(positive,dtype=float);negative=np.asarray(negative,dtype=float)
    if len(positive)!=len(negative) or len(positive)<2:
        raise ValueError('At least two complete source pairs are required')
    if not np.isfinite(positive).all() or not np.isfinite(negative).all():
        raise ValueError('AUC cannot silently omit nonfinite values')
    comparisons=(positive[:,None]>negative[None,:]).astype(float)
    comparisons+=.5*(positive[:,None]==negative[None,:])
    rng=np.random.default_rng(seed)
    draws=rng.integers(0,len(positive),size=(n_bootstrap,len(positive)))
    values=comparisons[draws[:,:,None],draws[:,None,:]].mean(axis=(1,2))
    return dict(auc=float(comparisons.mean()),ci95=np.quantile(values,[.025,.975]).tolist())


def validate_ear(records,codes,ear,expected_sources=40,phase='validation',categorical=False):
    """Return thresholds, per-strength rows and exact gate reasons.

    `codes` maps the injection code to its already-frozen score key. Only
    whole-clip records enter the primary gate. Other views require a separate
    call with a prespecified view selection, never pooled as new sources.
    """
    primary=[r for r in records if r.get('view')=='whole' and not r['swapped']]
    reverse={_identity(r):r for r in records if r.get('view')=='whole' and r['swapped']}
    if len(reverse)!=sum(r.get('view')=='whole' and r['swapped'] for r in records):
        raise ValueError('Duplicate independently reversed record')
    if len({_identity(r) for r in primary})!=len(primary):
        raise ValueError('Duplicate primary record')
    tables=[];calibration={};accepted=[]
    for code,key in codes.items():
        controls=[r for r in primary if r['substrate']=='C' and r['case'] in CONTROLS]
        valid_controls=[r for r in controls if finite(r['scores'].get(key))]
        complete_control_sources={r['source_id'] for r in valid_controls}
        complete_control_sources={sid for sid in complete_control_sources if
            {r['case'] for r in valid_controls if r['source_id']==sid}==set(CONTROLS)}
        control_ok=len(complete_control_sources)==expected_sources
        values=[r['scores'][key] for r in valid_controls]
        threshold=float(np.quantile(values,.95)) if values else None
        threshold90=float(np.quantile(values,.90)) if values else None
        calibration[code]=dict(threshold=threshold,hit_rate_threshold=threshold90,
            fit_split='official_train_C_harmless_controls_only',n_valid=len(values),
            expected=expected_sources*len(CONTROLS),complete_sources=len(complete_control_sources),
            complete=control_ok,provisional=phase!='validation' or not control_ok,
            severity_boundaries=None)
        gates=[];strength_scores={1:[],2:[]}
        for substrate in ['C','Cv']:
            rows=[r for r in primary if r['substrate']==substrate]
            selfs=[r for r in rows if r['case']=='identical']
            self_values=[r['scores'].get(key) for r in selfs if finite(r['scores'].get(key))]
            false_alarm=(float(np.mean([v>threshold for v in self_values]))
                if self_values and threshold is not None else None)
            comparisons=[];valid_swap=0
            for row in rows:
                other=reverse.get(_identity(row));a=row['scores'].get(key)
                b=other['scores'].get(key) if other else None
                valid=finite(a) and finite(b);valid_swap+=int(valid)
                comparisons.append(bool(valid and abs(a-b)<=1e-6))
            consistency=float(np.mean(comparisons)) if comparisons else None
            negative_case='sham' if code=='E1' else ('identical' if substrate=='C' else 'baseline')
            negatives={r['source_id']:r['scores'].get(key) for r in rows if
                r['case']==negative_case and (negative_case!='sham' or r.get('injection_code')==code)}
            harmless=[r['scores'].get(key) for r in rows if r['case'] in CONTROLS and finite(r['scores'].get(key))]
            harmless_fa=(float(np.mean([v>threshold for v in harmless])) if harmless and threshold is not None else None)
            for level in range(3):
                positives=[r for r in rows if r['case']=='injected' and r.get('injection_code')==code and r['level']==level]
                paired=[(r['source_id'],r['scores'].get(key),negatives.get(r['source_id'])) for r in positives]
                paired=[r for r in paired if finite(r[1]) and finite(r[2])]
                if len({r[0] for r in paired})!=len(paired):raise ValueError('Repeated source in AUC')
                result=dict(ear=ear,code=code,substrate=substrate,level=level,
                    n_expected=expected_sources,n_pairs=len(paired),auc=None,ci95=None,
                    hit_rate_at_train_control_10pct_fpr=None,
                    identical_false_alarm_rate=false_alarm,n_self_valid=len(self_values),
                    harmless_false_alarm_rate=harmless_fa,order_swap_consistency=consistency,
                    n_swap_expected=len(comparisons),n_swap_valid=valid_swap,pass_medium=False)
                if len(paired)>=2:
                    result.update(paired_auc([r[1] for r in paired],[r[2] for r in paired]))
                    if threshold90 is not None:
                        result['hit_rate_at_train_control_10pct_fpr']=float(np.mean([r[1]>threshold90 for r in paired]))
                    if substrate=='C' and level in strength_scores:strength_scores[level]=[r[1] for r in paired]
                reasons=[]
                if phase!='validation':reasons.append('pilot_is_not_full_validation')
                if not control_ok:reasons.append('incomplete_TRAIN_harmless_calibration')
                if len(paired)!=expected_sources:reasons.append('incomplete_source_pairs')
                if result['auc'] is None or result['auc']<.85:reasons.append('AUC_below_0.85_or_missing')
                if len(self_values)!=expected_sources:reasons.append('incomplete_identical_pairs')
                if false_alarm is None or false_alarm>.10:reasons.append('identical_false_alarms_above_10pct_or_missing')
                if consistency is None or consistency<.90:reasons.append('swap_below_0.90_or_missing')
                if level==1:
                    result['pass_medium']=not reasons;gates.append(not reasons)
                    result['gate_reasons']=reasons
                tables.append(result)
        # Severity is descriptive only after monotonicity and full gates.
        if not categorical and all(gates) and len(gates)==2:
            by_level=[next(r for r in tables if r['code']==code and r['substrate']=='C' and r['level']==i) for i in range(3)]
            pos_by_level=[[r['scores'][key] for r in primary if r['substrate']=='C' and r['case']=='injected'
                and r.get('injection_code')==code and r['level']==i and finite(r['scores'].get(key))] for i in range(3)]
            med=[float(np.median(v)) if v else None for v in pos_by_level]
            if all(v is not None for v in med) and med[0]<=med[1]<=med[2]:
                b1=max(threshold,med[1]);b2=max(b1,med[2])
                if b2>b1:calibration[code]['severity_boundaries']=[b1,b2]
        if all(gates) and len(gates)==2:accepted.append(code)
    return dict(ear=ear,phase=phase,accepted_codes=accepted,calibration=calibration,rows=tables,
        order_rule='first_randomized_presentation; independently reversed audit; missing swap counts inconsistent',
        bootstrap=dict(unit='source',paired=True,n=2000,seed=20261115),
        limitations=['TRAIN sensitivity is not agreement on TEST','no human listening'])


def _identity(row):
    return tuple(row.get(k) for k in ['source_id','substrate','case','injection_code','level','view'])
