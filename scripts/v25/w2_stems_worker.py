"""Prepare W2 diagnostic stems on Kaggle; never re-render restoration arms."""
import csv
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
from types import SimpleNamespace
from stems import sha


def worker(rank,spec,root,items):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from stems import StemCache,SETTINGS
    from runlog import append_run
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    out=Path('w2-stems');engine=StemCache(out/f'stems{rank}',device='cuda:0')
    assert engine.checkpoints==spec['demucs_checkpoints'] and SETTINGS==spec['settings']
    cfg=SimpleNamespace(mode='W2_HTDEMUCS_ASSETS',persistent=True,two_gpu=True,vae_fp16=False,amp=False,
                        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261113,
                        vae_mode='none',prompt_mode='none',input_gain='mono_mean_std',clamp=False,stitch='none')
    records=[]
    for item in items[rank::2]:
        for arm in ['C','X','V','Cv','S']:
            tick=time.monotonic();pin=item['arms'][arm];path=Path(root)/pin['file']
            assert sha(path)==pin['sha256']
            info=sf.info(path);assert (info.samplerate,info.channels,info.frames)==(44100,2,1323000)
            reuse=spec['C_reuse'].get(item['item_id']) if arm=='C' else None
            if reuse:
                hits=[p for p in Path('/kaggle/input').rglob(Path(reuse['stems_file']).name)
                      if p.stat().st_size==reuse['stems_bytes'] and sha(p)==reuse['stems_sha256']]
                assert hits,'Owner-local T6 cache was verified before packaging'
                target=out/'C-stems'/(item['item_id']+'.npz');target.parent.mkdir(exist_ok=True)
                shutil.copyfile(hits[0],target)
                record=dict(stems_file=str(target),stems_sha256=sha(target),cache_hit=True)
            else:
                record=engine.separate(path,pin['sha256'])
            stem_path=Path(record['stems_file'])
            with np.load(stem_path,allow_pickle=False) as data:
                assert int(data['sr'])==44100
                for key in ['vocals','drums']:
                    assert data[key].shape==(2,1323000) and np.isfinite(data[key]).all()
            row=dict(item_id=item['item_id'],source_id=item['source_id'],arm=arm,audio_sha256=pin['sha256'],
                     stems_file=str(stem_path.relative_to(out)),stems_sha256=sha(stem_path),
                     stems_bytes=stem_path.stat().st_size,settings=SETTINGS,checkpoints=engine.checkpoints,
                     reused_T6=bool(reuse),recomputed_C_for_access=arm=='C' and not bool(reuse),
                     official_split='test_description_only',threshold_fitting=False)
            records.append(row)
            with (out/f'worker{rank}.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            append_run(out/f'RUN_REGISTRY_{rank}.csv',spec,cfg,
                       dict(id=item['item_id']+':'+arm,source_id=item['source_id'],official_split='test'),
                       time.monotonic()-tick,dict(operation='W2_diagnostic_stems',arm=arm,
                       audio_sha256=pin['sha256'],reused_T6=bool(reuse),settings=SETTINGS,
                       threshold_fitting=False,method_selection=False))
        print('W2_STEMS',rank,item['item_id'],len(records),flush=True)
    (out/f'worker{rank}.json').write_text(json.dumps(records)+'\n')


def main(spec):
    assert Path('/kaggle/input').exists()
    start=time.monotonic()
    roots=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(roots)==1;runtime=roots[0].parent
    for pin in spec['wheels']['files']:assert sha(runtime/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(runtime/'wheels')
    from kaggle_runtime import configure
    configure()
    out=Path('w2-stems');out.mkdir()
    pin=spec['analysis_wheels']
    archives=[p for p in Path('/kaggle/input').rglob('analysis-wheels.bin') if sha(p)==pin['archive_sha256']]
    assert len(archives)==1
    target=out/'wheels';target.mkdir()
    with tarfile.open(archives[0]) as tar:
        assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
        tar.extractall(target,filter='data')
    paths=[]
    for entry in pin['files']:
        path=target/entry['filename'];assert sha(path)==entry['sha256'];paths.append(str(path))
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*paths],check=True)
    os.environ['TORCH_HOME']='/kaggle/working/w2-demucs'
    cache=Path(os.environ['TORCH_HOME'])/'hub/checkpoints';cache.mkdir(parents=True)
    for pin in spec['demucs_checkpoints']:
        candidates=[p for p in Path('/kaggle/input').rglob(pin['file']) if sha(p)==pin['sha256']]
        assert candidates;shutil.copyfile(candidates[0],cache/pin['file'])
    with (out/'tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_stems','-v'],stdout=log,stderr=log,check=True)
    hits=[p for p in Path('/kaggle/input').rglob('w1-audio/result.json') if sha(p)==spec['w1_sha256']]
    assert len(hits)==1;parent=json.loads(hits[0].read_text());items=parent['rows']
    assert parent['sample_sha256']==spec['sample_sha256'] and parent['n_items']==len(items)==192
    assert parent['engine']=='EXACT' and parent['vae_precision']=='FP32'
    ctx=mp.get_context('spawn')
    workers=[ctx.Process(target=worker,args=(rank,spec,str(hits[0].parent),items)) for rank in range(2)]
    for process in workers:process.start()
    for process in workers:process.join()
    assert all(p.exitcode==0 for p in workers),'Keep partial evidence and inspect worker log'
    rows=[r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())]
    assert len(rows)==len({(r['item_id'],r['arm']) for r in rows})==960
    assert len({r['item_id'] for r in rows})==192
    from runlog import FIELDS
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader()
        for rank in range(2):
            with (out/f'RUN_REGISTRY_{rank}.csv').open() as source:
                for row in csv.DictReader(source):
                    # Per-item duration is one active GPU; total reservation is recorded below.
                    row['gpu_h']=str(float(row['wall_s'])/3600)
                    row['metrics_ref']=spec['kernel_ref']+'/w2-stems/result.json';writer.writerow(row)
    wall=time.monotonic()-start
    result=dict(status='COMPLETE_W2_STEMS',n_items=192,n_rows=960,rows=rows,
                w1_sha256=spec['w1_sha256'],sample_sha256=spec['sample_sha256'],
                reused_C=sum(r['reused_T6'] for r in rows),recomputed_C=sum(r['recomputed_C_for_access'] for r in rows),
                threshold_fitting=False,method_selection=False,labels_changed=False,
                settings=spec['settings'],checkpoints=spec['demucs_checkpoints'],wall_s=wall,gpu_h=2*wall/3600)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
