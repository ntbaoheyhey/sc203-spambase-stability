"""Score D3 vocal stems using the pinned native worker, with the paired source-level decision inputs."""
import csv
import hashlib
import json
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path


CANDIDATES=('SEP_SM','SEP_SM_V')


def save_csv(path, rows):
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


def main(spec,out):
    started=time.monotonic()
    assert Path.cwd().parts==(Path.cwd().anchor,'kaggle','working')
    root=Path.cwd().parent/'input'
    for name,code in spec['files'].items():
        path=Path(name)
        assert name.startswith('src/lanes/c3/') and '..' not in path.parts
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(code)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.eval import extractors, vocal_worker_v33
    physical=subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True).splitlines()
    # The render outputs contain two extra copies of the same weight. Resolve only that
    # asset against its canonical private notebook; keep the native digest check intact.
    original_locator=extractors.mounted
    weights={r['file']:r['sha256'] for r in spec['demucs_checkpoints']}
    def locate(pattern, digest):
        if pattern not in weights:
            return original_locator(pattern,digest)
        assert digest==weights[pattern]
        match,=(p for p in root.rglob(pattern) if spec['checkpoint_owner_slug'] in p.parts and extractors.sha(p)==digest)
        return match
    extractors.mounted=locate
    native=spec['native']
    items={item['row_id']:item for item in native['items']}
    out.mkdir(exist_ok=True)
    scores={}
    failures=[]
    model_calls=0
    def accept(row):
        key,arm=row['row_id'],row['arm']
        assert key in items and arm in ('S',*CANDIDATES) and row['source_id']==items[key]['source_id']
        assert row['score_support']==[0,1320960] and row['split_lock_sha256']==native['split_lock_sha256']
        assert row['vocal']['pin']==native['vocal_pin'] and row['source_hashes']==native['source_hashes']
        assert all(row['audio_pins'][a]['sha256']==items[key]['arms'][a]['sha256'] for a in ('C','X',arm))
        slot=(key,arm)
        assert slot not in scores
        scores[slot]=dict(value=row['vocal']['mmsnr']['value'],clean_stem=row['vocal']['clean_vocal_pcm_sha256'],
                          origin='native')
    if spec.get('resume'):
        slug=spec['resume'].split('/')[1]
        for path in root.rglob('rows.jsonl'):
            if slug not in path.parts or not ('d3_vocal' in path.parts or path.parent.name=='c3-v33-vocal'):
                continue
            with path.open() as f:
                for line in f:
                    accept(json.loads(line))
    initial=len(scores)
    phase=0
    def run_native(keys,arms):
        nonlocal phase,model_calls
        phase+=1
        selected=[dict(items[k],arms={a:items[k]['arms'][a] for a in ('C','X',*arms)}) for k in keys]
        sub=dict(native,items=selected,candidate_arms=list(arms))
        sub['request_sha256']=hashlib.sha256(json.dumps([spec['original_request_sha256'],keys,arms]).encode()).hexdigest()
        vocal_worker_v33.main(sub)
        folder=out/f'native_{phase}'
        Path('c3-v33-vocal').rename(folder)
        result=json.loads((folder/'result.json').read_text())
        failures.extend(result['failures'])
        model_calls+=result['model_calls']
        for row in result['rows']:
            accept(row)
    pending=defaultdict(list)
    for k in items:
        todo=tuple(a for a in CANDIDATES if (k,a) not in scores)
        if todo:
            pending[todo].append(k)
    for arms,keys in pending.items():
        run_native(keys,arms)
    fresh_s=[]
    reused=0
    for k,baseline in spec['baseline'].items():
        if (k,'S') in scores:
            continue
        clean={scores[k,a]['clean_stem'] for a in CANDIDATES if (k,a) in scores}
        if clean=={baseline['clean_stem']}:
            scores[k,'S']=dict(baseline,origin='original_reference')
            reused+=1
        else:
            fresh_s.append(k)
    if fresh_s:
        run_native(fresh_s,('S',))
    import numpy as np
    import torch
    assert torch.cuda.is_available()
    variants=[]
    for k,item in items.items():
        for arm in ('S',*CANDIDATES):
            row=scores.get((k,arm),{})
            variants.append(dict(row_id=k,source_id=item['source_id'],arm=arm,vocal_mmsnr=row.get('value'),
                                 origin=row.get('origin','MISSING')))
    save_csv(out/'d3_vocal_variants.csv',variants)
    source_rows,summary=[],[]
    for arm in CANDIDATES:
        pairs=[]
        for q in sorted((v for v in spec['quality'] if v['arm']==arm),key=lambda v:v['source_id']):
            sid=q['source_id']
            keys=[k for k,i in items.items() if i['source_id']==sid]
            valid=[k for k in keys if all(scores.get((k,a),{}).get('value') is not None for a in (arm,'S'))]
            assert len(keys)==7
            delta=float(np.mean([scores[k,arm]['value']-scores[k,'S']['value'] for k in valid])) if len(valid)==7 else None
            pq=float(q['delta'])
            source_rows.append(dict(arm=arm,reference='S',source_id=sid,n_vocal_pairs=len(valid),
                                    mix_pq_delta=pq,vocal_mmsnr_delta=delta))
            if delta is not None:
                pairs.append([pq,delta])
        row=dict(arm=arm,reference='S',n_sources=len(pairs),n_pairs=7*len(pairs),target_sources=2,
                 mix_pq_delta=None,pq_lo=None,pq_hi=None,vocal_mmsnr_delta=None,vocal_lo=None,vocal_hi=None,
                 mean_pq_ge_minus_005=None,vocal_lower_gt_zero=None,draws=0,seed=20261120)
        if pairs:
            obs=np.asarray(pairs)
            pq,vocal=obs.mean(axis=0)
            row.update(mix_pq_delta=pq,vocal_mmsnr_delta=vocal)
            if len(pairs)==2:
                draw=np.random.default_rng(20261120).integers(2,size=(10000,2))
                lo,hi=np.percentile(obs[draw].mean(axis=1),[2.5,97.5],axis=0)
                row.update(pq_lo=lo[0],pq_hi=hi[0],vocal_lo=lo[1],vocal_hi=hi[1],
                           mean_pq_ge_minus_005=bool(pq>=-.05),vocal_lower_gt_zero=bool(lo[1]>0),draws=10000)
        summary.append(row)
    save_csv(out/'d3_joint_sources.csv',source_rows)
    save_csv(out/'d3_joint.csv',summary)
    result=dict(status='COMPLETE' if len(scores)==42 and not failures else 'PARTIAL',n_sources=2,n_pairs=14,
                requested=42,complete=len(scores),inherited=initial,reused_reference=reused,failures=failures,
                native_model_calls=model_calls,gpus=len(physical),native_visible_gpus=torch.cuda.device_count(),
                wall_s=time.monotonic()-started,
                original_request_sha256=spec['original_request_sha256'],vocal_pin_sha256=native['vocal_pin_sha256'])
    (out/'result.json').write_text(json.dumps(result,allow_nan=False))
