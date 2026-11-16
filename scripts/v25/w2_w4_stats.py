"""Frozen automatic presence, agreement and descriptive taxonomy rules."""
import math
import numpy as np
from scipy.stats import rankdata

SEED=20261116


def finite(value):
    return isinstance(value,(int,float,np.number)) and math.isfinite(float(value))


def ear_decision(score,calibration,adopted,eligible):
    if not adopted or not eligible or not finite(score):
        return dict(threshold_exceeded=None,severity=None)
    assert calibration['complete'] and not calibration['provisional']
    assert calibration['fit_split']=='official_train_C_harmless_controls_only'
    threshold=calibration['threshold'];assert finite(threshold)
    present=bool(score>threshold)
    boundaries=calibration.get('severity_boundaries')
    severity=0 if not present else None
    if present and boundaries is not None:
        assert len(boundaries)==2 and threshold<=boundaries[0]<boundaries[1]
        severity=1+int(score>boundaries[0])+int(score>boundaries[1])
    return dict(threshold_exceeded=present,severity=severity)


def fuse(first,second,pair_validated,agreement_pass):
    if not pair_validated or not agreement_pass or first is None or second is None:
        return None
    assert isinstance(first,(bool,np.bool_)) and isinstance(second,(bool,np.bool_))
    return bool(first) if first==second else None


def wilson(positive,n):
    assert 0<=positive<=n
    if n==0:
        return dict(positive=positive,n_valid=n,rate=None,ci95=None)
    z=1.959963984540054;p=positive/n;den=1+z*z/n
    center=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return dict(positive=positive,n_valid=n,rate=p,ci95=[max(0.,center-half),min(1.,center+half)])


def prevalence(values,n_panel):
    assert len(values)<=n_panel
    valid=[v for v in values if v is not None]
    assert all(isinstance(v,(bool,np.bool_)) for v in valid)
    return dict(wilson(sum(valid),len(valid)),n_panel=n_panel,n_eligible=len(values),
                n_missing_eligible=len(values)-len(valid),n_ineligible=n_panel-len(values))


def _kappa(a,b):
    pa=a.mean(axis=-1);pb=b.mean(axis=-1)
    observed=(a==b).mean(axis=-1);expected=pa*pb+(1-pa)*(1-pb)
    valid=(pa>0)&(pa<1)&(pb>0)&(pb<1)&(expected<1)
    result=np.full(np.shape(pa),np.nan)
    np.divide(observed-expected,1-expected,out=result,where=valid)
    return result


def _rho(a,b):
    ra=rankdata(a,axis=-1);rb=rankdata(b,axis=-1)
    ra=ra-ra.mean(axis=-1,keepdims=True);rb=rb-rb.mean(axis=-1,keepdims=True)
    den=np.sqrt((ra*ra).sum(axis=-1)*(rb*rb).sum(axis=-1))
    result=np.full(np.shape(den),np.nan)
    np.divide((ra*rb).sum(axis=-1),den,out=result,where=den>0)
    return result


def agreement(rows,draws=10000):
    """One original S observation per source; both ears measured independently."""
    assert len({r['source_id'] for r in rows})==len(rows),'Repeated source in agreement'
    assert all(not r.get('repeat_id') and r.get('arm','S')=='S' for r in rows)
    valid=[r for r in rows if finite(r['score_a']) and finite(r['score_b'])
           and r['present_a'] is not None and r['present_b'] is not None]
    result=dict(n_eligible=len(rows),n_valid=len(valid),n_missing=len(rows)-len(valid),
                kappa=None,kappa_ci95=None,spearman=None,spearman_ci95=None,
                bootstrap_draws=draws,seed=SEED,unit='source',passed=False,
                gate='kappa>=0.40 OR Spearman>=0.50; CI descriptive')
    if len(valid)<2:
        return result
    a=np.array([r['present_a'] for r in valid],dtype=bool)
    b=np.array([r['present_b'] for r in valid],dtype=bool)
    sa=np.array([r['score_a'] for r in valid],dtype=float)
    sb=np.array([r['score_b'] for r in valid],dtype=float)
    indices=np.random.default_rng(SEED).integers(len(valid),size=(draws,len(valid)))
    for key,point,boot in [('kappa',_kappa(a,b),_kappa(a[indices],b[indices])),
                           ('spearman',_rho(sa,sb),_rho(sa[indices],sb[indices]))]:
        if np.isfinite(point):
            result[key]=float(point)
            finite_boot=boot[np.isfinite(boot)]
            result[key+'_bootstrap_valid']=len(finite_boot)
            if len(finite_boot)>=2:
                result[key+'_ci95']=np.quantile(finite_boot,[.025,.975]).tolist()
    result['passed']=bool((result['kappa'] is not None and result['kappa']>=.4)
                          or (result['spearman'] is not None and result['spearman']>=.5))
    return result


def attribution(presence,matches_input_label):
    assert set(presence)=={'X','V','Cv','S'}
    if presence['S'] is None:
        return 'NA'
    if not presence['S']:
        return 'not_present_in_S'
    if presence['X'] is None:
        return 'NA'
    if presence['X']:
        return 'not-fixed' if matches_input_label else 'pre-existing'
    if presence['Cv'] is None:
        return 'NA'
    if presence['Cv']:
        return 'codec'
    if presence['V'] is None:
        return 'NA'
    return 'codec×degradation' if presence['V'] else 'generator'


def select_groups(codes):
    """Follow the locked thresholds without choosing detector pairs on TEST."""
    eligible={k:v for k,v in codes.items() if v['train_pair'] and v['agreement_pass']
              and v['overall']['rate'] is not None}
    def rank(code):
        return (-eligible[code]['overall']['rate'],code)
    selected=[];threshold=.15;nv=False
    for threshold in [.15,.10]:
        candidates=sorted([k for k,v in eligible.items() if k!='E1' and v['overall']['rate']>=threshold],key=rank)
        selected=(['E1'] if 'E1' in eligible else [])+candidates[:(2 if 'E1' in eligible else 3)]
        novocal=[k for k in candidates if eligible[k]['no_vocal']['rate'] is not None
                 and eligible[k]['no_vocal']['rate']>=threshold]
        if novocal and not any(k in novocal for k in selected):
            if len(selected)<3:
                selected.append(novocal[0])
            else:
                selected[-1]=novocal[0]
        nv=any(k in novocal for k in selected)
        if len(selected)==3 and nv:
            break
    return dict(selected=selected,threshold=threshold,relaxed=threshold==.10,
                no_vocal_requirement_met=nv,three_group_requirement_met=len(selected)==3 and nv,
                E1_confirmed='E1' in eligible,
                runner_ups=[dict(code=k,train_pair=v['train_pair'],agreement_pass=v['agreement_pass'],
                                overall=v['overall'],no_vocal=v['no_vocal']) for k,v in sorted(codes.items()) if k not in selected])
