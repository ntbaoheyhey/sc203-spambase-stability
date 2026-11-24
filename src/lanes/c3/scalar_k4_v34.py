"""Recompute the DEV_FIT32 paper points directly from the recorded scalar observations."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np


METRICS = ('pq','mel_ssim','mmsnr')
XBAND = 'attr.xband.cosine_abs_error_after'
ARMS = [f'IAD_SONIC_w{w:04d}' for w in (0,250,500,750,1000)]
SEED = 20261120
DRAWS = 10000


def mounted(root,ref,relative):
    slug = ref.split('/')[1]
    path, = (p for p in root.rglob(relative) if slug in p.parts)
    return path


def source_estimate(keys, members, scores, reference, arm, metric, contrast):
    groups=defaultdict(list)
    for key in sorted(keys):
        x = scores[key,arm][metric]
        if contrast:
            x -= reference[key][metric]
        assert math.isfinite(x)
        groups[members[key]['source_id']].append(x)
    source_means=np.array([math.fsum(groups[s])/len(groups[s]) for s in sorted(groups)])
    n=len(source_means)
    rng=np.random.Generator(np.random.PCG64(SEED))
    sampled=rng.integers(n,size=(DRAWS,n))
    multiplicities=np.zeros((DRAWS,n),dtype=np.int16)
    np.add.at(multiplicities,(np.arange(DRAWS)[:,None],sampled),1)
    boot=multiplicities @ source_means / n
    lo,hi=np.percentile(boot,[2.5,97.5])
    return dict(n_sources=n,n_pairs=len(keys),mean=math.fsum(source_means)/n,lo=float(lo),hi=float(hi))


def read_table(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def check_post(spec, root, out):
    keys, members = spec['items'], spec['members']
    original = mounted(root, spec['post'], 'batch_v34/scores.jsonl')
    meta = json.loads(original.with_name('result.json').read_text())
    assert meta['status'] == 'COMPLETE' and meta['split_lock'] == spec['lock'] and not meta['failures']
    ref_path = mounted(root, spec['reference'], 'c3-v33-devfit-scores/result.json')
    ref_batch = json.loads(ref_path.read_text())
    assert ref_batch['status'] == 'COMPLETE' and ref_batch['split_lock_sha256'] == spec['lock']
    reference = {}
    for r in ref_batch['rows']:
        key = r['row_id']
        if r['arm'] != 'S' or key not in keys:
            continue
        assert key not in reference and r['source_id'] == members[key]['source_id']
        assert r['score_support'] == [0,1320960] and r['split'] == 'DEV_FIT'
        assert all(r['audio_pins'][a]['sha256'] == keys[key][a] for a in ('C','S'))
        reference[key] = dict(pq=r['audiobox']['PQ'], visqol=r['visqol']['value'])
    assert reference.keys() == keys.keys()
    scores = {}
    with original.open() as stream:
        for line in stream:
            r = json.loads(line)
            k, m = r['row_id'], r['component']
            assert r['arm'] == 'POST' and r['plan_id'] == meta['plan_id'] and m in ('pq','visqol')
            binding = meta['post_scores'][k]
            assert (binding['candidate_sha256'], binding['clean_sha256']) == (keys[k]['POST'], keys[k]['C'])
            assert r['source_id'] == members[k]['source_id']
            values = scores.setdefault((k,'POST'), {})
            assert m not in values
            values[m] = r['values'][m]
    assert len(scores) == 28 and all(set(v) == {'pq','visqol'} for v in scores.values())
    rows = []
    for metric in ('pq','visqol'):
        stats = source_estimate(keys, members, scores, reference, 'POST', metric, True)
        assert stats['n_sources'] == 4 and stats['n_pairs'] == 28
        rows.append(dict(arm='POST', reference='S', metric=metric, draws=DRAWS, seed=SEED, **stats))
    published = {r['metric']: r for r in read_table(original.with_name('post_summary.csv')) if r['reference'] == 'S'}
    for row in rows:
        old = published[row['metric']]
        same = all(int(old[k]) == row[k] for k in ('n_sources','n_pairs','draws','seed'))
        error = max(abs(float(old[k]) - row[k]) for k in ('mean','lo','hi'))
        row.update(max_abs_difference=error, k4_status='MATCH' if same and error <= 1e-10 else 'REVIEW')
    out.mkdir(exist_ok=True)
    with (out/'post_k4.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def read_component_batch(root, ref, lock, members, arms, *, expected_plan=None):
    path=mounted(root,ref,'batch_v34/scores.jsonl')
    meta=json.loads((path.parent/'result.json').read_text())
    assert meta['status']=='COMPLETE' and meta['split_lock']==lock and not meta['failures']
    if expected_plan is not None:
        assert meta['plan_id']==expected_plan
    scores,seen={},set()
    with path.open() as stream:
        for line in stream:
            r=json.loads(line)
            key,arm,component=r['row_id'],r['arm'],r['component']
            assert members[key]['source_id']==r['source_id'] and arm in arms and component in ('pq','fast')
            assert r['plan_id']==meta['plan_id'] and (key,arm,component) not in seen
            seen.add((key,arm,component))
            result=scores.setdefault((key,arm),{})
            assert not result.keys() & r['values'].keys()
            result.update(r['values'])
    n=len(members)*len(arms)
    assert len(seen)==meta['requested']==meta['complete']==2*n and len(scores)==n
    assert all(all(math.isfinite(v[m]) for m in METRICS) for v in scores.values())
    return scores


def read_practical_e3(root, ref, lock, members):
    return read_component_batch(root,ref,lock,members,ARMS)


def locked_focus(members):
    singles={k for k,r in members.items() if len(r['types'])==1 and not r['hidden_clipping'][0]}
    focus={k for k,r in members.items() if r['vocal_label']=='vocal'} | {
        k for k in singles if members[k]['types'][0] in ('dark','xband','comp','volume')}
    return singles,focus


def check_dft0(spec,root,out):
    members=spec['members']
    arm,ref='IAD_SONIC_w0250','DFT0_SONIC'
    scores=read_practical_e3(root,spec['original'],spec['lock'],members)
    control=read_component_batch(root,spec['dft0'],spec['lock'],members,[ref])
    baseline={k:control[k,ref] for k in members}
    _,focus=locked_focus(members)
    rows=[]
    for scope,keys,expected in [('DEV_FIT32',set(members),(32,224)),('FOCUS_union',focus,(28,140))]:
        for metric in METRICS:
            stats=source_estimate(keys,members,scores,baseline,arm,metric,True)
            assert (stats['n_sources'],stats['n_pairs'])==expected
            rows.append(dict(scope=scope,arm=arm,reference=ref,metric=metric,**stats,draws=DRAWS,seed=SEED))
    published=read_table(mounted(root,spec['published'],'devfit32/e3_paired.csv'))
    for row in rows:
        matches=[r for r in published if r['label']=='' and all(r[k]==row[k] for k in ('scope','arm','reference','metric'))]
        original,=matches
        same=original['coverage']=='FULL' and all(int(original[k])==row[k] for k in ('n_sources','n_pairs','draws','seed'))
        error=max(abs(row[k]-float(original[f])) for k,f in [('mean','mean_delta'),('lo','lo'),('hi','hi')])
        row.update(max_abs_difference=error,k4_status='MATCH' if same and error<=1e-10 else 'REVIEW')
    out.mkdir(exist_ok=True)
    with (out/'dft0_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def check_vocal_recovery(spec, root, out):
    practical = 'practical_vocal' in spec
    ref, arm = ('S','IAD_SONIC_w0250') if practical else ('C_ORACLE_ROUNDTRIP','IAD_ORACLE_w1000')
    items, models = spec['items'], spec['models']
    by_source = defaultdict(list)
    for key,item in sorted(items.items()):
        by_source[item['source_id']].append(key)
    n = len(by_source)
    assert n==(17 if practical else 2) and all(len(keys)==7 for keys in by_source.values())
    path = mounted(root,spec['practical_vocal' if practical else 'oracle_vocal'],'vocal_panel/distances.jsonl')
    def measurements(records):
        slots = {}
        for r in records:
            k,a,m = r['row_id'],r['arm'],r['model']
            if a not in (ref,arm):
                continue
            item = items[k]
            if (m not in models or item['source_id']!=r['source_id'] or item['pins']['C']!=r['clean_sha']
                    or item['pins'][a]!=r['arm_sha'] or (k,a,m) in slots):
                raise ValueError('Unexpected raw vocal distance for '+arm)
            slots[k,a,m] = (r['distance'],r['floor'],r['recipe'])
        return slots
    with path.open() as stream:
        latest = measurements(map(json.loads,stream))
    earlier = measurements(spec.get('prior_distances',[]))
    assert all(latest.get(slot)==value for slot,value in earlier.items())
    raw = {**latest,**earlier}
    assert raw.keys()=={(k,a,m) for k in items for a in (ref,arm) for m in models}
    assert len({v[2] for v in raw.values()})==1
    published = {r['model']:r for r in read_table(path.with_name('vocal_summary.csv' if practical else 'oracle_vocal_summary.csv'))
                 if r['arm']==arm and r['reference_arm']==ref}
    # Use source multiplicities to recompute the ratio of means on every draw.
    draws = np.random.Generator(np.random.PCG64(SEED)).integers(n,size=(DRAWS,n))
    counts = np.column_stack([(draws==i).sum(axis=1) for i in range(n)])
    results = []
    fields = ('numerator','denominator','recovery')
    for model in models:
        paired = []
        for sid,keys in sorted(by_source.items()):
            num, den = [], []
            for k in keys:
                clean, floor, _ = raw[k,ref,model]
                candidate = raw[k,arm,model][0]
                num.append(clean-candidate)
                den.append(clean-floor)
            paired.append([math.fsum(num)/len(keys),math.fsum(den)/len(keys)])
        estimates = np.asarray(paired)
        num, den = estimates.mean(axis=0)
        boot_num, boot_den = (counts @ estimates / n).T
        assert den>0 and np.isfinite(boot_num).all() and np.all(boot_den>0)
        row = dict(model=model,arm=arm,reference_arm=ref,n_sources=n,n_pairs=len(items),draws=DRAWS,seed=SEED)
        if practical:
            row.update(raw_distance_rows=sum(m==model for _,_,m in raw),undefined_draws=int((boot_den<=0).sum()))
        else:
            row.update(original_rows=sum(m==model for _,_,m in earlier),
                       additional_rows=sum(m==model for _,_,m in raw.keys()-earlier.keys()))
        for name,point,samples in zip(fields,(num,den,num/den),(boot_num,boot_den,boot_num/boot_den)):
            row[name] = point
            row[name+'_lo'],row[name+'_hi'] = np.percentile(samples,[2.5,97.5])
        report = published[model]
        assert (int(report['n_sources']),int(report['n_pairs']),int(report['undefined_draws']))==(n,len(items),0)
        compared = {k:k for k in (*fields,'recovery_lo','recovery_hi')}
        compared.update(numerator_lo='absolute_lo',numerator_hi='absolute_hi')
        row['max_abs_diff'] = max(abs(row[k]-float(report[v])) for k,v in compared.items())
        row['status'] = 'MATCH' if row['max_abs_diff']<=1e-12 else 'MISMATCH'
        results.append(row)
    out.mkdir(exist_ok=True)
    with (out/('practical_vocal_k4.csv' if practical else 'oracle_vocal_k4.csv')).open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)


check_oracle_vocal = check_vocal_recovery


def main(spec,out):
    root=Path.cwd().parent/'input'
    assert Path.cwd().parts == (Path.cwd().anchor, 'kaggle', 'working') and root.is_dir()
    if 'oracle_vocal' in spec or 'practical_vocal' in spec:
        return check_vocal_recovery(spec,root,out)
    if 'post' in spec:
        return check_post(spec, root, out)
    if 'dft0' in spec:
        return check_dft0(spec,root,out)
    members,s=spec['members'],spec['reference']
    scores=read_practical_e3(root,spec['original'],spec['lock'],members)
    all_keys=set(members)
    singles,focus=locked_focus(members)
    xband={k for k in singles if members[k]['types']==['xband']}
    rows=[]
    def add(scope,keys,arm,metric,vs_s):
        row=source_estimate(keys,members,scores,s,arm,metric,vs_s)
        expected={'DEV_FIT32':(32,224),'FOCUS_union':(28,140),'locked_single_xband':(8,9)}
        assert (row['n_sources'],row['n_pairs'])==expected[scope]
        rows.append(dict(scope=scope,arm=arm,reference='S' if vs_s else 'ABSOLUTE',metric=metric,
                         **row,draws=DRAWS,seed=SEED))
    for arm in ARMS:
        for metric in METRICS:
            add('DEV_FIT32',all_keys,arm,metric,False)
    for metric in METRICS:
        add('DEV_FIT32',all_keys,ARMS[-1],metric,True)
    for arm in ARMS[-2:]:
        add('FOCUS_union',focus,arm,'kl',True)
    add('locked_single_xband',xband,ARMS[-1],XBAND,True)
    add('locked_single_xband',xband,ARMS[-1],XBAND,False)

    # Only now read the exploratory numbers for comparison at their published precision.
    directory=mounted(root,spec['published'],'devfit32/arm_summary.csv').parent
    absolute={r['metric']:r for r in read_table(directory/'arm_summary.csv') if r['cohort']=='DEV_FIT32'}
    paired={(r['scope'],r['arm'],r['reference'],r['metric']):r for r in read_table(directory/'e3_paired.csv')}
    typed={(r['scope'],r['label'],r['arm'],r['reference'],r['metric']):r for r in read_table(directory/'e3_type_errors.csv')}
    for row in rows:
        scope,arm,ref,metric=(row[k] for k in ('scope','arm','reference','metric'))
        row.update(max_abs_difference=None,status='INDEPENDENT_ABSOLUTE')
        if scope=='locked_single_xband' and ref=='ABSOLUTE':
            continue
        if scope=='locked_single_xband':
            original=typed['locked_single','xband',arm,ref,metric]
            fields=('delta_error','lo','hi')
            coverage=int(original['n_sources'])==row['n_sources']
        elif ref=='ABSOLUTE':
            original=absolute[metric]
            fields=tuple(arm+'_'+f for f in ('mean','lo','hi'))
            coverage=(int(original[arm+'_n']),int(original[arm+'_pairs']))==(row['n_sources'],row['n_pairs'])
        else:
            original=paired[scope,arm,ref,metric]
            fields=('mean_delta','lo','hi')
            coverage=(int(original['n_sources']),int(original['n_pairs']))==(row['n_sources'],row['n_pairs'])
        error=max(abs(row[k]-float(original[f])) for k,f in zip(('mean','lo','hi'),fields))
        row.update(max_abs_difference=error,status='MATCH' if coverage and error<=1e-10 else 'REVIEW')
    out.mkdir(exist_ok=True)
    with (out/'scalar_k4.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
