"""Fixed Phase A pilot or sweep; persistent EXACT engine unless precision varies."""
import json
import multiprocessing as mp
import os
from pathlib import Path
import time
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime_root,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import soundfile as sf
    import torch
    from core import Engine,Config
    torch.set_num_threads(2)
    out=Path('a-inference')
    engine=Engine(Path(runtime_root)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load();records=[]
    for definition in spec['configs']:
        params=definition['params'];precision=params['precision']
        mode='CUSTOM' if precision!='fp32' else ('OFFICIAL' if params['chunk']=='S_off' else 'EXACT')
        config=Config.preset(mode,vae_fp16=precision in ['vae_fp16','both'],amp=precision in ['amp','both'],
            skip_redundant=params['chunk']=='S_on',steps=params['steps'],solver=params['solver'],
            guidance=params['guidance'],seed=params['seed'],prompt_mode=params['prompt_mode'],
            vae_mode=params['vae_mode'],input_gain=params['input_gain'])
        selected=[r for r in rows if r['id'] in definition['item_ids']]
        assert len(selected)==len(definition['item_ids'])
        for item in selected[rank::2]:
            x,sr=sf.read(Path(stage_root)/item['X_file'],dtype='float32',always_2d=True)
            assert sr==44100 and x.shape==(1323000,2)
            folder=out/'audio'/definition['id'];folder.mkdir(parents=True,exist_ok=True)
            path=folder/(item['id']+'.wav');entry=dict(item,outputs_ref=spec['kernel_ref']+'/a-inference/'+str(path.relative_to(out)))
            wave,record=engine.infer(torch.from_numpy(x.T.copy()),entry,config)
            io_begin=time.perf_counter();sf.write(path,wave[0].T.numpy(),sr,subtype='FLOAT')
            row=dict(config_id=definition['id'],family=definition['family'],params=params,
                item_id=item['id'],source_id=item['source_id'],vocal_class=item['vocal_class'],group=item['group'],
                file=str(path.relative_to(out)),sha256=sha(path),bytes=path.stat().st_size,
                export_s=time.perf_counter()-io_begin,record=record)
            records.append(row)
            with (out/f'worker{rank}.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            print('A_INFERRED',rank,definition['id'],item['id'],record['wall_s'],flush=True)
    save(out/f'worker{rank}.json',dict(rows=records,model_load_s=engine.load_seconds))


def main(spec):
    assert Path('/kaggle/input').exists()
    begin=time.perf_counter();out=Path('a-inference');out.mkdir()
    stages=[p for p in Path('/kaggle/input').rglob('a-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtimes=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtimes)==1
    staged=json.loads(stages[0].read_text());assert staged['cohort_sha256']==spec['cohort_sha256']
    for pin in json.loads(runtimes[0].read_text())['assets']:assert sha(runtimes[0].parent/pin['path'])==pin['sha256']
    for item in staged['rows']:
        assert item['official_split']=='train'
        for role in ['C','X']:assert sha(stages[0].parent/item[role+'_file'])==item[role+'_sha256']
    ctx=mp.get_context('spawn')
    processes=[ctx.Process(target=worker,args=(rank,spec,str(stages[0].parent),str(runtimes[0].parent),staged['rows'])) for rank in range(2)]
    for process in processes:process.start()
    for process in processes:process.join()
    assert all(process.exitcode==0 for process in processes),'Retain partial outputs before any retry'
    rows=[row for rank in range(2) for row in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    assert len(rows)==sum(len(c['item_ids']) for c in spec['configs'])
    elapsed=time.perf_counter()-begin
    save(out/'result.json',dict(status='COMPLETE_A_'+spec['phase'].upper(),n_items=len(rows),rows=rows,
        wall_s=elapsed,gpu_h=2*elapsed/3600,cohort_sha256=spec['cohort_sha256'],matrix_sha256=spec['matrix_sha256'],
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),training_steps=0))
