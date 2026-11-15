"""Compare the fast evaluator against pinned CPU outputs on 50 locked train items."""
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import time


def main(spec):
    import numpy as np
    import soundfile as sf
    import torch
    from metric_runtime import Metrics,sha,FRAMES
    import ablation_metrics
    from evaluate import BatchEvaluator,frechet
    from runlog import append_run,FIELDS
    assert Path('/kaggle/input').exists();started=time.perf_counter()
    out=Path('t8');out.mkdir()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    roots=[p for p in Path('/kaggle/input').rglob('t0/result.json') if sha(p)==spec['t0_result_sha256']]
    assert len(roots)==1
    t0root=roots[0].parent;generated=json.loads(roots[0].read_text());assert generated['parity_pass']
    pins={r['path']:r['sha256'] for r in generated['outputs']};items=spec['items'][:50]
    clean={}
    for p in Path('/kaggle/input').rglob('fgd-audio/result.json'):
        if sha(p) not in spec['audio_result_hashes']:continue
        for row in json.loads(p.read_text())['rows']:
            if row['id'] in {r['id'] for r in items}:
                path=p.parent/row['id']/'C-pcm16.wav';assert sha(path)==row['hashes']['C']['pcm16_wav_sha256'];clean[row['id']]=path
    assert set(clean)=={r['id'] for r in items} and len(items)==50
    def scratch(_root,_request,calc):
        with tempfile.TemporaryDirectory(prefix='v25-visqol-',dir='/kaggle/temp') as d:return calc(Path(d))
    ablation_metrics.sealed=scratch
    pinned=Metrics(spec,learned=True);extra=ablation_metrics.Extras(pinned,spec)
    reference=[];eval_rows=[];clean_embeddings=[];baseline_s=0.0
    folder=Path('/kaggle/temp/t8-audio');folder.mkdir()
    @dataclass
    class Config:
        mode:str='EXACT';persistent:bool=True;two_gpu:bool=True;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=10;solver:str='Euler';guidance:float=1.;seed:int=0
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=True;stitch:str='official'
    for item in items:
        begin=time.perf_counter();sid=item['id'];path=t0root/'audio'/sid/'EXACT.wav'
        assert sha(path)==pins['t0/audio/'+sid+'/EXACT.wav']
        wave,sr=sf.read(path,always_2d=True,dtype='float64');c,cr=sf.read(clean[sid],always_2d=True,dtype='float64')
        assert sr==cr==44100 and wave.shape==c.shape==(1323000,2) and np.all(wave[FRAMES:]==0)
        wave,c=wave[:FRAMES],c[:FRAMES];yp=folder/(sid+'-S.wav');cp=folder/(sid+'-C.wav')
        sf.write(yp,wave,44100,subtype='FLOAT');sf.write(cp,c,44100,subtype='FLOAT')
        metric_started=time.perf_counter();scalars=pinned.ns['scalar'](wave,c,[])
        scores=dict(item_id=sid,source_id=item['source_id'],mel_ssim=scalars['ssim'],kl_x1000=scalars['kl_x1000'],
            pq=float(pinned.pq.forward([dict(path=str(yp))])[0]['PQ']),visqol=extra.visqol(yp,cp)['value'],
            clap=pinned.clap(wave))
        baseline_s+=time.perf_counter()-metric_started
        local=pinned.ns['paired_metrics'](wave.T,c.T)
        scores.update(si_sdr_local=local['si_sdr'],lsd_local=local['lsd'],correlation_local=float(np.corrcoef(wave.ravel(),c.ravel())[0,1]))
        clean_embeddings.append(pinned.clap(c));reference.append(scores)
        eval_rows.append(dict(item_id=sid,candidate=str(yp),reference=str(cp),reference_hash=sha(cp)))
        with (out/'pinned.jsonl').open('a') as f:f.write(json.dumps(scores,allow_nan=False)+'\n')
        append_run(out/'RUN_REGISTRY.csv',spec,Config(),item,time.perf_counter()-begin,
            dict(operation='T8_pinned_CPU',scoring_gpu_h=0,support=FRAMES))
        print('T8_PINNED',len(reference),50,flush=True)
    adapter=BatchEvaluator(pinned,extra,batch_items=4)
    fast,fast_s=adapter.evaluate(eval_rows)
    rows=[]
    for i,(a,b,item) in enumerate(zip(reference,fast,items)):
        assert a['item_id']==b['item_id']
        row=dict(item_id=a['item_id'],source_id=a['source_id'])
        for metric in ['mel_ssim','kl_x1000','pq','visqol']:row[metric+'_absdiff']=abs(a[metric]-b[metric])
        u,v=np.array(a['clap']),np.array(b['clap']);row['clap_cosine']=float(np.dot(u,v)/(np.linalg.norm(u)*np.linalg.norm(v)))
        row['pass']=all(row[m+'_absdiff']<=tol for m,tol in [('mel_ssim',1e-6),('kl_x1000',1e-6),('pq',1e-4),('visqol',1e-6)]) and row['clap_cosine']>=.9999
        rows.append(row)
        append_run(out/'RUN_REGISTRY.csv',spec,Config(),item,fast_s/len(items),dict(operation='T8_batched',scoring_device='cuda0',batch_items=4,support=FRAMES))
    with (out/'parity.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (out/'fast.json').write_text(json.dumps(fast,indent=2)+'\n')
    summary={k:max(r[k] for r in rows) for k in rows[0] if k.endswith('_absdiff')}
    summary['min_clap_cosine']=min(r['clap_cosine'] for r in rows)
    result=dict(status='COMPLETE_T8_PARITY' if all(r['pass'] for r in rows) else 'COMPLETE_T8_PARITY_FAILED',
        pass_parity=all(r['pass'] for r in rows),n_items=50,summary=summary,pinned_s=baseline_s,fast_s=fast_s,
        speedup=baseline_s/fast_s,pinned_fad=frechet([r['clap'] for r in reference],clean_embeddings),
        fast_fad=frechet([r['clap'] for r in fast],clean_embeddings),fad_note='set-level n50; biased descriptive parity only',
        wall_s=time.perf_counter()-started,gpu_h=2*(time.perf_counter()-started)/3600,training_steps=0)
    # Per-run GPU records distinguish CPU reference from GPU batch; allocated GPU time is in job result.
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for row in registry:
        if json.loads(row['other_params_json'])['operation']=='T8_pinned_CPU':row['gpu_h']='0'
        row['metrics_ref']=spec['kernel_ref']+'/t8/parity.csv'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');print(json.dumps(result),flush=True)
