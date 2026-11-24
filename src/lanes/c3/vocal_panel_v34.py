"""Three-separator DEV_FIT vocal distances and clean floors, resumable per arm/variant."""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path


def summarize(records,models,out,panel,reference='S'):
    import numpy as np
    from collections import defaultdict
    grouped=defaultdict(dict)
    for r in records:
        grouped[r['model'],r['arm'],r['source_id']][r['row_id']]=r
    targets=defaultdict(lambda: defaultdict(set))
    for item in panel:
        for arm in item['arms']:
            if arm!='C':
                targets[arm][item['source_id']].add(item['row_id'])
    summary,source_table=[],[]
    for model,arm in sorted((m,a) for m in models for a in targets):
        if reference == 'C_ORACLE_ROUNDTRIP' and not arm.startswith('IAD_ORACLE'):
            continue
        source_values, absolute = [], []
        pair_count = absolute_count = 0
        for sid,keys in sorted(targets[arm].items()):
            rows=grouped.get((model,arm,sid),{}); base=grouped.get((model,reference,sid),{})
            measured=[rows[k]['distance'] for k in sorted(keys) if rows.get(k,{}).get('distance') is not None]
            candidate=np.mean(measured) if len(measured)==len(keys) else None
            source=dict(source_id=sid,model=model,arm=arm,n_variants=len(keys),n_scored=len(measured),
                        d_arm=candidate,d_reference=None,floor=None,numerator=None,denominator=None)
            if reference=='S':
                source_table.append(source)
            if candidate is None:continue
            absolute.append(candidate)
            absolute_count += len(keys)
            if not keys.issubset(base):continue
            raw=[[base[k]['distance'], rows[k]['distance'],base[k]['floor']] for k in sorted(keys)]
            if any(v is None for row in raw for v in row):continue
            values=np.mean(raw,axis=0)
            source_values.append(values)
            source.update(d_reference=values[0],floor=values[2],numerator=values[0]-values[1],
                          denominator=values[0]-values[2])
            pair_count += len(keys)
        n=len(source_values)
        line=dict(model=model,arm=arm,reference_arm=reference,n_sources=n,n_pairs=pair_count,
                  n_target=len(targets[arm]),pairs_target=sum(map(len,targets[arm].values())),
                  n_arm_sources=len(absolute),n_arm_pairs=absolute_count,arm_distance=None,arm_lo=None,arm_hi=None,
                  mean_d_reference=None,mean_d_arm=None,
                  mean_floor=None,numerator=None,denominator=None,recovery=None,
                  recovery_lo=None,recovery_hi=None,absolute_lo=None,absolute_hi=None,undefined_draws=None)
        if absolute:
            line['arm_distance'] = np.mean(absolute)
        if len(absolute)>=2:
            ids=np.random.default_rng(20261120).integers(len(absolute),size=(10000,len(absolute)))
            line['arm_lo'],line['arm_hi']=np.quantile(np.asarray(absolute)[ids].mean(axis=1),[.025,.975])
        if n:
            values=np.array(source_values);s,a,f=values.mean(axis=0)
            line.update(mean_d_reference=s,mean_d_arm=a,mean_floor=f,numerator=s-a,denominator=s-f,
                        recovery=(s-a)/(s-f) if s>f else None)
            if n>=2:
                plan=np.random.default_rng(20261120).integers(n,size=(10000,n))
                ss,aa,ff=values[plan].mean(axis=1).T
                num=ss-aa;den=ss-ff;bad=int(np.sum(den<=0))
                lo,hi=np.quantile(num,[.025,.975]);line.update(absolute_lo=lo,absolute_hi=hi,undefined_draws=bad)
                if bad==0 and s>f:
                    lo,hi=np.quantile(num/den,[.025,.975]);line.update(recovery_lo=lo,recovery_hi=hi)
        summary.append(line)
    if summary:
        filename = 'vocal_summary.csv' if reference == 'S' else 'oracle_vocal_summary.csv'
        with (out/filename).open('w',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
    if source_table:
        with (out/'vocal_sources.csv').open('w',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=source_table[0]);w.writeheader();w.writerows(source_table)


def summarize_controls(records,models,rows,out):
    import numpy as np
    from collections import defaultdict
    by_source=defaultdict(list)
    for r in rows:
        by_source[r['source_id']].append(r['row_id'])
    arms={a for r in rows for a in r['arms']}
    pairs=[('IAD_SONIC_w'+a.rsplit('_w',1)[1],a) for a in sorted(arms)
           if a.startswith(('IAD_S_SONIC_w','IAD_SHUFFLE_SONIC_w'))]
    for candidate in sorted(arms):
        if candidate.startswith('IAD_PLABELS_VSTEM_SONIC_w'):
            weight = candidate.rsplit('_w', 1)[1]
            for family in ('IAD_SONIC','IAD_PNULL_VSTEM_SONIC','IAD_PLABELS_VNULL_SONIC'):
                reference = family+'_w'+weight
                if reference in arms:
                    pairs.append((candidate, reference))
    if 'DFT0_SONIC' in arms:
        pairs.extend((a,'DFT0_SONIC') for a in sorted(arms) if a.startswith('IAD_SONIC_w'))
        if 'X' in arms:pairs.append(('DFT0_SONIC','X'))
    if not pairs:
        return
    measured={(r['row_id'],r['arm'],r['model']):r for r in records}
    table=[]
    for model in models:
        for target,control in pairs:
            delta, ratio_inputs = [], []
            distance_pairs, recovery_pairs = 0, 0
            for sid,keys in sorted(by_source.items()):
                observations=[(measured.get((k,target,model),{}),measured.get((k,control,model),{})) for k in keys]
                if any(a.get('distance') is None or b.get('distance') is None for a,b in observations):
                    continue
                change=float(np.mean([a['distance']-b['distance'] for a,b in observations]))
                delta.append(change)
                distance_pairs+=len(keys)
                base=[measured.get((k,'S',model),{}) for k in keys]
                if all(r.get('floor') is not None and r.get('distance') is not None for r in base):
                    denom=float(np.mean([r['distance']-r['floor'] for r in base]))
                    ratio_inputs.append([-change,denom])
                    recovery_pairs+=len(keys)
            prefix=dict(model=model,arm=target,reference_arm=control,target_sources=len(by_source),seed=20261120)
            for metric,values,count in [('distance_delta',delta,distance_pairs),('recovery_delta',ratio_inputs,recovery_pairs)]:
                n=len(values)
                row=dict(prefix,metric=metric,n_sources=n,n_pairs=count,mean=None,lo=None,hi=None,
                         numerator=None,denominator=None,draws=0,undefined_draws=None)
                if n:
                    array=np.asarray(values)
                    point=array.mean(axis=0)
                    if metric=='distance_delta':
                        row['mean']=float(point)
                    else:
                        num,den=map(float,point)
                        row.update(mean=num/den if den>0 else None,numerator=num,denominator=den)
                    if n>=2:
                        draw=np.random.default_rng(20261120).integers(n,size=(10000,n))
                        sample=array[draw].mean(axis=1)
                        row.update(draws=len(draw),undefined_draws=0)
                        if metric=='recovery_delta':
                            den=sample[:,1]
                            row['undefined_draws']=int((den<=0).sum())
                            sample=np.divide(sample[:,0],den,out=np.full(len(den),np.nan),where=den>0)
                        if row['mean'] is not None and row['undefined_draws']==0:
                            row['lo'],row['hi']=np.quantile(sample,[.025,.975])
                table.append(row)
    with (out/'vocal_paired.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=table[0]);w.writeheader();w.writerows(table)


def waveform_key(pin):
    if pin.get('pcm_float32_sha256'):
        return 'pcm:'+pin['pcm_float32_sha256']
    return 'file:'+pin['sha256']


def summarize_focus_eq(records,models,rows,out):
    import numpy as np
    from collections import defaultdict
    candidate='DEEPAFX_ST_EQ'
    panel=defaultdict(list)
    for r in rows:
        if candidate in r['arms']:
            panel[r['source_id']].append(r['row_id'])
    if not panel:
        return
    assert len(panel)==9 and sum(map(len,panel.values()))==9
    measured={(r['row_id'],r['arm'],r['model']):r['distance'] for r in records}
    refs=['S','X','M1']+sorted({arm for r in rows for arm in r['arms'] if arm.startswith('BLEND_')})
    table=[]
    for model in models:
        for ref in refs:
            deltas, count = [], 0
            for _,keys in sorted(panel.items()):
                common=[(measured.get((k,candidate,model)),measured.get((k,ref,model))) for k in keys]
                if any(x is None or y is None for x,y in common):continue
                deltas.append(np.mean([x-y for x,y in common]))
                count+=len(keys)
            n=len(deltas)
            row=dict(model=model,arm=candidate,reference=ref,metric='distance_delta',n_sources=n,n_pairs=count,
                     target_sources=len(panel),target_pairs=9,mean=np.mean(deltas) if n else None,
                     lo=None,hi=None,draws=0,seed=20261120)
            if n>=2:
                plan=np.random.default_rng(20261120).integers(n,size=(10000,n))
                row['lo'],row['hi']=np.quantile(np.asarray(deltas)[plan].mean(axis=1),[.025,.975])
                row['draws']=len(plan)
            table.append(row)
    with (out/'vocal_focus_eq.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=table[0])
        writer.writeheader()
        writer.writerows(table)


def main(spec,out):
    started=time.monotonic();out.mkdir(exist_ok=True)
    rows=spec['rows']
    models=spec['pin']['models']
    lookup={r['row_id']:r for r in rows}
    assert len(lookup)==len(rows) and 0 < len(rows) <= 119
    nsources=len({r['source_id'] for r in rows})
    assert nsources <= 17
    records=[];seen=set();failures=[]
    known_distances = {}
    def previous_records():
        yield from spec.get('resume_rows', [])
        for key,arm,model,distance,floor in spec.get('resume_compact', []):
            row=lookup[key]
            yield dict(row_id=key,source_id=row['source_id'],arm=arm,model=model,
                       clean_sha=row['arms']['C']['sha256'],arm_sha=row['arms'][arm]['sha256'],
                       recipe=spec['recipe'],distance=distance,floor=floor)
        root=Path.cwd().parent/'input'
        for batch in spec.get('resume_refs', []):
            slug=batch['ref'].split('/')[1]
            path,=(p for p in root.rglob('vocal_panel/distances.jsonl') if slug in p.parts)
            with path.open() as f:
                count=0
                for line in f:
                    count+=1
                    yield json.loads(line)
            assert count==batch['complete']
    for rec in previous_records():
        k, a, m = rec['row_id'], rec['arm'], rec['model']
        if k not in lookup or a not in lookup[k]['arms']:
            continue
        if (m not in models or rec['source_id'] != lookup[k]['source_id'] or rec['recipe'] != spec['recipe']
                or rec['clean_sha'] != lookup[k]['arms']['C']['sha256'] or rec['arm_sha'] != lookup[k]['arms'][a]['sha256']):
            raise ValueError('Vocal checkpoint does not match the row, waveform or recipe')
        identity = rec['clean_sha'],m,waveform_key(lookup[k]['arms'][a])
        known_distances.setdefault(identity,rec['distance'])
        if (k,a,m) not in seen:
            records.append(rec)
            seen.add((k,a,m))
    expected={(r['row_id'],a,m) for r in rows for a in r['arms'] if a!='C' for m in models}
    def checkpoint(ngpu):
        result=dict(status='COMPLETE' if seen==expected else 'PARTIAL',expected=len(expected),complete=len(seen),
                    source_count=nsources,models=models,failures=failures,gpus=ngpu,wall_s=time.monotonic()-started)
        temporary=out/'result.tmp'
        temporary.write_text(json.dumps(result,allow_nan=False))
        temporary.replace(out/'result.json')
    def report(ngpu):
        summarize(records,models,out,rows)
        summarize(records,models,out,rows,reference='C_ORACLE_ROUNDTRIP')
        summarize_controls(records,models,rows,out)
        summarize_focus_eq(records,models,rows,out)
        checkpoint(ngpu)
    if spec.get('summary_only'):
        report(0)
        return
    with (out/'distances.jsonl').open('w') as fp:
        for r in records:
            fp.write(json.dumps(r,allow_nan=False)+'\n')
    checkpoint(None)
    for name,body in spec['files'].items():
        dest=Path(name);assert not dest.is_absolute() and '..' not in dest.parts
        dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.eval.extractors import prepare_runtime,ResidualExtractor
    from localisation_metric_helpers import distance
    pin=spec['pin'];models=pin['models']
    assets,_=prepare_runtime(pin,spec['bundle'])
    import numpy as np
    import soundfile as sf
    import torch
    ngpu=torch.cuda.device_count();assert ngpu>=1
    checkpoint(ngpu)
    from concurrent.futures import ThreadPoolExecutor
    devices = {m: i%ngpu for i,m in enumerate(models)}
    nets={m:ResidualExtractor(m,assets,Path.cwd(),device='cuda:'+str(i%ngpu)) for i,m in enumerate(models)}
    pool = ThreadPoolExecutor(max_workers=ngpu)
    def vocals(waveform, needed):
        def on_device(device, names):
            with torch.cuda.device(device):
                return {name:nets[name](waveform)[0][0].copy() for name in names}
        groups = {d:[m for m in needed if devices[m]==d] for d in set(devices.values())}
        futures = [pool.submit(on_device,d,names) for d,names in groups.items() if names]
        return {m:stem for future in futures for m,stem in future.result().items()}
    input_root=Path.cwd().parent/'input'
    cache={}
    def wave(pin):
        name=pin['path'];key=(name,pin['sha256'])
        if key not in cache:
            for f in input_root.rglob(name):
                if f.is_file() and hashlib.sha256(f.read_bytes()).hexdigest()==key[1]:
                    cache[key]=f;break
            else:raise FileNotFoundError(name)
        y,sr=sf.read(cache[key],always_2d=True,dtype='float32')
        assert sr==44100 and y.shape in ((1320960,2),(1323000,2)) and np.isfinite(y).all()
        return np.ascontiguousarray(y[:1320960].T)
    last_clean=None
    with (out/'distances.jsonl').open('a',buffering=1) as fp:
        for row in rows:
            k=row['row_id'];sid=row['source_id'];clean=row['arms']['C']
            if time.monotonic()-started>spec['worker_seconds']:break
            if all((k,a,m) in seen for a in row['arms'] if a!='C' for m in models):continue
            if clean['sha256']!=last_clean:
                y=wave(clean)
                stems=vocals(y, models)
                floors={}
                for m in models:
                    cross=[distance(stems[m],stems[n]) for n in models if n!=m]
                    floors[m]=max(spec['calibration'][m],*cross) if None not in cross else None
                last_clean=clean['sha256']
                cached_distances={(m,arm_sha):d for (clean_sha,m,arm_sha),d in known_distances.items()
                                  if clean_sha == clean['sha256']}
            for a,p in row['arms'].items():
                if a=='C' or time.monotonic()-started>spec['worker_seconds']:continue
                todo=[m for m in models if (k,a,m) not in seen]
                if not todo:continue
                try:
                    identity=waveform_key(p)
                    uncached=[m for m in todo if (m,identity) not in cached_distances]
                    if uncached:
                        for m,v in vocals(wave(p),uncached).items():
                            cached_distances[m,identity]=distance(v,stems[m])
                    for m in todo:
                        key=(m,identity)
                        rec=dict(recipe=spec['recipe'],source_id=sid,row_id=k,model=m,arm=a,arm_sha=p['sha256'],
                                 clean_sha=clean['sha256'],distance=cached_distances[key],floor=floors[m])
                        fp.write(json.dumps(rec,allow_nan=False)+'\n');records.append(rec);seen.add((k,a,m))
                except (ValueError,FileNotFoundError,RuntimeError) as exc:
                    failures.append(dict(row_id=k,arm=a,error=type(exc).__name__,detail=str(exc)[:160]))
            checkpoint(ngpu)
            print('Vocal',k,len(seen),'of',len(expected),flush=True)
    pool.shutdown()
    report(ngpu)
