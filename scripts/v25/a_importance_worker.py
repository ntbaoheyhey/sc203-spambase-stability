"""Full forty-config importance, isolated from the audio evaluator."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only statistics'
    import numpy as np
    from a_importance_stats import importance
    from runlog import append_run,FIELDS
    from threadpoolctl import threadpool_limits
    start=time.monotonic();out=Path('a-importance');out.mkdir()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    configs=[c for c in spec['matrix']['configs'] if c['family']=='joint']
    ids={c['id'] for c in configs};source_ids=spec['source_ids']
    assert ids=={f'J{i:02d}' for i in range(40)} and len(set(source_ids))==len(source_ids)==64
    assert set(spec['summaries'])==set(spec['timings'])==ids
    outcomes={name:{} for name in ['ssim','kl_x1000','pq','visqol','fad','engine_wall_s']}
    runtimes={};draws=np.random.default_rng(20261118).integers(64,size=(10000,64))
    for config in configs:
        cid=config['id'];summary=spec['summaries'][cid];timings=spec['timings'][cid]
        assert summary['config']==config and summary['n_sources']==64
        assert len(timings)==len({r['source_id'] for r in timings})==64
        assert {r['source_id'] for r in timings}==set(source_ids)
        assert all(r['params']==config['params'] and r['official_split']=='train' for r in timings)
        mapping={r['source_id']:r for r in timings}
        wall=np.array([mapping[sid]['engine_wall_s'] for sid in source_ids],dtype=np.float64)
        assert np.isfinite(wall).all() and (wall>=0).all()
        runtimes[cid]=dict(mean=float(wall.mean()),median=float(np.median(wall)),
            ci95=np.quantile(wall[draws].mean(axis=1),[.025,.975]).tolist(),n_sources=64,
            definition='per-item engine wall latency; excludes process startup, export and queue; not session throughput')
        for name in outcomes:
            value=runtimes[cid]['mean'] if name=='engine_wall_s' else summary['absolute']['output'][name]['mean']
            outcomes[name][cid]=dict(value=value,n_sources=64,official_split='train')
    cfg=SimpleNamespace(mode='A_IMPORTANCE_FULL40',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    statuses={}
    with threadpool_limits(limits=2):
        for name,values in outcomes.items():
            began=time.monotonic();direction='maximize' if name in ['ssim','pq','visqol'] else 'minimize'
            result=importance(configs,spec['matrix']['space'],values,direction)
            result['outcome']=name
            (out/(name+'.json')).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
            statuses[name]=dict(status=result['status'],reliable_for_interpretation=result['reliable_for_interpretation'])
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='importance:'+name,official_split='train'),
                time.monotonic()-began,dict(operation='full_joint_importance',n_configs=40,n_sources=64,
                    outcome=name,direction=direction,cohort_sha256=spec['cohort_sha256'],matrix_sha256=spec['matrix_sha256'],
                    tuned=False,audio_calls=0))
            print('A_IMPORTANCE_OUTCOME',name,result['status'],flush=True)
    (out/'runtime.json').write_text(json.dumps(runtimes,indent=2,allow_nan=False)+'\n')
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/a-importance/'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_A_IMPORTANCE_FULL40',n_configs=40,n_sources=64,outcomes=statuses,
        wall_s=time.monotonic()-start,gpu_h=0,official_split='train',fresh_test_accessed=False,
        audio_calls=0,selection=False,causal_claim=False,cohort_sha256=spec['cohort_sha256'],matrix_sha256=spec['matrix_sha256'],
        evidence={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.is_file()})
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
