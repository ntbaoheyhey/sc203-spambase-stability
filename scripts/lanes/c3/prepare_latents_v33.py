"""Prepare C2's eight-source input release and the first SM5 latent shard."""
import argparse
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['stage8','stage64','stage-fit','stage-fit4','latent8','latent-fit4'])
    parser.add_argument('--account',default='vanthinhh')
    parser.add_argument('--name')
    parser.add_argument('--resume-job')
    args=parser.parse_args()
    root=Path('outputs/lanes/c3/splits_v33')
    manifest=root/('DEV_FIT_rows.jsonl' if args.mode in {'stage-fit','stage-fit4','latent-fit4'} else 'POOL_TRAIN_5000.jsonl')
    items=[json.loads(line) for line in manifest.read_text().splitlines()]
    if args.mode in {'stage-fit4','latent-fit4'}:
        items=items[:28]
        assert len({r['source_id'] for r in items})==4
        assert all(sum(r['source_id']==sid for r in items)==7 for sid in {r['source_id'] for r in items})
    elif args.mode=='stage64':
        selected=[];seen=set()
        for item in items:
            if item['source_id'] not in seen:
                selected.append(item);seen.add(item['source_id'])
            if len(selected)==64:break
        items=selected
        assert len(items)==len(seen)==64
    elif args.mode!='stage-fit':
        items=items[:8]
        assert len({r['source_id'] for r in items})==8
    else:
        assert len(items)==1050 and len({r['source_id'] for r in items})==150
    index={r['row_id']:r for r in map(json.loads,Path('outputs/lanes/c3/provenance/splits_v33_transport_index.jsonl').read_text().splitlines())}
    items=[dict(row,global_index=index[row['row_id']]['global_index']) for row in items]
    lock=root/'lock.json'
    spec=dict(dataset='amaai-lab/SonicMasterDataset',dataset_revision=json.loads(lock.read_text())['dataset_revision'],
              split_lock_sha256=hashlib.sha256(lock.read_bytes()).hexdigest(),items=items)
    worker=Path('src/lanes/c3/latent/worker.py')
    transport=Path('src/lanes/c3/latent/transport.py')
    files={str(p):p.read_text() for p in (worker,transport)}
    inputs=[str(manifest),str(lock),'outputs/lanes/c3/provenance/splits_v33_transport_index.jsonl',
            'scripts/lanes/c3/prepare_latents_v33.py','scripts/lanes/c3/package_v33.py']
    if args.mode in {'stage8','stage64','stage-fit','stage-fit4'}:
        spec['purpose']='C2 oracle paired inputs; no model or metric call'
        name='c3-v33-'+args.mode+'-r1'
        if args.mode=='stage64':
            spec['purpose']='C2 E2 paired inputs: first 64 distinct canonical POOL_TRAIN sources, first available variant per source; no model/metric call'
        kernels=[]
        if args.resume_job:
            prior=Path('outputs/lanes/c3/jobs')/args.resume_job
            old=json.loads((prior/'manifest.json').read_text())
            assert old['campaign']=='v33' and old['account']==args.account
            result=prior/'collected'/old['result_path']
            body=json.loads(result.read_text())
            assert body['model_calls']==body['metric_calls']==0
            assert body['n_complete']>0 and body['split_lock_sha256']==spec['split_lock_sha256']
            spec['stage_resume']=[dict(kernel_ref=old['kernel_ref'],result_sha256=hashlib.sha256(result.read_bytes()).hexdigest())]
            kernels=[old['kernel_ref']]
            inputs.append(str(result))
        package(args.name or name,args.account,files,spec,inputs,
                entrypoint='src.lanes.c3.latent.worker',function='stage_only',
                result_root='c3-v33-waveforms',internet=True,kernels=kernels)
        return
    contract=Path('docs/lanes/c3/LATENT_CONTRACT_v33.md')
    files={str(p):p.read_text() for p in Path('src/lanes/c3/latent').rglob('*') if p.is_file()}
    bootstrap=json.loads(Path('src/lanes/c3/latent/c1_metric_pins.json').read_text())['offline_bootstrap']
    bootstrap=dict(bootstrap,account=args.account)
    spec.update(engine='SM5_PR5_FP32',offline_bootstrap=bootstrap,
                runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb',
                contract_sha256=hashlib.sha256(contract.read_bytes()).hexdigest(),verify_author_first=True)
    inputs.append(str(contract))
    assert not args.resume_job, 'Use declared latent resume receipts for model outputs'
    name='c3-v33-latent-fit4-r1' if args.mode=='latent-fit4' else 'c3-v33-latent8-r1'
    package(args.name or name,args.account,files,spec,inputs,
            entrypoint='src.lanes.c3.latent.worker',result_root='c3-v33-latents',gpu=True,internet=True,
            kernels=['lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'],
            datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__=='__main__':main()
