"""K1 synthetic-proxy E9/E10 diagnostics with splice exclusion, no human claims."""
from dataclasses import dataclass
import csv,hashlib,json,time
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    from detectors import comb_features,drift_features
    from runlog import append_run,FIELDS
    start=time.perf_counter();out=Path('k1-long-score');out.mkdir();(out/'sources').mkdir()
    matches=[p for p in Path('/kaggle/input').rglob('k1-long/result.json') if sha(p)==spec['inference_sha256']]
    assert len(matches)==1
    generated=json.loads(matches[0].read_text());assert generated['n_sources']==4 and not generated['natural_contiguous_90s']
    @dataclass
    class Config:
        mode:str='OFFICIAL';persistent:bool=True;two_gpu:bool=False;vae_fp16:bool=False;amp:bool=False
        skip_redundant:bool=False;steps:int=10;solver:str='Euler';guidance:float=1.;seed:int=0
        vae_mode:str='mode';prompt_mode:str='given';input_gain:str='none';clamp:bool=False;stitch:str='official'
    def eligible(window):
        return all(window['end_s']<=t-1 or window['start_s']>=t+1 for t in [30,60])
    records=[]
    for item in generated['rows']:
        sid=item['source']['source_id'];pins={Path(p['path']).name:p for p in item['files'] if '/chunks/' not in p['path']}
        waves={}
        for arm in ['C','S_off','S_fix']:
            pin=pins[arm+'.wav'];path=matches[0].parent/pin['path'];assert sha(path)==pin['sha256']
            wave,sr=sf.read(path,always_2d=True,dtype='float64')
            assert sr==44100 and wave.shape==(3969000,2) and np.isfinite(wave).all()
            waves[arm]=wave[:3966960]
        details=[]
        for candidate,reference in [('S_off','C'),('S_fix','C'),('S_off','S_fix')]:
            began=time.perf_counter();a,b=waves[candidate],waves[reference]
            comb=comb_features(a,b);drift=drift_features(a,b,max_lag_s=.30)
            comb['validation_status']=drift['validation_status']='FEATURES_ONLY_PENDING_T5_MACHINE_VALIDATION'
            crows=[w for w in comb['windows'] if eligible(w) and w['available']]
            csummary={key:float(np.median([w[key] for w in crows])) if crows else None for key in ['target_excess','peak_excess']}
            dsummary={}
            for method in ['xcorr','gcc_phat']:
                rows=[w for w in drift['windows'] if eligible(w) and w[method]['lag_samples'] is not None]
                if len(rows)<3:dsummary[method]=dict(available=False,n_valid=len(rows));continue
                t=np.array([(w['start_s']+w['end_s'])/2 for w in rows]);y=np.array([w[method]['lag_samples'] for w in rows])
                slope,offset=np.polyfit(t,y,1)
                dsummary[method]=dict(available=True,n_valid=len(rows),slope_samples_per_s=float(slope),
                    slope_ms_per_s=float(slope*1000/44100),offset_samples=float(offset),
                    lag_span_samples=int(np.ptp(y)),bound_hits=int(np.sum(np.abs(y)>=13230)),
                    residual_rms_samples=float(np.sqrt(np.mean((y-slope*t-offset)**2))))
            summary=dict(source_id=sid,candidate=candidate,reference=reference,
                common_frames=3966960,excluded_splice_intervals_s=[[29,31],[59,61]],
                E9_filtered=csummary,E10_filtered=dsummary,features_only=True,natural_contiguous_90s=False)
            records.append(summary);details.append(dict(**summary,E9_all_windows=comb,E10_all_windows=drift))
            append_run(out/'RUN_REGISTRY.csv',spec,Config(stitch='fix' if candidate=='S_fix' else 'official'),
                dict(id=sid+':'+candidate+':'+reference,source_id=sid,official_split='train'),time.perf_counter()-began,
                dict(operation='K1_long_proxy_diagnostics',candidate=candidate,reference=reference,
                     max_lag_s=.30,exclude_splice_intervals_s=[[29,31],[59,61]],scoring_gpu_h=0))
        (out/'sources'/(sid+'.json')).write_text(json.dumps(details,indent=2,allow_nan=False)+'\n')
        print('K1_LONG_SCORED',sid,flush=True)
    with (out/'RUN_REGISTRY.csv').open() as stream:
        registry=list(csv.DictReader(stream))
    for row in registry:
        row['gpu_h']='0'
        row['metrics_ref']=spec['kernel_ref']+'/k1-long-score/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS)
        writer.writeheader();writer.writerows(registry)
    result=dict(status='COMPLETE_K1_LONG_PROXY_DIAGNOSTICS',n_sources=4,n_comparisons=len(records),
        rows=records,wall_s=time.perf_counter()-start,gpu_h=0,training_steps=0,
        natural_contiguous_90s=False,labels_produced=0,inference_sha256=spec['inference_sha256'],
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),limitation=generated['limitation'])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

