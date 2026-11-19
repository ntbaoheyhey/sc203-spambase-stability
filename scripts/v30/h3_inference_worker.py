"""Restore pinned runtimes and run fixed H3 pairs on Kaggle only."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import time
from package_h3 import sha


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def main(spec):
    assert Path('/kaggle/input').is_dir() and len(spec['source_ids'])==16
    started=time.perf_counter(); out=Path('h3-inference').absolute(); out.mkdir(exist_ok=False)
    error=None; workers=[]; children=[]
    for name,digest in spec['source_hashes'].items(): assert sha(name)==digest

    def find(pattern,digest):
        hits=[p for p in Path('/kaggle/input').rglob(pattern) if sha(p)==digest]
        assert len(hits)==1, pattern
        return hits[0]

    def fetch(pin,target):
        import requests
        with requests.get(pin['url'],stream=True,timeout=120) as response:
            response.raise_for_status(); size=0
            with target.open('wb') as stream:
                for block in response.iter_content(1024*1024):
                    size+=len(block); assert size<=pin['bytes']; stream.write(block)
        assert size==pin['bytes'] and sha(target)==pin['sha256']

    try:
        assert shutil.disk_usage('.').free>=15_000_000_000
        stage_path=find('fresh-stage/result.json',spec['stage']['sha256'])
        stage=json.loads(stage_path.read_text())
        assert [r['source_id'] for r in stage['rows']]==spec['source_ids']
        assert stage['cohort_sha256']==spec['parent_cohort_sha256']
        for item in stage['rows']:
            assert item['official_split']=='train'
            for arm in ['C','X']: assert sha(stage_path.parent/item[arm+'_file'])==item[arm+'_sha256']
        ep=find(spec['environment']['result_path'],spec['environment']['sha256'])
        environment=json.loads(ep.read_text()); archive=spec['environment']['archive']
        assert environment['environment_archive']==archive
        ap=ep.parent/archive['path']; assert ap.stat().st_size==archive['bytes'] and sha(ap)==archive['sha256']
        runtime_name='audiosr-runtime' if spec['model']=='audiosr' else 'h3-runtime'
        runtime=Path(runtime_name).absolute(); assert not runtime.exists()
        with tarfile.open(ap) as tar:
            assert all(m.name==runtime_name or m.name.startswith(runtime_name+'/') for m in tar.getmembers())
            tar.extractall(Path.cwd(),filter='data')
        assert sha(runtime/'requirements.lock')==spec['environment']['requirements_lock_sha256']
        if spec['model']=='audiosr':
            roots=[p for p in (runtime/'source').iterdir() if (p/'audiosr/pipeline.py').is_file()]
            assert len(roots)==1; source=roots[0]
        else: source=runtime/'source'/spec['model']
        for name,digest in spec['upstream_file_hashes'].items(): assert sha(source/name)==digest,name
        weights=runtime/'h3-weights'; weights.mkdir()
        checkpoint=weights/'pytorch_model.bin'; fetch(spec['checkpoint'],checkpoint)
        if spec['model']=='resemble':
            model_dir=weights/'enhancer_stage2'; (model_dir/'ds/G/default').mkdir(parents=True)
            checkpoint.rename(model_dir/'ds/G/default/mp_rank_00_model_states.pt')
            checkpoint=model_dir/'ds/G/default/mp_rank_00_model_states.pt'
            fetch(spec['hparams'],model_dir/'hparams.yaml')
        write(out/'setup.json',dict(stage_sha256=sha(stage_path),environment_sha256=sha(ep),
            checkpoint_sha256=sha(checkpoint),archive_verified=archive,
            source_hashes_verified=len(spec['upstream_file_hashes']),wall_s=time.perf_counter()-started))
        # Both physical T4s in the one Kaggle session process disjoint source IDs.
        for rank in range(2):
            child=dict(spec,rank=rank,output_root=str(out),stage_root=str(stage_path.parent),
                source_root=str(source),checkpoint_path=str(checkpoint),
                rows=[dict(item,cohort_index=i) for i,item in enumerate(stage['rows']) if i%2==rank])
            child_path=out/f'worker{rank}-spec.json'; write(child_path,child)
            env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(rank),PYTHONNOUSERSITE='1',PYTHONHASHSEED='42',
                HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HOME=str(runtime/'hf-cache'),
                PYTHONPATH=os.pathsep.join([str(source),str(Path.cwd())]),OMP_NUM_THREADS='2',MKL_NUM_THREADS='2')
            log=(out/f'worker{rank}.log').open('w')
            process=subprocess.Popen([str(runtime/'venv/bin/python'),str(Path('h3_model_worker.py').absolute()),str(child_path)],
                cwd=runtime,env=env,stdout=log,stderr=subprocess.STDOUT)
            children.append((process,log,rank))
        for process,log,rank in children:
            returncode=process.wait(); log.close()
            path=out/f'worker{rank}-result.json'
            if path.exists(): workers.append(json.loads(path.read_text()))
            assert returncode==0, f'worker{rank} failed; preserve result/log'
        by_id={r['source_id']:r for w in workers for r in w['rows']}
        assert set(by_id)==set(spec['source_ids']) and len(by_id)==16
    except Exception as exc:
        error=dict(type=type(exc).__name__,detail=str(exc)[:1500])
    finally:
        for process,log,rank in children:
            if process.poll() is None: process.wait()
            if not log.closed: log.close()
        # Keep both children's partial metadata even when the first one fails.
        workers = [json.loads(p.read_text()) for p in sorted(out.glob('worker*-result.json'))]
    rows={r['source_id']:r for w in workers for r in w.get('rows',[])}
    result=dict(status='ERROR_H3_INFERENCE' if error else 'COMPLETE_H3_INFERENCE',study='H3',
        model=spec['model'],utc=datetime.now(timezone.utc).isoformat(),source_ids=spec['source_ids'],
        n_sources=len(rows),rows=[rows[sid] for sid in spec['source_ids'] if sid in rows],
        source_hashes=spec['source_hashes'],cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'],source_pin_sha256=spec['source_pin_sha256'],
        environment=spec['environment'],checkpoint_sha256=spec['checkpoint']['sha256'],
        stage=spec['stage'],settings=spec['settings'],official_split='train',test_accessed=False,
        metric_calls=0,bootstrap_calls=0,training_steps=0,error=error,
        hardware=[w['hardware'] for w in workers],model_load_s=[w['model_load_s'] for w in workers],
        allocated_gpu_count=2,used_gpu_indices=[0,1],wall_s=time.perf_counter()-started,
        files=[dict(path=str(p.relative_to(out)),sha256=sha(p)) for p in sorted(out.rglob('*'))
            if p.is_file() and p.suffix in ['.json','.log']])
    write(out/'result.json',result)
    if error: raise RuntimeError('H3 inference failed; retained all partial evidence')
