"""Independently check C1-106 from original per-variant correct-X and IAD-S scores."""
import csv
import json
import math
from pathlib import Path

import numpy as np


STRENGTHS = (0,250,500,750,1000)
METRICS = ('pq','mel_ssim','mmsnr')
FAMILIES = ('IAD_SONIC','IAD_S_SONIC')
DRAWS, SEED = 10000, 20261120


def mounted(root, ref, relative):
    slug = ref.split('/')[1]
    path, = (p for p in root.rglob(relative) if slug in p.parts)
    return path


def read_originals(root, spec):
    scores = {}
    for family, ref in zip(FAMILIES, (spec['original'], spec['control'])):
        path = mounted(root,ref,'batch_v34/scores.jsonl')
        status = json.loads((path.parent/'result.json').read_text())
        assert status['status']=='COMPLETE' and not status['failures'] and status['split_lock']==spec['lock']
        seen = set()
        with path.open() as stream:
            for line in stream:
                row = json.loads(line)
                key,arm,component = row['row_id'],row['arm'],row['component']
                assert spec['members'][key]['source_id']==row['source_id'] and row['plan_id']==status['plan_id']
                assert arm in {f'{family}_w{w:04d}' for w in STRENGTHS}
                slot=(key,arm,component)
                assert slot not in seen and component in ('pq','fast')
                seen.add(slot)
                record = scores.setdefault((key,arm),{})
                for metric in (('pq',) if component=='pq' else METRICS[1:]):
                    value=row['values'][metric]
                    assert metric not in record and math.isfinite(value)
                    record[metric]=value
        assert len(seen)==status['complete']==status['requested']
        if family==FAMILIES[1]:
            aliases={tuple(r) for r in status['pcm_aliases']}
            assert aliases=={(k,'IAD_S_SONIC_w0000','IAD_SONIC_w0000') for k in spec['members']}
            for k,arm,original in aliases:
                assert (k,arm) not in scores
                scores[k,arm]=scores[k,original]
    assert len(scores)==224*2*5 and all(len(metrics)==3 for metrics in scores.values())
    return scores


def match_one(target, curve):
    """Enumerate adjacent w segments, including descending and flat segments."""
    candidates=[]
    for left,right in zip(curve,curve[1:]):
        span=right[0]-left[0]
        if abs(span)<1e-12:
            if abs(target[0]-left[0])<1e-12:
                candidates.extend((left[1:],right[1:]))
        elif min(left[0],right[0])<=target[0]<=max(left[0],right[0]):
            fraction=(target[0]-left[0])/span
            candidates.append(left[1:]+fraction*(right[1:]-left[1:]))
    if not candidates:
        return (np.nan,np.nan)
    return target[1:]-np.max(candidates,axis=0)


def main(spec,out):
    assert Path.cwd().parts==(Path.cwd().anchor,'kaggle','working')
    root=Path.cwd().parent/'input'
    records=read_originals(root,spec)
    members=spec['members']
    focus={k for k,r in members.items() if r['vocal_label']=='vocal' or
           (r['types'] in (['dark'],['xband'],['comp'],['volume']) and not r['hidden_clipping'][0])}
    results=[]
    for scope,eligible in [('DEV_FIT32',set(members)),('FOCUS_union',focus)]:
        ids=sorted({members[k]['source_id'] for k in eligible})
        n=len(ids)
        assert (n,len(eligible))==((32,224) if scope=='DEV_FIT32' else (28,140))
        source=np.empty((n,2,len(STRENGTHS),len(METRICS)))
        for i,sid in enumerate(ids):
            keys=sorted(k for k in eligible if members[k]['source_id']==sid)
            for f,family in enumerate(FAMILIES):
                for j,w in enumerate(STRENGTHS):
                    arm=f'{family}_w{w:04d}'
                    source[i,f,j]=[math.fsum(records[k,arm][m] for k in keys)/len(keys) for m in METRICS]
        draws=np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
        counts=np.zeros((DRAWS+1,n),dtype=np.int16)
        counts[0]=1
        np.add.at(counts[1:],(np.arange(DRAWS)[:,None],draws),1)
        means=(counts @ source.reshape(n,-1) / n).reshape(DRAWS+1,2,len(STRENGTHS),len(METRICS))
        assert np.array_equal(means[:,0,0],means[:,1,0])
        common=dict(scope=scope,n_sources=n,n_pairs=len(eligible),draws=DRAWS,seed=SEED)
        direct=means[:,0,-1]-means[:,1,-1]
        for m,metric in enumerate(METRICS):
            lo,hi=np.percentile(direct[1:,m],[2.5,97.5])
            results.append(dict(common,arm='IAD_SONIC_w1000',reference='IAD_S_SONIC_w1000',metric=metric,
                                mean_delta=direct[0,m],lo=lo,hi=hi,estimate_status='FULL'))
        for j,w in enumerate(STRENGTHS):
            delta=np.asarray([match_one(m[0,j],m[1]) for m in means])
            for column,metric in enumerate(METRICS[1:]):
                point=delta[0,column]
                valid=delta[1:,column]
                valid=valid[np.isfinite(valid)]
                defined=bool(np.isfinite(point))
                lo,hi=np.percentile(valid,[2.5,97.5]) if len(valid) else (None,None)
                unconditional=defined and len(valid)==DRAWS
                results.append(dict(common,arm=f'IAD_SONIC_w{w:04d}',reference='IAD_S_AT_MATCHED_PQ',metric=metric,
                                    mean_delta=point if defined else None,lo=lo if unconditional else None,
                                    hi=hi if unconditional else None,conditional_lo=lo,conditional_hi=hi,
                                    target_pq=means[0,0,j,0],min_grid_pq=means[0,1,:,0].min(),
                                    max_grid_pq=means[0,1,:,0].max(),supported_draws=len(valid),
                                    undefined_draws=DRAWS-len(valid),estimate_status='SUPPORTED' if defined else 'OUTSIDE_SUPPORT'))
    assert len(results)==26
    # Use the earlier table only after recomputing all statistics and deciding support.
    with mounted(root,spec['published'],'devfit32/e3_paired.csv').open() as f:
        earlier={(r['scope'],r['arm'],r['reference'],r['metric']):r for r in csv.DictReader(f) if not r['label']}
    for row in results:
        expected=earlier[tuple(row[k] for k in ('scope','arm','reference','metric'))]
        equal=expected['status']==row['estimate_status']
        for key in ('n_sources','n_pairs','draws','seed','supported_draws','undefined_draws'):
            if key in row: equal &= int(expected[key])==row[key]
        errors=[]
        for key in ('mean_delta','lo','hi','conditional_lo','conditional_hi','target_pq','min_grid_pq','max_grid_pq'):
            if key not in row: continue
            if row[key] is None or expected[key]=='':
                equal &= row[key] is None and expected[key]==''
            else:
                errors.append(abs(row[key]-float(expected[key])))
        row['max_abs_difference']=max(errors,default=0.)
        row['k4_status']='MATCH' if equal and row['max_abs_difference']<=1e-10 else 'REVIEW'
    out.mkdir(exist_ok=True)
    with (out/'iad_s_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in results for k in row)))
        writer.writeheader()
        writer.writerows(results)
