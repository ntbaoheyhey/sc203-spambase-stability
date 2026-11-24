"""Frozen W3 descriptive summaries; imported only by Kaggle workers/tests."""
import numpy as np
from method_v25i_stats import fad, reference_fad

ARMS=('C','X','V','Cv','S')
SEED=20261116


def validate_tables(whole,segments,local,sample,repeats):
    expected={r['sample_id']:r for r in sample}
    assert len(expected)==len(sample)==len({r['source_id'] for r in sample}), 'Duplicate source/sample'
    repeat_map={r['repeat_id']:r['sample_id'] for r in repeats}
    assert len(repeat_map)==len(repeats) and set(repeat_map.values())<=set(expected)
    originals={};repeat_count=0
    for table,times in [(whole,[None]),(segments,list(range(0,30,5))),(local,list(range(30)))]:
        indexed={}
        for row in table:
            item=expected[row['item_id']]
            assert row['source_id']==item['source_id'] and row['cell']==item['cell']
            assert row['arm'] in ARMS and row['valid_frames']==1320960 and row['trim_frames']==2040
            repeat=row['repeat_id'];start=row.get('start_s')
            assert start in times
            if repeat is not None:assert repeat_map.get(repeat)==row['item_id'], 'Unknown repeat'
            key=(row['item_id'],row['arm'],repeat,start)
            assert key not in indexed, 'Duplicate observation'
            indexed[key]=row
        wanted={(item,arm,None,t) for item in expected for arm in ARMS for t in times}
        wanted|={(item,arm,rep,t) for rep,item in repeat_map.items() for arm in ARMS for t in times}
        assert set(indexed)==wanted, 'Missing/extra arm, source or time window'
        for rep,item in repeat_map.items():
            for arm in ARMS:
                for t in times:
                    a=indexed[(item,arm,rep,t)].copy();b=indexed[(item,arm,None,t)].copy()
                    a.pop('repeat_id');b.pop('repeat_id')
                    assert a==b, 'Independent repeat drift'
                    repeat_count+=1
        if times==[None]:
            originals={sid:{arm:indexed[(sid,arm,None,None)] for arm in ARMS} for sid in expected}
    return originals,repeat_count


def flatten(row,segment=False):
    v=row if segment else row['values']
    result={k:v[k] for k in ('mel_ssim','kl_x1000')}
    result.update({k:v[k] for k in (('pq',) if segment else ('PQ','PC','CE','CU'))})
    q=v['visqol'];result['visqol']=q.get('value') if isinstance(q,dict) else q
    result.update({'local_'+k:value for k,value in v.get('local',{}).items()})
    if not segment:result.update({'attribute_'+k:value for k,value in v['attributes'].items()})
    return result


def interval(values,draws=10000,seed=SEED):
    values=np.asarray([np.nan if v is None else v for v in values],dtype=np.float64)
    valid=values[np.isfinite(values)]
    result=dict(n_total=len(values),n_valid=len(valid),n_missing=len(values)-len(valid),mean=None,ci95=None)
    if len(valid):result['mean']=float(valid.mean())
    if len(valid)>=2:
        indices=np.random.default_rng(seed).integers(len(valid),size=(draws,len(valid)))
        result['ci95']=np.quantile(valid[indices].mean(axis=1),[.025,.975]).tolist()
    return result


def scalar_summary(rows,draws=10000):
    assert rows and all(set(r)==set(ARMS) for r in rows)
    keys=sorted(set.intersection(*(set(r[a]) for r in rows for a in ARMS)))
    absolute={a:{} for a in ARMS};contrasts={a:{} for a in ['V','X','Cv']}
    for key in keys:
        arrays={a:np.array([np.nan if r[a][key] is None else r[a][key] for r in rows],dtype=np.float64) for a in ARMS}
        for a in ARMS:absolute[a][key]=interval(arrays[a],draws)
        for a in contrasts:contrasts[a][key]=interval(arrays['S']-arrays[a],draws)
    return dict(absolute=absolute,contrasts_S_minus=contrasts,scalar_draws=draws)


def summarize(originals,ids,scalar_draws=10000,fad_draws=2000,fad_engine='pinned_reference'):
    assert fad_engine in ['pinned_reference','thin_svd']
    evaluate=reference_fad if fad_engine=='pinned_reference' else fad
    rows=[{a:flatten(originals[s][a]) for a in ARMS} for s in ids]
    result=scalar_summary(rows,scalar_draws)
    clean=np.asarray([originals[s]['C']['values']['clap'] for s in ids],dtype=np.float64)
    assert len(ids)>=2 and clean.ndim==2 and np.isfinite(clean).all()
    indices=np.random.default_rng(SEED+1).integers(len(ids),size=(fad_draws,len(ids)))
    points={};boot={};parity={}
    for a in ('X','V','Cv','S'):
        values=np.asarray([originals[s][a]['values']['clap'] for s in ids],dtype=np.float64)
        assert values.shape==clean.shape and np.isfinite(values).all()
        pinned=reference_fad(values,clean);accelerated=fad(values,clean)
        points[a]=pinned if fad_engine=='pinned_reference' else accelerated
        parity[a]=abs(accelerated-pinned)
        if fad_engine=='thin_svd':
            assert parity[a]<1e-6, 'Actual-cohort FAD parity failed'
        boot[a]=np.array([evaluate(values[ix],clean[ix]) for ix in indices])
        result['absolute'][a]['fad']=dict(mean=points[a],ci95=np.quantile(boot[a],[.025,.975]).tolist(),n_valid=len(ids))
    for a in ['V','X','Cv']:
        result['contrasts_S_minus'][a]['fad']=dict(mean=points['S']-points[a],
            ci95=np.quantile(boot['S']-boot[a],[.025,.975]).tolist(),n_valid=len(ids))
    result.update(n_sources=len(ids),fad_draws=fad_draws,accelerated_fad_parity=parity,
        fad_engine=fad_engine,accelerated_fad_used=fad_engine=='thin_svd',seed=SEED,
        bootstrap_unit='source',ci_scope='descriptive unadjusted 95%; no method selection',
        fad_limitation='finite-sample bias remains; set-level only; bootstrap does not debias')
    return result
