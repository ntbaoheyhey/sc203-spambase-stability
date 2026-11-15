"""Kaggle regression: FP16 first and precision switching preserve frozen behavior."""
import hashlib,json,multiprocessing as mp,os,time
from pathlib import Path
from k0_regeneration_worker import sha,save


def worker(rank,spec,stage,runtime,rows):
    os.environ['CUDA_VISIBLE_DEVICES']=str(rank)
    import numpy as np,soundfile as sf,torch
    from core import Engine,Config
    from legacy_core import Engine as LegacyEngine
    torch.set_num_threads(2);out=Path('a-fp16-smoke')
    engine=Engine(Path(runtime)/'runtime','configs/tangoflux_config.yaml',str(out/'RUN_REGISTRY.csv'),spec)
    engine.load()
    legacy=LegacyEngine(engine.runtime,engine.model_config,str(out/'RUN_REGISTRY.csv'),spec)
    legacy.model=engine.model;legacy.vae32=engine.vae32
    def state_digest(module):
        h=hashlib.sha256()
        for name,tensor in sorted(module.state_dict().items()):
            h.update(name.encode());h.update(tensor.detach().cpu().contiguous().numpy().tobytes())
        return h.hexdigest()
    before=state_digest(engine.vae32);results=[]
    for index,item in enumerate(rows[rank::2]):
        x,sr=sf.read(Path(stage)/item['X_file'],dtype='float32',always_2d=True)
        assert sr==44100 and x.shape==(1323000,2);x=torch.from_numpy(x.T.copy())
        half=Config.preset('CUSTOM',vae_fp16=True)
        # First forward in the repaired engine must support the formerly failing path.
        first,record=engine.infer(x,dict(item,id=item['id']+':repaired-half-first'),half)
        for name,p in engine.vae32.state_dict().items():
            assert torch.equal(p.half(),engine.vae16.state_dict()[name])
        baseline,_=legacy.infer(x,dict(item,id=item['id']+':legacy-fp32'),Config.preset('EXACT'))
        variants=[('fp32',Config.preset('EXACT')),('vae_fp16',half),
                  ('amp',Config.preset('CUSTOM',amp=True)),('both',Config.preset('APPROX'))]
        for label,cfg in variants:
            expected=baseline if label=='fp32' else legacy.infer(x,dict(item,id=item['id']+':legacy-'+label),cfg)[0]
            actual=first if label=='vae_fp16' else engine.infer(x,dict(item,id=item['id']+':repaired-'+label),cfg)[0]
            a=actual[...,:1320960].numpy().astype('float64').ravel()
            b=expected[...,:1320960].numpy().astype('float64').ravel()
            error=float(np.max(abs(a-b)));corr=float(np.corrcoef(a,b)[0,1])
            passed=bool(np.isfinite(a).all() and np.isfinite(b).all() and error<=1e-4 and corr>=.99999)
            row=dict(source_id=item['source_id'],item_id=item['id'],precision=label,
                     max_abs=error,correlation=corr,pass_parity=passed,fp16_first=index==0)
            results.append(row)
            with (out/f'worker{rank}.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            assert passed,'Precision regression; do not release retry'
        assert state_digest(engine.vae32)==before,'FP32 weights changed by precision switch'
        print('FP16_SMOKE_SOURCE',rank,item['id'],flush=True)
    save(out/f'worker{rank}.json',dict(rows=results,fp32_state_unchanged=True,half_weights_equal_cast=True))


def main(spec):
    assert Path('/kaggle/input').exists();start=time.perf_counter();out=Path('a-fp16-smoke');out.mkdir()
    stages=[p for p in Path('/kaggle/input').rglob('a-stage/result.json') if sha(p)==spec['stage_sha256']]
    runtimes=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['runtime_sha256']]
    assert len(stages)==len(runtimes)==1
    for pin in json.loads(runtimes[0].read_text())['assets']:assert sha(runtimes[0].parent/pin['path'])==pin['sha256']
    staged=json.loads(stages[0].read_text());assert staged['cohort_sha256']==spec['cohort_sha256']
    index={r['id']:r for r in staged['rows']};rows=[index[i] for i in spec['item_ids']]
    assert len(rows)==len({r['source_id'] for r in rows})==4
    for item in rows:
        assert item['official_split']=='train' and sha(stages[0].parent/item['X_file'])==item['X_sha256']
    ctx=mp.get_context('spawn');ps=[ctx.Process(target=worker,args=(r,spec,str(stages[0].parent),str(runtimes[0].parent),rows)) for r in range(2)]
    for p in ps:p.start()
    for p in ps:p.join()
    assert all(p.exitcode==0 for p in ps)
    reports=[json.loads((out/f'worker{r}.json').read_text()) for r in range(2)]
    rows=[row for report in reports for row in report['rows']];assert len(rows)==16 and all(r['pass_parity'] for r in rows)
    wall=time.perf_counter()-start
    save(out/'result.json',dict(status='COMPLETE_A_FP16_REPAIR_SMOKE',rows=rows,n_sources=4,
        tests=16,all_pass=True,fp32_state_unchanged=True,half_weights_equal_cast=True,
        wall_s=wall,gpu_h=2*wall/3600,quality_scoring_calls=0,cohort_sha256=spec['cohort_sha256'],
        matrix_sha256=spec['matrix_sha256'],core_sha256=sha('core.py'),legacy_core_sha256=sha('legacy_core.py')))
