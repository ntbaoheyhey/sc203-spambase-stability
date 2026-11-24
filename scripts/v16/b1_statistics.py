"""Paired source-cluster statistics; no IO, scoring, tuning or gate changes."""
import numpy as np
from scipy.stats import t as student_t


def paired_summary(sample_ids, source_ids, method, comparator, higher_is_better,
                   seed=20261108, resamples=1000):
    if not isinstance(higher_is_better, bool):
        raise TypeError('Specify whether larger values mean improvement')
    if resamples != 1000 or seed != 20261108:
        raise ValueError('Fixed v16 resampling settings required')
    a=np.asarray(method,dtype=np.float64);b=np.asarray(comparator,dtype=np.float64)
    if a.ndim!=1 or a.shape!=b.shape or len(a)==0:
        raise ValueError('Nonempty matched one-dimensional scores required')
    if len(sample_ids)!=len(a) or len(source_ids)!=len(a) or len(set(sample_ids))!=len(a):
        raise ValueError('Unique matched sample IDs and source IDs required')
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError('Nonfinite/missing score: do not discard a sample')
    if any(s is None or str(s)=='' for s in source_ids):
        raise ValueError('Missing source identity')
    sources,ix=np.unique(np.asarray(source_ids,dtype=str),return_inverse=True)
    m=len(sources);n=np.bincount(ix,minlength=m).astype(np.float64)
    d=a-b;totals=np.bincount(ix,weights=d,minlength=m);delta=float(d.mean())
    result=dict(mean_method=float(a.mean()),mean_comparator=float(b.mean()),
        delta_method_minus_comparator=delta,n_samples=len(a),n_sources=m,
        higher_is_better=higher_is_better,bootstrap_resamples=resamples,seed=seed,
        ci_low=None,ci_high=None,cluster_se=None,one_sided_p=None,
        inference='INSUFFICIENT_SOURCES',ci_supports_improvement=False)
    if m<2:return result
    draws=np.random.default_rng(seed).integers(0,m,size=(resamples,m))
    boot=totals[draws].sum(1)/n[draws].sum(1)
    lo,hi=np.quantile(boot,[.025,.975])
    residual=totals-n*delta
    se=float(np.sqrt(m/(m-1)*np.sum(residual**2))/n.sum())
    sign=1 if higher_is_better else -1
    result.update(ci_low=float(lo),ci_high=float(hi),cluster_se=se,
        ci_supports_improvement=bool(lo>0 if higher_is_better else hi<0),
        inference='CLUSTER_T_APPROXIMATION' if se>0 else 'DEGENERATE_ZERO_SE')
    if se>0:
        result['one_sided_p']=float(student_t.sf(sign*delta/se,df=m-1))
    return result


def holm_adjust(planned_pvalues):
    """Full planned family; None reserves a slot at p=1 and stays non-estimable."""
    if not planned_pvalues:return {}
    keys=list(planned_pvalues)
    p=np.array([1. if planned_pvalues[k] is None else float(planned_pvalues[k]) for k in keys])
    if not np.isfinite(p).all() or ((p<0)|(p>1)).any():
        raise ValueError('Every p must be in [0,1] or None')
    order=np.argsort(p,kind='stable');m=len(p)
    adjusted=np.minimum(1.,np.maximum.accumulate(p[order]*(m-np.arange(m))))
    result={}
    for index,value in zip(order,adjusted):
        key=keys[index];missing=planned_pvalues[key] is None
        result[key]=dict(raw_p=None if missing else float(p[index]),
            adjusted_p=None if missing else float(value),family_size=m,
            reject_at_0p05=bool(not missing and value<=.05),
            nonestimable_slot_reserved=missing)
    return {k:result[k] for k in keys}
