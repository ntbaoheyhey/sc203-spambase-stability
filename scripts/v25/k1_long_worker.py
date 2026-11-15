"""Four synthetic 90 s same-source sequences; reuse chunks for the stitch contrast."""
import json,multiprocessing as mp,os,time
from pathlib import Path
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage_root,runtime_root,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from core import Engine,Config,stitch_chunks,fit_length
    from runlog import append_run
    torch.set_num_threads(2);out=Path('k1-long');indexed={r['id']:r for r in rows};records=[]
    engine=Engine(Path(runtime_root)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec);engine.load()
    for source in spec['cohort']['sources'][rank::2]:
        folder=out/'audio'/source['source_id'];folder.mkdir(parents=True)
        sequences={}
        for role in ['C','X']:
            parts=[]
            for item_id in source['item_ids']:
                item=indexed[item_id];path=Path(stage_root)/item[role+'_file'];assert sha(path)==item[role+'_sha256']
                wave,sr=sf.read(path,always_2d=True,dtype='float32');assert sr==44100 and wave.shape==(1323000,2);parts.append(wave)
            sequences[role]=np.concatenate(parts);sf.write(folder/(role+'.wav'),sequences[role],sr,subtype='FLOAT')
        item=dict(indexed[source['item_ids'][0]],id=source['source_id']+'-long-proxy')
        config=Config.preset('OFFICIAL',save_chunks=True,vae_batch_size=1,clamp=False)
        official,record=engine.infer(torch.from_numpy(sequences['X'].T.copy()),item,config,folder/'chunks')
        assert record['starts']==[0,882000,1764000,2646000,3528000] and record['decoded_frames']==[1320960]*5
        sf.write(folder/'S_off.wav',official[0].clamp(-1,1).T.numpy(),sr,subtype='FLOAT')
        chunks=[]
        for i in range(5):
            wave,rate=sf.read(folder/'chunks'/f'chunk_{i}.wav',always_2d=True,dtype='float32');assert rate==sr
            chunks.append(torch.from_numpy(wave.T.copy())[None])
        begin=time.perf_counter();fixed=fit_length(stitch_chunks(chunks,record['starts'],3969000,'fix'),3969000)
        sf.write(folder/'S_fix.wav',fixed[0].clamp(-1,1).T.numpy(),sr,subtype='FLOAT')
        append_run(out/'RUN_REGISTRY.csv',spec,Config.preset('OFFICIAL',stitch='fix',clamp=False),item,time.perf_counter()-begin,
            dict(operation='restitch_same_saved_long_chunks',extra_inference_calls=0,natural_contiguous_90s=False,export_clamp=True))
        files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(folder.rglob('*.wav'))]
        row=dict(source=source,record=record,files=files,natural_contiguous_90s=False,
            artificial_join_times_s=[30,60],diagnostic_seams_excluding_joins_s=[20,40,80],
            limitation=spec['cohort']['limitation'])
        records.append(row);save(out/'records'/(source['source_id']+'.json'),row)
        print('K1_LONG_PROXY',source['source_id'],flush=True)
    save(out/f'worker{rank}.json',dict(rows=records))


def main(spec):
    assert Path('/kaggle/input').exists();start=time.perf_counter();out=Path('k1-long');out.mkdir()
    stages=[p for p in Path('/kaggle/input').rglob(spec.get('stage_result_name','k1-long-stage/result.json')) if sha(p)==spec['stage_sha256']]
    runtimes=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtimes)==1
    stage=json.loads(stages[0].read_text());assert stage['cohort_sha256']==spec['cohort_sha256']
    for pin in json.loads(runtimes[0].read_text())['assets']:assert sha(runtimes[0].parent/pin['path'])==pin['sha256']
    ctx=mp.get_context('spawn');processes=[ctx.Process(target=worker,args=(r,spec,str(stages[0].parent),str(runtimes[0].parent),stage['rows'])) for r in range(2)]
    for p in processes:p.start()
    for p in processes:p.join()
    assert all(p.exitcode==0 for p in processes)
    rows=[r for rank in range(2) for r in json.loads((out/f'worker{rank}.json').read_text())['rows']];assert len(rows)==4
    elapsed=time.perf_counter()-start
    save(out/'result.json',dict(status='COMPLETE_K1_SYNTHETIC_LONG_PROXY',rows=rows,n_sources=4,
        natural_contiguous_90s=False,construction=spec['cohort']['construction'],limitation=spec['cohort']['limitation'],
        cohort_sha256=spec['cohort_sha256'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),wall_s=elapsed,gpu_h=2*elapsed/3600,training_steps=0))
