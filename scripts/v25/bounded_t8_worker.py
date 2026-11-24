"""One bounded T8 repair: reuse 48 pinned rows, compute two, then CPU batching."""
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import time


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    from metric_runtime import Metrics,sha,FRAMES
    import ablation_metrics
    from evaluate import BatchEvaluator
    from runlog import append_run,FIELDS
    start=time.perf_counter();out=Path('t8-repair');out.mkdir()
    prior={r['item_id']:r for r in spec['reference_rows']}
    assert len(prior)==(48 if spec['phase']=='reference' else 50)
    roots=[p for p in Path('/kaggle/input').rglob('t0/result.json') if sha(p)==spec['t0_result_sha256']]
    assert len(roots)==1
    t0root=roots[0].parent;generated=json.loads(roots[0].read_text());assert generated['parity_pass']
    pins={r['path']:r['sha256'] for r in generated['outputs']};items=spec['items'][:50];clean={}
    for p in Path('/kaggle/input').rglob('fgd-audio/result.json'):
        if sha(p) not in spec['audio_result_hashes']:continue
        for row in json.loads(p.read_text())['rows']:
            if row['id'] in {r['id'] for r in items}:
                path=p.parent/row['id']/'C-pcm16.wav';assert sha(path)==row['hashes']['C']['pcm16_wav_sha256'];clean[row['id']]=path
    assert set(clean)=={r['id'] for r in items}
    scratch_root=out/'scratch';scratch_root.mkdir()
    def scratch(_root,_request,calc):
        with tempfile.TemporaryDirectory(prefix='visqol-',dir=scratch_root) as d:return calc(Path(d))
    ablation_metrics.sealed=scratch
    pinned=Metrics(spec,learned=True);extra=ablation_metrics.Extras(pinned,spec)
    @dataclass
    class Config:
        mode:str='EXACT';persistent:bool=True;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=10;solver:str='Euler';guidance:float=1.;seed:int=0
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=True;stitch:str='official'
    reference=[];eval_rows=[];new_rows=0
    for item in items:
        sid=item['id'];begin=time.perf_counter()
        if spec['phase']=='reference' and sid in prior:
            reference.append(prior[sid]);continue
        path=t0root/'audio'/sid/'EXACT.wav';assert sha(path)==pins['t0/audio/'+sid+'/EXACT.wav']
        wave,sr=sf.read(path,always_2d=True,dtype='float64');c,cr=sf.read(clean[sid],always_2d=True,dtype='float64')
        assert sr==cr==44100 and wave.shape==c.shape==(1323000,2) and np.all(wave[FRAMES:]==0)
        wave,c=wave[:FRAMES],c[:FRAMES];yp=scratch_root/(sid+'-S.wav');cp=scratch_root/(sid+'-C.wav')
        sf.write(yp,wave,44100,subtype='FLOAT');sf.write(cp,c,44100,subtype='FLOAT')
        if spec['phase']=='reference':
            scalar=pinned.ns['scalar'](wave,c,[]);local=pinned.ns['paired_metrics'](wave.T,c.T)
            record=dict(item_id=sid,source_id=item['source_id'],mel_ssim=scalar['ssim'],kl_x1000=scalar['kl_x1000'],
                pq=float(pinned.pq.forward([dict(path=str(yp))])[0]['PQ']),visqol=extra.visqol(yp,cp)['value'],clap=pinned.clap(wave),
                si_sdr_local=local['si_sdr'],lsd_local=local['lsd'],correlation_local=float(np.corrcoef(wave.ravel(),c.ravel())[0,1]))
            reference.append(record);new_rows+=1
            append_run(out/'RUN_REGISTRY.csv',spec,Config(),item,time.perf_counter()-begin,
                dict(operation='T8_two_missing_pinned_CPU_rows',scoring_gpu_h=0,support=FRAMES))
            print('T8_NEW_REFERENCE',sid,new_rows,flush=True)
        else:
            reference.append(prior[sid]);eval_rows.append(dict(item_id=sid,candidate=str(yp),reference=str(cp),reference_hash=sha(cp)))
    (out/'pinned.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in reference))
    if spec['phase']=='reference':
        assert new_rows==2
        result=dict(status='COMPLETE_T8_REFERENCE_50',n_items=50,reused_reference_rows=48,new_reference_rows=2,
            original_reference_sha256=spec['reference_sha256'],pinned_sha256=sha(out/'pinned.jsonl'))
    else:
        adapter=BatchEvaluator(pinned,extra,device='cpu',batch_items=4);fast,fast_s=adapter.evaluate(eval_rows)
        parity=[]
        for a,b,item in zip(reference,fast,items):
            assert a['item_id']==b['item_id'];row=dict(item_id=a['item_id'],source_id=a['source_id'])
            for metric in ['mel_ssim','kl_x1000','pq','visqol']:row[metric+'_absdiff']=abs(a[metric]-b[metric])
            u,v=np.array(a['clap']),np.array(b['clap']);row['clap_cosine']=float(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)))
            row['pass']=all(row[m+'_absdiff']<=tol for m,tol in [('mel_ssim',1e-6),('kl_x1000',1e-6),('pq',1e-4),('visqol',1e-6)]) and row['clap_cosine']>=.9999
            parity.append(row)
            append_run(out/'RUN_REGISTRY.csv',spec,Config(),item,fast_s/50,dict(operation='T8_batch_CPU_only',scoring_gpu_h=0,batch_items=4,support=FRAMES))
        with (out/'parity.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(parity[0]));w.writeheader();w.writerows(parity)
        (out/'fast.json').write_text(json.dumps(fast,indent=2)+'\n')
        result=dict(status='COMPLETE_T8_CPU_PARITY' if all(r['pass'] for r in parity) else 'COMPLETE_T8_CPU_PARITY_FAILED',
            n_items=50,pass_parity=all(r['pass'] for r in parity),fast_s=fast_s,device='cpu',gpu_parity='NOT_ADOPTED_UNVALIDATED',
            summary={**{k:max(r[k] for r in parity) for k in parity[0] if k.endswith('_absdiff')},'min_clap_cosine':min(r['clap_cosine'] for r in parity)},
            reference_sha256=spec['reference_sha256'],fad_scope='FAD recipe tested independently in design-checks-r2; no new clean-embedding FAD')
    with (out/'RUN_REGISTRY.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:r['gpu_h']='0';r['metrics_ref']=spec['kernel_ref']+'/t8-repair/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)
    result.update(wall_s=time.perf_counter()-start,gpu_h=0,training_steps=0,registry_sha256=sha(out/'RUN_REGISTRY.csv'))
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
