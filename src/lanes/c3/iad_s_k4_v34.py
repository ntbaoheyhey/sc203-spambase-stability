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


def crossing_segments(target_pq, curve):
    for i,(left,right) in enumerate(zip(curve,curve[1:])):
        span=right[0]-left[0]
        if span==0:
            if target_pq==left[0]:
                yield i,0.,1.
        elif min(left[0],right[0])<=target_pq<=max(left[0],right[0]):
            fraction=(target_pq-left[0])/span
            yield i,fraction,fraction


def match_one(target, curve):
    """Use the strongest fidelity separately for each endpoint across all crossings."""
    candidates=[]
    for i,lo,hi in crossing_segments(target[0],curve):
        left,right=curve[i,1:],curve[i+1,1:]
        candidates.append(left+lo*(right-left))
        if hi!=lo:
            candidates.append(right)
    if not candidates:
        return np.full(len(target)-1,np.nan)
    return target[1:]-np.max(candidates,axis=0)


def strength_intervals(target_pq, curve):
    intervals = []
    for i,lo,hi in crossing_segments(target_pq,curve):
        left,right = (i+lo)/(len(curve)-1),(i+hi)/(len(curve)-1)
        if intervals and left<=intervals[-1][1]:
            intervals[-1][1] = max(right,intervals[-1][1])
        else:
            intervals.append([left,right])
    return intervals


def add_shuffle(root,spec,records):
    path = mounted(root,spec['shuffle'],'batch_v34/scores.jsonl')
    status = json.loads(path.with_name('result.json').read_text())
    assert status['plan_id']=='cba123553f7686d02522d6f56755aba5d4dd1106a315dc913d1527a6b8f653c9'
    assert status['split_lock']==spec['lock'] and not status['failures']
    with path.open() as stream:
        for r in map(json.loads,stream):
            k,a,c = r['row_id'],r['arm'],r['component']
            if not a.startswith('IAD_SHUFFLE_SONIC_w') or c not in ('pq','fast'):
                continue
            assert spec['members'][k]['source_id']==r['source_id'] and r['plan_id']==status['plan_id']
            slot=records.setdefault((k,a),{})
            for metric in (('pq',) if c=='pq' else METRICS[1:]):
                value = r['values'][metric]
                assert metric not in slot and math.isfinite(value)
                slot[metric] = value
    for k,a,original in status['pcm_aliases']:
        assert a.replace('IAD_SHUFFLE_SONIC_w','IAD_SONIC_w')==original and (k,a) not in records
        records[k,a] = records[k,original]
    assert all(set(records[k,f'IAD_SHUFFLE_SONIC_w{w:04d}'])==set(METRICS) for k in spec['members'] for w in STRENGTHS)


def add_visqol(root,spec,records):
    for key,arm,value in spec['e3_visqol']:
        assert 'visqol' not in records[key,arm] and math.isfinite(value)
        records[key,arm]['visqol']=value
    for family,ref in [(FAMILIES[1],spec['visqol_control']),('IAD_SHUFFLE_SONIC',spec['shuffle'])]:
        path=mounted(root,ref,'batch_v34/scores.jsonl')
        status=json.loads(path.with_name('result.json').read_text())
        assert status['status']=='COMPLETE' and not status['failures'] and status['split_lock']==spec['lock']
        aliases={tuple(r) for r in status['pcm_aliases']}
        assert aliases=={(k,family+'_w0000','IAD_SONIC_w0000') for k in spec['members']}
        arms={f'{family}_w{w:04d}' for w in STRENGTHS[1:]}
        with path.open() as stream:
            for r in map(json.loads,stream):
                if r['component']!='visqol' or r['arm'] not in arms:
                    continue
                key,arm=r['row_id'],r['arm']
                assert r['source_id']==spec['members'][key]['source_id'] and r['plan_id']==status['plan_id']
                value=r['values']['visqol']
                assert math.isfinite(value) and 'visqol' not in records[key,arm]
                records[key,arm]['visqol']=value
    assert all('visqol' in r for r in records.values())


def export_xband_visqol(members,records,out):
    keys=sorted(k for k,r in members.items() if r['types']==['xband'] and not r['hidden_clipping'][0])
    ids=[members[k]['source_id'] for k in keys]
    assert len(keys)==9 and len(set(ids))==8
    with (out/'xband_visqol_variants.csv').open('w',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('row_id','source_id','n_variants','arm','w','pcm_alias_of','visqol'))
        for key,sid in zip(keys,ids):
            for family in FAMILIES:
                for w in STRENGTHS:
                    arm=f'{family}_w{w:04d}'
                    alias='IAD_SONIC_w0000' if family==FAMILIES[1] and w==0 else ''
                    writer.writerow((key,sid,ids.count(sid),arm,w/1000,alias,records[key,arm]['visqol']))


