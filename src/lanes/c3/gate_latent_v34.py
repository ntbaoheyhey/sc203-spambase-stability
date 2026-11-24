"""Run the frozen latent engine on previously staged gate inputs without scoring."""
import hashlib
import json
import multiprocessing as mp
import os
import subprocess
import time
import shutil
import sys
from pathlib import Path


def run_partition(spec, rank, device, manifest, checkpoint, deadline):
    # Only use device identifiers supplied to this notebook.
    os.environ['CUDA_VISIBLE_DEVICES'] = device
    from src.lanes.c3.latent import worker
    worker.OUT = Path('c3-v33-latents') / ('part-' + str(rank))
    spec = dict(spec, checkpoint_deadline_s=max(0.1, deadline-time.monotonic()))
    from src.lanes.c3.latent.transport import validate_staged_record
    prior=json.loads(manifest.read_text())
    assert prior['split_lock']==spec['split_lock_sha256'] and prior['metric_calls']==0
    pins={r['row_id']:r['record_sha256'] for r in prior['items']}
    def staged(item,current):
        import numpy as np
        import soundfile as sf
        k=item['row_id'];src=manifest.parent/'items'/k
        record_path=src/'record.json';assert worker.sha(record_path)==pins[k]
        row=json.loads(record_path.read_text())
        validate_staged_record(row,item,current['split_lock_sha256'])
        dest=worker.OUT/'items'/k;dest.mkdir(parents=True,exist_ok=True)
        waves={};hashes={}
        for role in ('C','X'):
            path=src/(role+'.flac');digest=worker.sha(path)
            assert digest==row[role+'_flac_sha256']
            wave,rate=sf.read(path,dtype='float32',always_2d=True)
            assert rate==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            pcm=hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()
            assert pcm==row[role+'_pcm_float32_sha256']
            shutil.copyfile(path,dest/path.name)
            waves[role]=wave;hashes[role+'_flac_sha256']=digest;hashes[role+'_pcm_float32_sha256']=pcm
        return dest,waves,hashes
    worker.main(spec, stage_input=staged, prepared_checkpoint=checkpoint)


def main(spec, out):
    start = time.monotonic()
    for name,body in spec.pop('files').items():
        path=Path(name);assert name.startswith('src/lanes/c3/latent/') and '..' not in path.parts
        path.parent.mkdir(exist_ok=True,parents=True);path.write_text(body)
    sys.path.insert(0,str(Path.cwd()))
    from src.lanes.c3.latent import worker
    root = Path('c3-v33-latents')
    root.mkdir(exist_ok=True)
    manifest = next((p for p in (Path.cwd().parent/'input').rglob('gate_stage/result.json')
                     if worker.sha(p) == spec['stage_hash']), None)
    if manifest is None:
        raise FileNotFoundError('Pinned gate staging result')
    count = int(subprocess.check_output([sys.executable,'-c',
        'import torch; print(torch.cuda.device_count())'], text=True).strip())
    if count < 1:
        raise RuntimeError('No allocated CUDA device')
    allocated = os.environ.get('CUDA_VISIBLE_DEVICES')
    devices = allocated.split(',') if allocated and allocated != 'all' else list(map(str,range(count)))
    devices = devices[:min(count,2)]
    checkpoint = worker.prepare_assets(spec)
    deadline = start + spec['checkpoint_deadline_s']
    ctx=mp.get_context('spawn')
    children=[]
    for rank,device in enumerate(devices):
        items=spec['items'][rank::len(devices)]
        if not items:continue
        job=ctx.Process(target=run_partition,args=(dict(spec,items=items),rank,device,manifest,checkpoint,deadline))
        job.start()
        children.append(job)
    for job in children:
        job.join(max(1.0,deadline+35-time.monotonic()))
        if job.is_alive():
            job.terminate()
            job.join(10)
    result=dict(status='PARTIAL_CHECKPOINT',campaign='v34',engine=spec['engine'],account=spec['account'],
                n_requested=len(spec['items']),items=[],failures=[],metrics_computed=0,
                split_lock_sha256=spec['split_lock_sha256'],contract_sha256=spec['contract_sha256'],
                dataset_revision=spec['dataset_revision'],physical_gpu_count=count,
                worker_gpu_count=len(children),artifact_bytes=0)
    target=root/'items';target.mkdir(exist_ok=True)
    expected={r['row_id']:r for r in spec['items']}
    for rank,job in enumerate(children):
        part=root/('part-'+str(rank));summary=part/'result.json'
        if summary.is_file():
            result['failures'].extend(json.loads(summary.read_text()).get('failures',[]))
        if job.exitcode: result['failures'].append(dict(rank=rank,exitcode=job.exitcode))
        for path in sorted(part.glob('items/*/record.json')):
            row=json.loads(path.read_text());key=row['row_id']
            assert key in expected and expected[key]['source_id']==row['source_id'] and row['split']=='DEV_GATE'
            assert row['split_lock_sha256']==spec['split_lock_sha256']
            assert not (target/key).exists() and (path.parent/'latents.npz').is_file()
            result['items'].append(dict(row_id=key,source_id=row['source_id'],split='DEV_GATE',
                                        record_sha256=worker.sha(path)))
            result['artifact_bytes']+=sum(f['bytes'] for f in row['files'])
            path.parent.rename(target/key)
    ids={r['row_id'] for r in result['items']}
    result.update(n_complete=len(ids),remaining_ids=sorted(expected.keys()-ids),wall_s=time.monotonic()-start)
    if ids==set(expected):result['status']='COMPLETE'
    worker.write_json(root/'result.json',result)
    print('DEV_GATE latent',len(ids),'of',len(expected),'on',len(children),'GPUs',flush=True)
