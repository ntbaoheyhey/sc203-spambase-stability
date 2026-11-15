"""Same-cohort FP32 V/Cv controls for H-A2; no restoration training."""
import json,multiprocessing as mp,os,time
from pathlib import Path
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime_root,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine,Config,fit_length
    from runlog import append_run
    torch.set_num_threads(2);out=Path('a-codec');records=[]
    engine=Engine(Path(runtime_root)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec);engine.load()
    for item in rows[rank::2]:
        folder=out/'audio'/item['id'];folder.mkdir(parents=True);arms={}
        for arm,parent in [('V','X'),('Cv','C')]:
            began=time.perf_counter();path=Path(stage_root)/item[parent+'_file'];assert sha(path)==item[parent+'_sha256']
            wave,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            torch.manual_seed(0);torch.cuda.manual_seed_all(0)
            with torch.inference_mode():
                latent=engine.vae32.encode(torch.from_numpy(wave.T.copy())[None].cuda()).latent_dist.mode()
                decoded=engine.vae32.decode(latent).sample.float().cpu().clamp(-1,1)
            assert decoded.shape==(1,2,1320960) and torch.isfinite(decoded).all()
            dest=folder/(arm+'.wav');sf.write(dest,fit_length(decoded,1323000)[0].T.numpy(),sr,subtype='FLOAT')
            torch.cuda.synchronize()
            arms[arm]=dict(file=str(dest.relative_to(out)),sha256=sha(dest),bytes=dest.stat().st_size,valid_frames=1320960)
            append_run(out/'RUN_REGISTRY.csv',spec,Config.preset('EXACT'),item,time.perf_counter()-began,
                dict(operation='A_VAE_ONLY_FP32',arm=arm,parent=parent,latent_mode='mode',output_sha256=sha(dest),valid_frames=1320960))
        records.append(dict(item_id=item['id'],source_id=item['source_id'],arms=arms))
        with (out/f'worker{rank}.jsonl').open('a') as f:f.write(json.dumps(records[-1])+'\n')
        print('A_CODEC',item['id'],flush=True)
    save(out/f'worker{rank}.json',dict(rows=records))


def main(spec):
    assert Path('/kaggle/input').exists()
    began=time.perf_counter();out=Path('a-codec');out.mkdir()
    stages=[p for p in Path('/kaggle/input').rglob('a-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtimes=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtimes)==1
    staged=json.loads(stages[0].read_text());rows=staged['rows']
    assert staged['cohort_sha256']==spec['cohort_sha256'] and len(rows)==64
    assert all(r['official_split']=='train' for r in rows)
    for pin in json.loads(runtimes[0].read_text())['assets']:assert sha(runtimes[0].parent/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');workers=[ctx.Process(target=worker,args=(rank,spec,str(stages[0].parent),str(runtimes[0].parent),rows)) for rank in range(2)]
    for p in workers:p.start()
    for p in workers:p.join()
    assert all(p.exitcode==0 for p in workers)
    rows=[r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())['rows']]
    assert len(rows)==64
    elapsed=time.perf_counter()-began
    save(out/'result.json',dict(status='COMPLETE_A_CODEC_CONTROLS',n_sources=64,n_outputs=128,rows=rows,
        cohort_sha256=spec['cohort_sha256'],wall_s=elapsed,gpu_h=2*elapsed/3600,
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),vae_precision='FP32',training_steps=0))