def check_conditioning(means, common, ids, spec, metrics=METRICS[1:]):
    target = means[:,0,1]
    curves = means[:,1],means[:,2]
    gaps = [np.asarray([match_one(t,c) for t,c in zip(target,curve)]) for curve in curves]
    iad_ok, shuffle_ok = [np.isfinite(g[1:,0]) for g in gaps]
    both = iad_ok & shuffle_ok
    lower = np.minimum(gaps[0],gaps[1])
    joint = lower[1:][both]
    intervals = [strength_intervals(target[0,0],curve[0]) for curve in curves]
    counts = dict(both_supported=int(both.sum()),iads_only=int((iad_ok & ~shuffle_ok).sum()),
                  shuffle_only=int((shuffle_ok & ~iad_ok).sum()),neither=int((~iad_ok & ~shuffle_ok).sum()))
    positivity='positive_draws' if metrics==('visqol',) else 'both_fidelities_positive'
    counts[positivity]=int((joint>0).all(axis=1).sum())
    result=[]
    for j,metric in enumerate(metrics):
        lo,hi=np.percentile(joint[:,j],[2.5,97.5])
        row=dict(common,arm='IAD_SONIC_w0250',metric=metric,target_pq=target[0,0],**counts,
                 e3_minus_iads=gaps[0][0,j],e3_minus_shuffle=gaps[1][0,j],smaller_gap=lower[0,j],
                 conditional_lo=lo,conditional_hi=hi,
                 iads_w_intervals=json.dumps(intervals[0]),shuffle_w_intervals=json.dumps(intervals[1]),
                 donor_seed=20333,donor_request_sha256=spec['donor_request_sha256'])
        expected=next(r for r in spec['reported'] if r['scope']==common['scope'] and r['metric']==metric)
        equal = all(int(expected[k])==row[k] for k in ('n_sources','n_pairs','draws','seed',*counts))
        if metric!='visqol':
            equal &= expected['source_ids'].split()==ids
        differences = [abs(row[k]-float(expected[k])) for k in
                       ('target_pq','e3_minus_iads','e3_minus_shuffle','smaller_gap','conditional_lo','conditional_hi')]
        if metric=='visqol':
            row['target_visqol']=float(target[0,1])
            differences.append(abs(row['target_visqol']-float(expected['target_visqol'])))
        for key,actual in zip(('iads_w_intervals','shuffle_w_intervals'),intervals):
            saved=json.loads(expected[key])
            equal &= len(saved)==len(actual)
            differences.extend(abs(a-b) for x,y in zip(saved,actual) for a,b in zip(x,y))
        row['max_abs_difference']=max(differences)
        row['k4_status']='MATCH' if equal and row['max_abs_difference']<=1e-10 else 'REVIEW'
        result.append(row)
    return result


def main(spec,out):
    assert Path.cwd().parts==(Path.cwd().anchor,'kaggle','working')
    root=Path.cwd().parent/'input'
    records=read_originals(root,spec)
    families = FAMILIES
    if 'shuffle' in spec:
        add_shuffle(root,spec,records)
        families = (*FAMILIES,'IAD_SHUFFLE_SONIC')
    members=spec['members']
    metrics=METRICS
    if 'e3_visqol' in spec:
        add_visqol(root,spec,records)
        metrics=('pq','visqol')
    focus={k for k,r in members.items() if r['vocal_label']=='vocal' or
           (r['types'] in (['dark'],['xband'],['comp'],['volume']) and not r['hidden_clipping'][0])}
    results=[]
    for scope,eligible in [('DEV_FIT32',set(members)),('FOCUS_union',focus)]:
        ids=sorted({members[k]['source_id'] for k in eligible})
        n=len(ids)
        assert (n,len(eligible))==((32,224) if scope=='DEV_FIT32' else (28,140))
        source=np.empty((n,len(families),len(STRENGTHS),len(metrics)))
        for i,sid in enumerate(ids):
            keys=sorted(k for k in eligible if members[k]['source_id']==sid)
            for f,family in enumerate(families):
                for j,w in enumerate(STRENGTHS):
                    arm=f'{family}_w{w:04d}'
                    source[i,f,j]=[math.fsum(records[k,arm][m] for k in keys)/len(keys) for m in metrics]
        draws=np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
        counts=np.zeros((DRAWS+1,n),dtype=np.int16)
        counts[0]=1
        np.add.at(counts[1:],(np.arange(DRAWS)[:,None],draws),1)
        means=(counts @ source.reshape(n,-1) / n).reshape(DRAWS+1,len(families),len(STRENGTHS),len(metrics))
        assert np.array_equal(means[:,0,0],means[:,1,0])
        common=dict(scope=scope,n_sources=n,n_pairs=len(eligible),draws=DRAWS,seed=SEED)
        if 'shuffle' in spec:
            results.extend(check_conditioning(means,common,ids,spec,metrics[1:]))
            continue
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
    if 'shuffle' in spec:
        assert len(results)==2*(len(metrics)-1)
        out.mkdir(exist_ok=True)
        filename='conditioning_k4.csv'
        if 'e3_visqol' in spec:
            export_xband_visqol(members,records,out)
            filename='conditioning_visqol_k4.csv'
        with (out/filename).open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=results[0])
            writer.writeheader()
            writer.writerows(results)
        return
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
