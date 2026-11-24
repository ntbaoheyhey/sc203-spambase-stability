"""Frozen TRAIN vocal inference on test60; residual accompaniment for all models."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
from train_screen_worker import sha,mounted,dump,distance


def worker(rank,spec,stage_root,stage_rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import importlib.metadata as md
    import numpy as np
    import soundfile as sf
    import torch
    from separator_adapters import Separator,N,SR
    out=Path('v29-test-separation');stage_root=Path(stage_root)
    assets={a['model']:str(stage_root/a['path']) for a in spec['assets'] if a['kind']=='checkpoint'}
    separator=Separator(spec['separator'],assets,Path.cwd())
    # TRAIN receipts are JSON: YAML !!python/tuple is represented as an array.
    # Canonicalize only the comparison; never mutate the live model settings.
    observed_settings=json.loads(json.dumps(separator.settings))
    dump(out/f'settings-{rank}.json',dict(observed=observed_settings,expected=spec['native_settings']))
    assert observed_settings==spec['native_settings'],'Keep exact TRAIN settings'
    env=dict(native_settings=separator.settings,accompaniment='mixture_minus_native_vocal',
        native_resum_status='NOT_APPLICABLE_IDENTITY',gpu=torch.cuda.get_device_name(0),
        packages={p:md.version(p) for p in ['torch','numpy','soundfile','demucs','librosa']},
        source_hashes=spec['source_hashes'])
    dump(out/f'environment-{rank}.json',env)
    records=[]
    for item in stage_rows[rank::2]:
        assert item['official_split']=='test' and item['source_id'] in spec['source_ids']
        folder=out/'stems'/item['item_id'];folder.mkdir(parents=True)
        pins={};operations=[];native_c_resum=None
        for label in ['C','X','Cv','V','S']:
            pin=item['arms'][label];path=stage_root/pin['file'];assert sha(path)==pin['sha256']
            audio,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==SR and audio.shape[1]==2 and len(audio)>=N and np.isfinite(audio).all()
            wave=np.ascontiguousarray(audio[:N].T)
            torch.cuda.synchronize();torch.cuda.reset_peak_memory_stats();tick=time.perf_counter()
            native=separator(wave);torch.cuda.synchronize()
            elapsed=time.perf_counter()-tick;peak=torch.cuda.max_memory_allocated()
            vocal=native[0];acc=wave-vocal
            if label=='C' and spec['separator']!='melband_kj':native_c_resum=distance(native.sum(0),wave)
            pins[label]={}
            for stem,value in [('vocal',vocal),('accompaniment',acc)]:
                target=folder/(label+'-'+stem+'.wav');sf.write(target,value.T,SR,subtype='FLOAT')
                pins[label][stem]=dict(path=str(target.relative_to(out)),sha256=sha(target),frames=N)
            operations.append(dict(label=label,wall_s=elapsed,peak_allocated_bytes=peak,
                input_sha256=pin['sha256'],support_frames=N))
        row=dict(source_id=item['source_id'],item_id=item['item_id'],group=item['group'],
            vocal_class=item['vocal_class'],outputs=pins,operations=operations,
            support_frames=N,official_split='test',residual_mode=True,
            native_resum_status='NOT_APPLICABLE_IDENTITY',native_c_resum_d_diagnostic_only=native_c_resum)
        dump(out/(item['item_id']+'-record.json'),row);records.append(row)
        print('V29_TEST_SEPARATED',spec['separator'],rank,item['source_id'],len(records),flush=True)
    dump(out/f'worker-{rank}.json',dict(rows=records,environment=env))


def main(spec):
    assert Path('/kaggle/input').exists(),'Models only on Kaggle'
    start=time.perf_counter()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    sp=mounted('v29-test-stage/result.json',spec['stage_sha256']);stage=json.loads(sp.read_text())
    assert stage['status']=='COMPLETE_V29_TEST_STAGING'
    for key in ['source_ids','cohort_sha256','selection_sha256','prereg_sha256']:assert stage[key]==spec[key]
    assert stage['assets']==spec['assets']
    for pin in spec['assets']:assert sha(sp.parent/pin['path'])==pin['sha256']
    runtime_root=mounted('k0-stage/result.json',spec['runtime_sha256']).parent
    for pin in spec['wheels']['files']:assert sha(runtime_root/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(runtime_root/'wheels')
    from kaggle_runtime import configure
    configure()
    out=Path('v29-test-separation');out.mkdir(exist_ok=False)
    wheel_dir=out/'wheels';wheel_dir.mkdir()
    archive=mounted('analysis-wheels.bin',spec['analysis_wheels']['archive_sha256'])
    with tarfile.open(archive) as tar:
        assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
        tar.extractall(wheel_dir,filter='data')
    wheels=[]
    for pin in spec['analysis_wheels']['files']:
        path=wheel_dir/pin['filename'];assert sha(path)==pin['sha256'];wheels.append(str(path))
    wheels += [str(sp.parent/p['path']) for p in spec['assets'] if p['kind']=='wheel']
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheels],check=True)
    os.environ['TORCH_HOME']='/kaggle/working/v29-demucs'
    cache=Path(os.environ['TORCH_HOME'])/'hub/checkpoints';cache.mkdir(parents=True)
    for pin in spec['assets']:
        if pin.get('model')=='htdemucs':shutil.copyfile(sp.parent/pin['path'],cache/pin['filename'])
    import torch
    assert torch.cuda.device_count()==2
    ctx=mp.get_context('spawn')
    children=[ctx.Process(target=worker,args=(rank,spec,str(sp.parent),stage['rows'])) for rank in range(2)]
    for p in children:p.start()
    for p in children:p.join()
    assert all(p.exitcode==0 for p in children),'Retain partial output; no duplicate rerun'
    workers=[json.loads((out/f'worker-{rank}.json').read_text()) for rank in range(2)]
    rows={r['source_id']:r for w in workers for r in w['rows']}
    assert len(rows)==60 and set(rows)==set(spec['source_ids'])
    dump(out/'result.json',dict(status='COMPLETE_V29_TEST_SEPARATION',separator=spec['separator'],
        source_ids=spec['source_ids'],n_sources=60,rows=[rows[sid] for sid in spec['source_ids']],
        cohort_sha256=spec['cohort_sha256'],selection_sha256=spec['selection_sha256'],
        prereg_sha256=spec['prereg_sha256'],source_hashes=spec['source_hashes'],
        residual_mode=True,native_resum_status='NOT_APPLICABLE_IDENTITY',separator_calls=300,
        test_outside_subset_accessed=False,wall_s=time.perf_counter()-start))


if __name__=='__main__':raise RuntimeError('Use committed package')
