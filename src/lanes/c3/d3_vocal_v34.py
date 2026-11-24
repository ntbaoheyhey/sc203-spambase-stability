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

def summarize_joint(items, scores, quality, out):
    import numpy as np
    groups = defaultdict(list)
    for key, item in items.items():
        groups[item['source_id']].append(key)
    assert len(groups) >= 2 and all(len(keys) == 7 for keys in groups.values())
    target = {(arm, sid) for arm in CANDIDATES for sid in groups}
    assert all(q['reference']=='S' and q['metric']=='pq' and int(q['n_pairs'])==int(q['target_pairs'])==7
               for q in quality)
    pq_by_source = {(q['arm'],q['source_id']):float(q['delta']) for q in quality}
    assert pq_by_source.keys() == target and len(quality) == len(target)
    assert all(np.isfinite(v) for v in pq_by_source.values())
    n = len(groups)
    draw = np.random.default_rng(20261120).integers(n, size=(10000,n))
    sources, summary = [], []
    for arm in CANDIDATES:
        pairs = []
        for sid, keys in sorted(groups.items()):
            valid = [k for k in sorted(keys) if all(scores.get((k,a),{}).get('value') is not None
                                                     for a in (arm,'S'))]
            assert all(scores[k,arm]['clean_stem'] == scores[k,'S']['clean_stem'] for k in valid)
            delta = None
            pq = pq_by_source[arm,sid]
            if len(valid) == len(keys):
                delta = float(np.mean([scores[k,arm]['value']-scores[k,'S']['value'] for k in valid]))
                assert np.isfinite(delta)
                pairs.append((pq,delta))
            sources.append(dict(arm=arm,reference='S',source_id=sid,n_vocal_pairs=len(valid),
                                mix_pq_delta=pq,vocal_mmsnr_delta=delta))
        row = dict(arm=arm, reference='S', n_sources=len(pairs), n_pairs=7*len(pairs), target_sources=n,
                   mix_pq_delta=None, pq_lo=None, pq_hi=None, vocal_mmsnr_delta=None, vocal_lo=None,
                   vocal_hi=None, mean_pq_ge_minus_005=None, vocal_lower_gt_zero=None, draws=0,
                   seed=20261120, verdict='PARTIAL')
        if pairs:
            values = np.asarray(pairs)
            pq, vocal = values.mean(axis=0)
            row.update(mix_pq_delta=pq, vocal_mmsnr_delta=vocal)
            if len(pairs) == n:
                lo, hi = np.quantile(values[draw].mean(axis=1), [.025,.975], axis=0)
                pq_pass, vocal_pass = bool(pq >= -.05), bool(lo[1] > 0)
                row.update(pq_lo=lo[0],pq_hi=hi[0],vocal_lo=lo[1],vocal_hi=hi[1],
                           mean_pq_ge_minus_005=pq_pass,vocal_lower_gt_zero=vocal_pass,draws=len(draw),
                           verdict='GO' if pq_pass and vocal_pass else 'KILL')
        summary.append(row)
    full_panel = all(row['n_sources'] == n for row in summary)
    overall = 'PARTIAL'
    if full_panel:
        overall = 'GO' if any(row['verdict']=='GO' for row in summary) else 'KILL'
    for row in summary:
        row['panel_verdict'] = overall
    save_csv(out/'d3_joint_sources.csv', sources)
    save_csv(out/'d3_joint.csv', summary)
    return full_panel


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
    requested = len(items)*(1+len(CANDIDATES))
    target_sources = len({r['source_id'] for r in items.values()})
    (out/'result.json').write_text(json.dumps(dict(status='PARTIAL', n_sources=target_sources,
        n_pairs=len(items), requested=requested, complete=0, original_request_sha256=spec['original_request_sha256'])))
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
        value=dict(value=row['vocal']['mmsnr']['value'],clean_stem=row['vocal']['clean_vocal_pcm_sha256'],
                   origin='native')
        if slot in scores:
            assert scores[slot] == value, 'Conflicting original vocal records'
            return
        scores[slot]=value
        with (out/'component_rows.jsonl').open('a') as stream:
            stream.write(json.dumps(row,allow_nan=False)+'\n')
    if spec.get('resume'):
        slug=spec['resume'].split('/')[1]
        for path in (*root.rglob('component_rows.jsonl'), *root.rglob('rows.jsonl')):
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
        arms = CANDIDATES if k in spec['baseline'] else ('S',*CANDIDATES)
        todo=tuple(a for a in arms if (k,a) not in scores)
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
    import torch
    assert torch.cuda.is_available()
    variants=[]
    for k,item in items.items():
        for arm in ('S',*CANDIDATES):
            row=scores.get((k,arm),{})
            variants.append(dict(row_id=k,source_id=item['source_id'],arm=arm,vocal_mmsnr=row.get('value'),
                                 clean_vocal_sha256=row.get('clean_stem'), origin=row.get('origin','MISSING')))
    save_csv(out/'d3_vocal_variants.csv',variants)
    complete = len(scores)==requested and all(r['vocal_mmsnr'] is not None for r in variants)
    if spec['quality'] is not None:
        complete = summarize_joint(items, scores, spec['quality'], out) and complete
    result=dict(status='COMPLETE' if complete and not failures else 'PARTIAL',
                n_sources=target_sources,n_pairs=len(items),
                requested=requested,complete=len(scores),inherited=initial,reused_reference=reused,failures=failures,
                native_model_calls=model_calls,gpus=len(physical),native_visible_gpus=torch.cuda.device_count(),
                wall_s=time.monotonic()-started,
                original_request_sha256=spec['original_request_sha256'],vocal_pin_sha256=native['vocal_pin_sha256'])
    (out/'result.json').write_text(json.dumps(result,allow_nan=False))
