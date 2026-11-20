"""Three-separator DEV_FIT vocal distances and clean floors, resumable per arm/variant."""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path


def summarize(records,models,out,reference='S'):
    import numpy as np
    from collections import defaultdict
    grouped=defaultdict(dict)
    for r in records:
        grouped[r['model'],r['arm'],r['source_id']][r['row_id']]=r
    summary=[]
    for model,arm in sorted({(m,a) for m,a,s in grouped}):
        if reference == 'C_ORACLE_ROUNDTRIP' and not arm.startswith('IAD_ORACLE'):
            continue
        source_values=[]
        for m,a,sid in sorted(grouped):
            if (m,a)!=(model,arm):continue
            rows=grouped[m,a,sid]; base=grouped.get((m,reference,sid),{})
            if len(rows)!=7 or rows.keys()!=base.keys():continue
            raw=[[base[k]['distance'], rows[k]['distance'],rows[k]['floor']] for k in sorted(rows)]
            if any(v is None for row in raw for v in row):continue
            source_values.append(np.mean(raw,axis=0))
        n=len(source_values)
        line=dict(model=model,arm=arm,reference_arm=reference,n_sources=n,n_target=17,mean_d_reference=None,mean_d_arm=None,
                  mean_floor=None,numerator=None,denominator=None,recovery=None,
                  recovery_lo=None,recovery_hi=None,absolute_lo=None,absolute_hi=None,undefined_draws=None)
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


def main(spec,out):
    started=time.monotonic();out.mkdir(exist_ok=True)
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
    rows=spec['rows']; assert len(rows)==119 and len({r['source_id'] for r in rows})==17
    lookup={r['row_id']:r for r in rows}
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
    records=[];seen=set();failures=[]
    known_distances = {}
    for rec in spec.get('resume_rows', []):
        k, a, m = rec['row_id'], rec['arm'], rec['model']
        if k not in lookup or a not in lookup[k]['arms']:
            continue
        if rec['recipe'] != spec['recipe'] or rec['clean_sha'] != lookup[k]['arms']['C']['sha256'] or rec['arm_sha'] != lookup[k]['arms'][a]['sha256']:
            raise ValueError('Vocal checkpoint does not match the waveform or separation recipe')
        if (k,a,m) not in seen:
            records.append(rec)
            seen.add((k,a,m))
        known_distances[rec['clean_sha'],m,rec['arm_sha']] = rec['distance']
    expected={(r['row_id'],a,m) for r in rows for a in r['arms'] if a!='C' for m in models}
    last_clean=None
    with (out/'distances.jsonl').open('w',buffering=1) as fp:
        for r in records:fp.write(json.dumps(r,allow_nan=False)+'\n')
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
                    y=wave(p)
                    uncached=[m for m in todo if (m,p['sha256']) not in cached_distances]
                    for m,v in vocals(y,uncached).items():
                        cached_distances[m,p['sha256']]=distance(v,stems[m])
                    for m in todo:
                        key=(m,p['sha256'])
                        rec=dict(recipe=spec['recipe'],source_id=sid,row_id=k,model=m,arm=a,arm_sha=p['sha256'],
                                 clean_sha=clean['sha256'],distance=cached_distances[key],floor=floors[m])
                        fp.write(json.dumps(rec,allow_nan=False)+'\n');records.append(rec);seen.add((k,a,m))
                except (ValueError,FileNotFoundError,RuntimeError) as exc:
                    failures.append(dict(row_id=k,arm=a,error=type(exc).__name__,detail=str(exc)[:160]))
            print('Vocal',k,len(seen),'of',len(expected),flush=True)
    pool.shutdown()
    summarize(records,models,out)
    summarize(records,models,out,reference='C_ORACLE_ROUNDTRIP')
    result=dict(status='COMPLETE' if seen==expected else 'PARTIAL',expected=len(expected),complete=len(seen),
                source_count=17,models=models,failures=failures,gpus=ngpu,wall_s=time.monotonic()-started)
    (out/'result.json').write_text(json.dumps(result))
