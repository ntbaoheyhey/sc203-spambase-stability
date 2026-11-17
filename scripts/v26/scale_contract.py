"""K1+ scale gates and source-paired pinned-FAD bootstrap; Kaggle only."""
from pathlib import Path
import hashlib
import math

SEED=20261117
DRAWS=10000
MARGINS=dict(visqol=-.02,pq=-.05,mel_ssim=-.005,kl=.05,fad=.02)


def finite_interval(row, n):
    return (row.get('n')==n and row.get('mean') is not None and math.isfinite(row['mean'])
            and isinstance(row.get('ci95'),list) and len(row['ci95'])==2
            and all(v is not None and math.isfinite(v) for v in row['ci95'])
            and row['ci95'][0]<=row['ci95'][1])


def scale_decision(target,whole,fad,runtime,*,n_sources=64):
    assert Path('/kaggle/input').exists()
    assert n_sources==64
    required_target=['pq','visqol'];required_whole=['visqol','pq','mel_ssim','kl']
    missing=[f'tail:{m}' for m in required_target if not finite_interval(target.get(m,{}),n_sources)]
    missing += [f'whole:{m}' for m in required_whole if not finite_interval(whole.get(m,{}),n_sources)]
    if not finite_interval(fad,n_sources) or fad.get('draws')!=DRAWS or fad.get('engine')!='pinned_reference':missing.append('whole:fad')
    if not runtime.get('complete') or runtime.get('n_sources')!=n_sources:missing.append('runtime')
    if missing:return dict(verdict='INCONCLUSIVE',reason='missing_or_invalid_required_evidence',missing=missing,all_noninferiority_pass=False)
    gains=[m for m in required_target if target[m]['ci95'][0]>0]
    ni={m:(whole[m]['ci95'][1]<=MARGINS[m] if m=='kl' else whole[m]['ci95'][0]>=MARGINS[m]) for m in required_whole}
    ni['fad']=fad['ci95'][1]<=MARGINS['fad']
    return dict(verdict='WIN' if gains and all(ni.values()) else 'NULL',
        reason='target_superiority_and_all_whole_clip_noninferiority' if gains and all(ni.values()) else 'fully_observed_scale_did_not_meet_WIN',
        winning_endpoints=gains,noninferiority=ni,all_noninferiority_pass=all(ni.values()),
        margins=MARGINS,raw=True,source_count=n_sources,bootstrap_draws=DRAWS,
        primary_fix='S_on',baseline='S_off',target_region='tail',multiplicity='OR of two preregistered primary endpoints; no extra claims')


def fad_shard(embeddings,start,stop,*,draws=DRAWS,seed=SEED):
    assert Path('/kaggle/input').exists()
    import numpy as np
    from pinned_fad import frechet_distance
    arrays={key:{arm:np.asarray(value,dtype=np.float64) for arm,value in group.items()} for key,group in embeddings.items()}
    assert set(arrays)=={'raw','aligned'} and 0<=start<stop<=draws
    n=arrays['raw']['C'].shape[0]
    assert n>=2
    for group in arrays.values():
        assert set(group)=={'C','S_on','S_off'}
        assert all(a.ndim==2 and a.shape==group['C'].shape and a.shape[0]==n and np.isfinite(a).all() for a in group.values())
    indices=np.random.default_rng(seed).integers(n,size=(draws,n))
    digest=hashlib.sha256(np.asarray(indices,dtype='<i8').tobytes()).hexdigest()
    points={key:{arm:frechet_distance(group[arm],group['C']) for arm in ['S_on','S_off']} for key,group in arrays.items()}
    records=[]
    for index in range(start,stop):
        ix=indices[index];row=dict(draw=index)
        for key,group in arrays.items():
            # Resample all arms and C by exactly the same source indices.
            left=frechet_distance(group['S_on'][ix],group['C'][ix])
            right=frechet_distance(group['S_off'][ix],group['C'][ix])
            row[key]=dict(S_on=left,S_off=right,delta=left-right)
        records.append(row)
    return dict(n_sources=n,draws=draws,start=start,stop=stop,seed=seed,
        indices_sha256=digest,points=points,records=records,engine='pinned_reference')


def merge_fad_shards(shards, expected):
    """Reject incomplete or differently bound draws before computing either CI."""
    assert Path('/kaggle/input').exists()
    import numpy as np
    ids=expected['source_ids'];assert len(ids)==len(set(ids))==64
    assert len(shards)==10 and {s['part'] for s in shards}==set(range(10))
    indices=np.random.default_rng(SEED).integers(64,size=(DRAWS,64))
    digest=hashlib.sha256(np.asarray(indices,dtype='<i8').tobytes()).hexdigest()
    bindings=['source_ids','cohort_sha256','evaluator_binding','embeddings_sha256',
              'pinned_fad_sha256','contract_sha256']
    points=shards[0]['points'];versions={s['numpy_version'] for s in shards}
    assert len(versions)==1
    assert set(points)=={'raw','aligned'}
    for group in points.values():
        assert set(group)=={'S_on','S_off'} and all(math.isfinite(v) for v in group.values())
    records=[]
    for shard in sorted(shards,key=lambda s:s['part']):
        assert shard['status']=='COMPLETE_K1PLUS_SCALE_FAD_SHARD'
        assert shard['engine']=='pinned_reference' and shard['n_sources']==64
        assert shard['draws']==DRAWS and shard['seed']==SEED
        assert shard['start']==1000*shard['part'] and shard['stop']==shard['start']+1000
        assert shard['indices_sha256']==digest and shard['points']==points
        assert all(shard[k]==expected[k] for k in bindings)
        rows=shard['records'];assert [r['draw'] for r in rows]==list(range(shard['start'],shard['stop']))
        for row in rows:
            for alignment in ['raw','aligned']:
                values=row[alignment]
                assert set(values)=={'S_on','S_off','delta'} and all(math.isfinite(v) for v in values.values())
                assert abs(values['delta']-(values['S_on']-values['S_off']))<=1e-12
        records.extend(rows)
    assert [r['draw'] for r in records]==list(range(DRAWS))
    result={}
    for alignment in ['raw','aligned']:
        values=[row[alignment]['delta'] for row in records]
        point=points[alignment]['S_on']-points[alignment]['S_off']
        result[alignment]=dict(n=64,mean=point,estimate_kind='cohort_FAD_difference',
            ci95=np.quantile(values,[.025,.975]).tolist(),draws=DRAWS,seed=SEED,
            engine='pinned_reference',arm_points=points[alignment],indices_sha256=digest,
            unit='source',bootstrap_scope='paired C/S_on/S_off; identical raw/aligned draws',
            finite_sample_bias_removed=False)
    return result
