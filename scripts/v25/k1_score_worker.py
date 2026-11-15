"""Pinned K1 window scores and local alignment diagnostics on Kaggle CPU."""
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
    import torch
    from metric_runtime import Metrics,load_pq,checkpoint,sha
    from ablation_metrics import Extras
    from segments import local_pair,WindowVisqol
    from align import estimate_lag,compensate,window_lags
    from detectors import comb_features,drift_features
    from runlog import append_run,FIELDS
    torch.set_num_threads(2)
    started=time.perf_counter();out=Path('k1-score');out.mkdir()
    inference=[p for p in Path('/kaggle/input').rglob('k1-inference/result.json') if sha(p)==spec['inference_sha256']]
    staging=[p for p in Path('/kaggle/input').rglob('k1-stage/result.json') if sha(p)==spec['stage_sha256']]
    assert len(inference)==len(staging)==1
    generated=json.loads(inference[0].read_text());staged=json.loads(staging[0].read_text())
    outputs={r['item_id']:r for r in generated['rows']};items=[r for r in staged['rows'] if r['source_id'] in spec['source_ids']]
    assert len(items)==12 and len({r['source_id'] for r in items})==6
    evaluator=Metrics(spec,learned=False)
    evaluator.pq=load_pq(checkpoint(next(p for p in spec['metric_pins'] if 'audiobox' in p['repo'])))
    extra=Extras(evaluator,spec);visqol=WindowVisqol(extra.binary,extra.model)
    @dataclass
    class Config:
        mode:str='EXACT';persistent:bool=True;two_gpu:bool=True;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=True;steps:int=10;solver:str='Euler';guidance:float=1.;seed:int=0
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=True;stitch:str='official'
    regions=[('0_19.9',0,19.9),('0_20',0,20),('20_30',20,30),('21_29',21,29),
        ('20_22.5',20,22.5),('22.5_25',22.5,25),('25_27.5',25,27.5),('27.5_30',27.5,30)]
    rows=[]
    def write(name,record):
        with (out/name).open('a') as f:f.write(json.dumps(record,allow_nan=False)+'\n')
    for item in items:
        source=outputs[item['id']];waves={}
        clean=staging[0].parent/item['C_file'];assert sha(clean)==item['C_sha256']
        c,sr=sf.read(clean,always_2d=True,dtype='float64');assert sr==44100;c=c[:1320960]
        for arm,pin in source['arms'].items():
            path=inference[0].parent/pin['file'];assert sha(path)==pin['sha256']
            wave,rate=sf.read(path,always_2d=True,dtype='float64');assert rate==44100
            waves[arm]=wave[:1320960] if arm!='chunk2' else wave
        for arm,wave in waves.items():
            candidates=regions if arm!='chunk2' else [('20_30',20,30)]
            for name,left,right in candidates:
                start,stop=round(left*sr),min(round(right*sr),1320960)
                a=wave[start:stop] if arm!='chunk2' else wave[:stop-start]
                b=c[start:stop];n=min(len(a),len(b));a,b=a[:n],b[:n]
                lag=estimate_lag(a,b,4410,'xcorr',sr);gcc=estimate_lag(a,b,4410,'gcc_phat',sr)
                for aligned in [False,True]:
                    begin=time.perf_counter()
                    if aligned and lag['lag_samples'] is None:
                        write('missing.jsonl',dict(item_id=item['id'],arm=arm,region=name,aligned=True,reason='undefined_lag'));continue
                    if aligned:aa,bb,support=compensate(a,b,lag['lag_samples'],gain_match=False)
                    else:aa,bb,support=a,b,dict(common_frames=n,lag_samples=0,candidate_trim=0,reference_trim=0)
                    scalar=evaluator.ns['scalar'](aa,bb,[])
                    record=dict(item_id=item['id'],source_id=item['source_id'],vocal_class=item['vocal_class'],arm=arm,
                        region=name,aligned=aligned,support=support,base_trim_frames=2040,start_s=left,end_s=stop/sr,
                        **local_pair(aa,bb),mel_ssim=float(scalar['ssim']),kl_x1000=float(scalar['kl_x1000']),
                        lag_xcorr=lag['lag_samples'],lag_gcc=gcc['lag_samples'])
                    with tempfile.TemporaryDirectory(prefix='v25-k1-score-',dir='/kaggle/temp') as d:
                        path=Path(d)/'candidate.wav';sf.write(path,aa,sr,subtype='FLOAT')
                        record['pq']=float(evaluator.pq.forward([dict(path=str(path))])[0]['PQ'])
                        record['visqol']=visqol(aa,bb,sr) if len(aa)>=3*sr else None
                        record['visqol_status']='pinned_window_48k_PCM16' if len(aa)>=3*sr else 'below_3s_unavailable'
                    assert all(np.isfinite(record[k]) for k in ['mel_ssim','kl_x1000','pq'])
                    rows.append(record);write('per_region.jsonl',record)
                    config=Config(mode='EXACT' if arm=='S_on' else 'OFFICIAL',skip_redundant=arm=='S_on',stitch='fix' if arm=='S_fix' else 'official')
                    append_run(out/'RUN_REGISTRY.csv',spec,config,item,time.perf_counter()-begin,
                        dict(operation='pinned_K1_window_scoring',arm=arm,region=name,aligned=aligned,common_frames=len(aa),scoring_gpu_h=0))
            if arm!='chunk2':
                diagnostic=dict(item_id=item['id'],source_id=item['source_id'],arm=arm,
                    E9_vs_C=comb_features(wave,c),E9_vs_S_on=comb_features(wave,waves['S_on']),
                    E10_vs_C=drift_features(wave,c),E10_vs_S_on=drift_features(wave,waves['S_on']),
                    seam_peaks={m:estimate_lag(wave[21*sr:29*sr],waves['S_on'][21*sr:29*sr],4410,m,sr) for m in ['xcorr','gcc_phat']},
                    seam_window_peaks=window_lags(wave[20*sr:29*sr],waves['S_on'][20*sr:29*sr],sr,1,1,4410),
                    detector_status='FEATURES_ONLY_UNTIL_T5_GATE')
                write('diagnostics.jsonl',diagnostic)
                for t in range(29):
                    write('local_1s.jsonl',dict(item_id=item['id'],source_id=item['source_id'],arm=arm,start_s=t,
                        **local_pair(wave[t*sr:(t+1)*sr],c[t*sr:(t+1)*sr])))
        print('K1_SCORED',item['id'],len(rows),flush=True)
    with (out/'RUN_REGISTRY.csv').open() as f:registry=list(csv.DictReader(f))
    for row in registry:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/k1-score/per_region.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(registry)
    result=dict(status='COMPLETE_K1_PINNED_SCORE_PART',part=spec['part'],n_sources=6,n_items=12,n_regions=len(rows),
        wall_s=time.perf_counter()-started,gpu_h=0,evaluator='pinned singleton CPU FP32; window ViSQOL same binary/model',
        cohort_sha256=spec['cohort_sha256'],inference_sha256=spec['inference_sha256'],registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        per_region_sha256=sha(out/'per_region.jsonl'),training_steps=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
