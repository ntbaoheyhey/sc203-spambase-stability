"""Generate only missing frozen DEV_GATE latents; all waveforms and tensors stay on Kaggle."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from devfit32_inputs_v34 import OUT
from gate_inputs_v34 import selected
from guard_c3 import guard
from kaggle_v34 import program,submit,collect


def write_index():
    guard()
    splits=OUT/'splits_v33'
    lock=hashlib.sha256((splits/'lock.json').read_bytes()).hexdigest()
    members={r['row_id']:r['source_id'] for r in map(json.loads,(splits/'DEV_GATE_rows.jsonl').read_text().splitlines())}
    counts=Counter(members.values())
    assert len(members)==2100 and len(counts)==300 and set(counts.values())=={7}
    directory=OUT/'gate_v34'
    records={}
    for path in sorted(directory.glob('sc203-c3-v34-gate-latent-*/result.json')):
        batch=json.loads(path.read_text())
        assert batch['metrics_computed']==0 and batch['split_lock_sha256']==lock
        assert batch['status'] in ('COMPLETE','PARTIAL_CHECKPOINT') and batch['engine']=='SM5_PR5_FP32'
        ref=batch['account']+'/'+path.parent.name
        guard(batch['account'],ref)
        for item in batch['items']:
            key=item['row_id']
            if key in records or members.get(key)!=item['source_id'] or item['split']!='DEV_GATE':
                raise ValueError('Duplicate or mismatched gate input '+key)
            records[key]=dict(row_id=key,source_id=item['source_id'],split='DEV_GATE',kernel_ref=ref,
                              record_path=f'c3-v33-latents/items/{key}/record.json',record_sha256=item['record_sha256'])
    if records.keys()!=members.keys():
        raise ValueError(f'Gate input index has {len(records)} of {len(members)} rows')
    target=directory/'latent_index.csv'
    temporary=target.with_suffix('.csv.tmp')
    with temporary.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=next(iter(records.values())),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records[k] for k in members)
    temporary.replace(target)
    print(target,len(records),'inputs',len(counts),'sources',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=('submit','collect','index'));p.add_argument('owner',nargs='?');p.add_argument('name',nargs='?')
    p.add_argument('--stage',default='sc203-c3-v34-gate-stage-p000-r1')
    p.add_argument('--stage-owner',default='cementtttt');p.add_argument('--offset',type=int,default=0)
    p.add_argument('--count',type=int,default=28);p.add_argument('--seconds',type=int,default=2100)
    p.add_argument('--previous',type=Path,action='append',default=[])
    args=p.parse_args()
    if args.action!='index' and (not args.owner or not args.name):
        p.error('submit and collect require owner and name')
    if args.action=='index':
        write_index()
    elif args.action=='collect':
        collect(args.owner,args.name,{'result.json'},'c3-v33-latents',OUT/'gate_v34'/args.name)
    else:
        staged=OUT/'gate_v34'/args.stage/'result.json'
        result=json.loads(staged.read_text());pop=selected(args.offset,args.count)
        assert result['split_lock']==pop['split_lock'] and result['focus_pin']==pop['focus_pin']
        available={r['row_id'] for r in result['items']};done=set()
        # Successful records remain in their producing private notebook. New slices
        # skip them even after an interrupted chat or a changed per-session budget.
        previous = set(args.previous) | set((OUT/'gate_v34').glob('sc203-c3-v34-gate-latent-*/result.json'))
        for file in previous:
            earlier=json.loads(file.read_text())
            assert earlier['split_lock_sha256']==pop['split_lock'] and earlier['metrics_computed']==0
            done.update(r['row_id'] for r in earlier['items'])
        items=[r for r in pop['items'] if r['row_id'] in available-done]
        if not items:raise ValueError('No new staged gate inputs in this slice')
        folder=Path('src/lanes/c3/latent')
        files={str(f):f.read_text() for f in folder.rglob('*') if f.is_file() and (f.suffix in ('.py','.json','.yaml','.md','.txt') or f.name=='LICENSE')}
        bootstrap=json.loads((folder/'c1_metric_pins.json').read_text())['offline_bootstrap']
        spec=dict(items=items,account=args.owner,engine='SM5_PR5_FP32',campaign='v34',dataset=pop['dataset'],
                  dataset_revision=pop['revision'],split_lock_sha256=pop['split_lock'],focus_pin=pop['focus_pin'],
                  contract_sha256=hashlib.sha256(Path('docs/lanes/c3/LATENT_CONTRACT_v33.md').read_bytes()).hexdigest(),
                  runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb',
                  offline_bootstrap=dict(bootstrap,account=args.owner),verify_author_first=False,
                  checkpoint_deadline_s=args.seconds-min(450,max(120,args.seconds//5)),max_artifact_bytes=15_000_000_000,
                  source_hashes={k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()},files=files,
                  stage_hash=hashlib.sha256(staged.read_bytes()).hexdigest())
        submit(args.owner,args.name,program(Path('src/lanes/c3/gate_latent_v34.py'),spec,'gate_latent'),
               [args.stage_owner+'/'+args.stage,'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'],
               ['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],gpu=True,timeout=args.seconds)
