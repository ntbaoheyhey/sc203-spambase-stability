"""K1+ pilot adapter of the verified v25 worker; unchanged FP32 engine."""
import csv
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha, save


def worker(rank,spec,stage_root,runtime,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine,Config,stitch_chunks
    from runlog import append_run
    torch.set_num_threads(2)
    out=Path('k1plus-inference')
    engine=Engine(Path(runtime)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load();records=[]
    for item in rows[rank::2]:
        folder=out/'audio'/item['id'];folder.mkdir(parents=True)
        x,sr=sf.read(Path(stage_root)/item['X_file'],always_2d=True,dtype='float32')
        assert x.shape==(1323000,2) and sr==44100
        arms={}
        for name,mode in [('S_on','EXACT'),('S_off','OFFICIAL')]:
            config=Config.preset(mode,save_chunks=True)
            wave,record=engine.infer(torch.from_numpy(x.T.copy()),item,config,folder/(name+'-chunks'))
            export_begin=time.perf_counter()
            sf.write(folder/(name+'.wav'),wave[0].T.numpy(),sr,subtype='FLOAT')
            record['export_s']=time.perf_counter()-export_begin
            record['pipeline_s_including_export']=record['wall_s']+record['export_s']
            save(out/'records'/(item['id']+'-'+name+'.json'),record)
            arms[name]=dict(file=str((folder/(name+'.wav')).relative_to(out)),sha256=sha(folder/(name+'.wav')),record=record)
        begin=time.perf_counter()
        chunks=[]
        for i in range(2):
            path=folder/'S_off-chunks'/f'chunk_{i}.wav';w,rate=sf.read(path,dtype='float32',always_2d=True)
            assert rate==44100 and w.shape==(1320960,2)
            chunks.append(torch.from_numpy(w.T.copy())[None])
        fixed=stitch_chunks(chunks,[0,882000],1323000,'fix')
        sf.write(folder/'S_fix.wav',fixed[0].T.numpy(),sr,subtype='FLOAT')
        sf.write(folder/'chunk2.wav',chunks[1][0,:,:441000].T.numpy(),sr,subtype='FLOAT')
        for name in ['S_fix','chunk2']:
            path=folder/(name+'.wav');arms[name]=dict(file=str(path.relative_to(out)),sha256=sha(path))
            cfg=Config.preset('OFFICIAL',stitch='fix') if name=='S_fix' else Config.preset('OFFICIAL')
            elapsed=time.perf_counter()-begin
            run_id=append_run(out/'RUN_REGISTRY.csv',spec,cfg,item,elapsed,
                dict(operation='restitch_saved_chunks' if name=='S_fix' else 'export_saved_chunk2',extra_inference_calls=0,common_frames=1320960))
            arms[name]['record']=dict(run_id=run_id,restitch_and_exports_s=elapsed,
                pipeline_s_including_export=arms['S_off']['record']['pipeline_s_including_export']+elapsed,
                runtime_scope='Conservative baseline pipeline plus saved-chunk read/restitch and both diagnostic exports')
        all_files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(folder.rglob('*.wav'))]
        row=dict(item_id=item['id'],source_id=item['source_id'],vocal_class=item['vocal_class'],arms=arms,
            common_frames=1320960,trim_frames=2040,files=all_files)
        records.append(row)
        save(out/'records'/(item['id']+'-exports.json'),row)
        print('K1_INFERRED',item['id'],len(records),flush=True)
    save(out/f'worker{rank}.json',dict(rows=records,model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();out=Path('k1plus-inference');out.mkdir()
    stages=[p for p in Path('/kaggle/input').rglob('fresh-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtime=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtime)==1
    staged=json.loads(stages[0].read_text());assert staged['cohort_sha256']==spec['cohort_sha256']
    assert staged['status']=='COMPLETE_FRESH_TRAIN_STAGING' and staged['item']=='k1plus'
    phase=spec.get('phase','pilot');assert phase in ['pilot','scale'] and staged['phase']==phase
    if phase=='scale':
        assert staged['scale_part']==spec['scale_part']
        assert staged['pilot_gate_sha256']==spec['pilot_gate_sha256']
    assert [r['source_id'] for r in staged['rows']]==spec['source_ids']
    for item in staged['rows']:
        assert item['official_split']=='train'
        for role in ['C','X']:assert sha(stages[0].parent/item[role+'_file'])==item[role+'_sha256']
    for pin in json.loads((runtime[0]/'result.json').read_text())['assets']:assert sha(runtime[0]/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');ps=[ctx.Process(target=worker,args=(r,spec,str(stages[0].parent),str(runtime[0]),staged['rows'])) for r in range(2)]
    for p in ps:p.start()
    for p in ps:p.join()
    assert all(p.exitcode==0 for p in ps),'K1+ worker failed; retain partial evidence'
    rows=[r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    assert len(rows)==16 and {r['source_id'] for r in rows}==set(spec['source_ids'])
    wall=time.perf_counter()-started
    save(out/'result.json',dict(status='COMPLETE_K1PLUS_SCALE_PART_INFERENCE' if phase=='scale' else 'COMPLETE_K1PLUS_PILOT_INFERENCE',phase=phase,scale_part=spec.get('scale_part'),rows=rows,n_items=16,n_sources=16,
        model_load_s_by_worker=[json.loads((out/f'worker{rank}.json').read_text())['model_load_s'] for rank in range(2)],wall_s=wall,gpu_h=2*wall/3600,cohort_sha256=spec['cohort_sha256'],stage_sha256=spec['stage_sha256'],
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),training_steps=0,longform_status='SEPARATE_PREREGISTERED_PROXY_NOT_RUN',source_ids=spec['source_ids']))
