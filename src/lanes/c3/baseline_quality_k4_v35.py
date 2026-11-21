"""Independent full-DEV_FIT quality contrasts for POST and DFT0 against S (C1-144)."""
import csv
import itertools
import json
import math
from collections import defaultdict

import numpy as np
from threadpoolctl import threadpool_limits

from fad_k4_v34 import DRAWS, SEED, mounted, original_vectors, sample_rows, svd_distance


ARMS = ('POST','DFT0_SONIC')


def read_measurements(spec,root):
    members=spec['rows']
    plan=spec['baseline_quality_k4']
    scores={}

    def add_scalar(key,sid,arm,metric,val):
        assert members[key]['source_id']==sid and math.isfinite(val)
        if scores.setdefault((key,arm,metric),val)!=val:
            raise ValueError(f'Conflicting {metric} measurement for {key}/{arm}')

    for key,sid,metric,val in plan['reference_scalars']:
        add_scalar(key,sid,'S',metric,val)
    raw_ref=json.loads(mounted(root,spec['e2_reference'],'c3-v33-devfit-scores/result.json').read_text())
    assert raw_ref['status']=='COMPLETE' and raw_ref['split_lock_sha256']==spec['lock']
    for record in raw_ref['rows']:
        if record['arm']=='S':
            assert record['split']=='DEV_FIT' and record['score_support']==[0,1320960]
            add_scalar(record['row_id'],record['source_id'],'S','pq',record['audiobox']['PQ'])
            add_scalar(record['row_id'],record['source_id'],'S','visqol',record['visqol']['value'])
    vectors={slot:v for slot,v in original_vectors(root,spec).items() if slot[1] in ('C','S')}
    for batch in plan['batches']:
        path=mounted(root,batch['ref'],'batch_v34/scores.jsonl')
        manifest=json.loads(path.with_name('result.json').read_text())
        assert manifest['status']=='COMPLETE' and not manifest['failures']
        assert manifest['plan_id']==batch['plan_id'] and manifest['split_lock']==spec['lock']
        seen=set()
        with path.open() as stream:
            for line in stream:
                row=json.loads(line)
                key,arm,metric=row['row_id'],row['arm'],row['component']
                assert members[key]['source_id']==row['source_id'] and row['plan_id']==batch['plan_id']
                assert (key,arm,metric) not in seen
                seen.add((key,arm,metric))
                if arm not in batch['arms'] or metric not in batch['components']:
                    continue
                val=row['values'][metric]
                if metric=='clap':
                    vector=np.asarray(val,dtype=np.float64)
                    assert vector.shape==(512,) and np.isfinite(vector).all() and (key,arm) not in vectors
                    vectors[key,arm]=vector
                else:
                    add_scalar(key,row['source_id'],arm,metric,val)
        assert len(seen)==batch['requested']==manifest['complete']==manifest['requested']
    assert scores.keys()=={(k,a,m) for k in members for a in ('S',*ARMS) for m in ('pq','visqol')}
    assert vectors.keys()=={(k,a) for k in members for a in ('C','S',*ARMS)}
    return scores,vectors


def quality_contrasts(groups,scores,vectors,draws):
    ordered=[k for keys in groups for k in keys]
    offsets=np.cumsum([0,*map(len,groups)])
    indices=[np.arange(start,end) for start,end in zip(offsets,offsets[1:])]
    clean=np.asarray([vectors[keys[0],'C'] for keys in groups],dtype=np.float64)
    assert all(np.array_equal(vectors[k,'C'],clean[i]) for i,keys in enumerate(groups) for k in keys)
    matrices={a:np.asarray([vectors[k,a] for k in ordered],dtype=np.float64) for a in ('S',*ARMS)}
    fad_deltas={a:np.empty(len(draws)+1) for a in ARMS}
    with threadpool_limits(limits=1):
        for i,selection in enumerate(itertools.chain([np.arange(len(groups))],draws)):
            sample=sample_rows(selection,indices)
            baseline=svd_distance(matrices['S'],clean,sample)
            for arm in ARMS:
                fad_deltas[arm][i]=svd_distance(matrices[arm],clean,sample)-baseline
            if i and i%2000==0:
                print('Paired baseline FAD draws',i,flush=True)
    rows=[]
    for arm in ARMS:
        for metric in ('pq','visqol','fad_clap'):
            if metric=='fad_clap':
                point=fad_deltas[arm][0]
                boot=fad_deltas[arm][1:]
            else:
                changes=np.array([math.fsum(scores[k,arm,metric]-scores[k,'S',metric] for k in keys)/len(keys)
                                  for keys in groups])
                point=math.fsum(changes)/len(changes)
                boot=changes[draws].mean(axis=1)
            assert np.isfinite(point) and np.isfinite(boot).all()
            lo,hi=np.percentile(boot,[2.5,97.5])
            rows.append(dict(scope='DEV_FIT32',arm=arm,reference='S',metric=metric,n_sources=len(groups),
                             n_pairs=len(ordered),seed=SEED,draws=len(draws),mean=point,lo=lo,hi=hi))
    return rows


def verify_baseline_quality(spec,root,out):
    scores,vectors=read_measurements(spec,root)
    by_source=defaultdict(list)
    for k,member in sorted(spec['rows'].items()):
        by_source[member['source_id']].append(k)
    groups=[by_source[s] for s in sorted(by_source)]
    assert len(groups)==32 and all(len(keys)==7 for keys in groups)
    rng=np.random.Generator(np.random.PCG64(SEED))
    draws=rng.integers(len(groups),size=(DRAWS,len(groups)))
    rows=quality_contrasts(groups,scores,vectors,draws)
    release=spec['baseline_quality_k4']
    published={(r['arm'],r['metric']):r for r in release['published']}
    assert len(published)==len(rows)==6
    for r in rows:
        old=published[r['arm'],r['metric']]
        error=max(abs(r[k]-float(old[k])) for k in ('mean','lo','hi'))
        same=all(str(r[k])==str(old[k]) for k in ('scope','reference','n_sources','n_pairs'))
        r.update(release_commit=release['commit'],split_lock=spec['lock'],max_abs_difference=error,
                 k4_status='MATCH' if same and error<=(1e-8 if r['metric']=='fad_clap' else 1e-10) else 'REVIEW')
    out.mkdir(exist_ok=True)
    with (out/'baseline_quality_k4.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
