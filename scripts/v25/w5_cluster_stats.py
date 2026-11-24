"""Source-clustered descriptive W5 estimates with explicit missing support."""
from collections import defaultdict
import numpy as np

SEED=20261116
ATTRIBUTIONS=('pre-existing','not-fixed','codec','codec×degradation','generator','NA')


def _groups(rows):
    groups=defaultdict(list);seen=set()
    for row in rows:
        key=(row['source_id'],row['item_id'])
        assert key not in seen,'Duplicate source variant'
        seen.add(key);groups[row['source_id']].append(row)
    return {sid:groups[sid] for sid in sorted(groups)}


def _mean(values,axis=-1):
    valid=np.isfinite(values);den=valid.sum(axis=axis)
    out=np.full(np.shape(den),np.nan)
    np.divide(np.where(valid,values,0.).sum(axis=axis),den,out=out,where=den>0)
    return out


def _estimate(values,draws):
    assert draws>=100
    array=np.asarray(values,dtype=float);valid=np.isfinite(array)
    point=float(_mean(array)) if valid.any() else None
    result=dict(estimate=point,ci95=None,bootstrap_valid=0,bootstrap_draws=draws,seed=SEED,
        unit='source',n_sources=len(array),n_valid_sources=int(valid.sum()),n_missing_sources=int((~valid).sum()))
    if valid.sum()<2:return result
    indices=np.random.default_rng(SEED).integers(len(array),size=(draws,len(array)))
    boot=_mean(array[indices],axis=1);boot=boot[np.isfinite(boot)]
    result['bootstrap_valid']=len(boot)
    if len(boot)>=2:result['ci95']=np.quantile(boot,[.025,.975]).tolist()
    return result


def prevalence(rows,draws=10000):
    groups=_groups(rows);means=[];coverage=[]
    for sid,items in groups.items():
        assert all(r['present'] is None or isinstance(r['present'],bool) for r in items)
        assert all(r['eligible'] or r['present'] is None for r in items)
        values=[r['present'] for r in items if r['present'] is not None]
        means.append(float(np.mean(values)) if values else np.nan)
        coverage.append(dict(source_id=sid,n_variants=len(items),n_eligible=sum(r['eligible'] for r in items),
            n_valid=len(values),n_positive=sum(values)))
    summary=_estimate(means,draws)
    summary.update(n_variants=len(rows),n_eligible_variants=sum(r['eligible'] for r in rows),
        n_valid_variants=sum(r['n_valid'] for r in coverage),n_positive_variants=sum(r['n_positive'] for r in coverage),
        n_missing_variants=sum(r['eligible'] and r['present'] is None for r in rows),
        n_ineligible_variants=sum(not r['eligible'] for r in rows),source_coverage=coverage,
        estimand='mean source prevalence conditional on at least one known variant; equal known-variant weight within source')
    return summary


def paired_difference(first,second,draws=10000):
    ga,gb=_groups(first),_groups(second)
    assert set(ga)==set(gb),'Paired source sets differ'
    means=[];coverage=[]
    for sid,items in ga.items():
        a={r['item_id']:r for r in items};b={r['item_id']:r for r in gb[sid]}
        assert set(a)==set(b),'Paired variants differ'
        values=[]
        for key in sorted(a):
            x,y=a[key]['present'],b[key]['present']
            assert x is None or isinstance(x,bool)
            assert y is None or isinstance(y,bool)
            assert a[key]['eligible'] or x is None
            assert b[key]['eligible'] or y is None
            if x is not None and y is not None:values.append(int(x)-int(y))
        means.append(float(np.mean(values)) if values else np.nan)
        coverage.append(dict(source_id=sid,n_variants=len(a),n_paired_variants=len(values)))
    result=_estimate(means,draws)
    result.update(n_paired_variants=sum(r['n_paired_variants'] for r in coverage),source_coverage=coverage,
        estimand='first minus second; matched variants within source, then equal source weight')
    return result


def attribution_shares(rows,draws=10000):
    assert draws>=100
    groups=_groups(rows);den=[];numerators={k:[] for k in ATTRIBUTIONS};positive=0
    for items in groups.values():
        for row in items:
            assert row['present'] is None or isinstance(row['present'],bool)
            assert row['eligible'] or row['present'] is None
            if row['present'] is True:assert row['attribution'] in ATTRIBUTIONS
        present=[r for r in items if r['present'] is True];positive+=len(present)
        den.append(len(present)/len(items))
        for key in ATTRIBUTIONS:numerators[key].append(sum(r['attribution']==key for r in present)/len(items))
    denominator=np.asarray(den,dtype=float);base=float(denominator.sum())
    indices=np.random.default_rng(SEED).integers(len(den),size=(draws,len(den))) if den else None
    boot_den=denominator[indices].sum(axis=1) if den else np.zeros(draws)
    valid=boot_den>0;result={}
    for key,values in numerators.items():
        value=np.asarray(values,dtype=float)
        row=dict(share=float(value.sum()/base) if base else None,ci95=None,
            n_positive_variants=positive,n_sources=len(den),n_sources_with_positive=int((denominator>0).sum()),
            bootstrap_draws=draws,bootstrap_valid=int(valid.sum()),seed=SEED,unit='source',unknown_kept_in_denominator=True)
        if (denominator>0).sum()>=2 and valid.sum()>=2:
            boot=value[indices].sum(axis=1)[valid]/boot_den[valid]
            row['ci95']=np.quantile(boot,[.025,.975]).tolist()
        result[key]=row
    return result
