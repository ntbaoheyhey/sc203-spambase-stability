"""Descriptive clean roundtrip and single shared integer-lag sensitivity."""
import json
from pathlib import Path
import time
import numpy as np
import soundfile as sf
from scipy.signal import correlate,correlation_lags
from metric_runtime import Metrics,FRAMES,sha,write

def lag_pair(a,b):
    # A single full-support integer lag from stereo-summed cross-correlation.
    n=len(a);assert a.shape==b.shape
    lags=correlation_lags(n,n,mode='full');mask=np.abs(lags)<=2048
    values=sum(correlate(a[:,c],b[:,c],mode='full',method='fft') for c in range(2))[mask]
    choices=lags[mask];best=int(choices[np.argmax(values)])
    aa,bb=(a[best:],b[:n-best]) if best>=0 else (a[:n+best],b[-best:])
    assert aa.shape==bb.shape and len(aa)>=n-2048
    return aa,bb,best

def main(spec):
    start=time.monotonic();out=Path('codec');out.mkdir(exist_ok=False)
    assert spec['mode']=='score'
    # Import calibration caches by hash; never repeat an existing request.
    from dev_worker import imported_cache
    imported=imported_cache();engine=Metrics(spec)
    files={p.name:p for p in Path('/kaggle/input').rglob('*.wav')}
    generated={}
    for p in Path('/kaggle/input').rglob('codec-generated/*/receipt.json'):
        r=json.loads(p.read_text());generated[r['source_id']]=(p.parent,r)
    records=[]
    for row in spec['rows']:
        parent,receipt=generated[row['source_id']]
        assert sha(parent/'Cv.wav')==receipt['sha256']
        paths={};waves={}
        for b,pin in row['audio'].items():
            p=files[row['sample_id']+'_'+b+'.wav'];assert sha(p)==pin['sha256']
            w,sr=sf.read(p,always_2d=True);assert sr==44100 and len(w)>=FRAMES
            paths[b]=out/(row['sample_id']+'_'+b+'.wav')
            sf.write(paths[b],w[:FRAMES],sr,subtype='PCM_16');waves[b]=w[:FRAMES]
        paths['Cv']=parent/'Cv.wav';waves['Cv'],_=sf.read(paths['Cv'],always_2d=True)
        scores={}
        for b in ('input','vae','sonicmaster','Cv','clean'):
            scores[b]=engine.score(paths[b],paths['clean'],[],'cheap')
            scores[b]['pq']=engine.score(paths[b],None,[],'pq')
        aligned={}
        for a,b in (('vae','input'),('Cv','clean')):
            official=scores['Cv']['ssim'] if a=='Cv' else engine.score(paths[a],paths[b],[],'cheap')['ssim']
            request=dict(audio=sha(paths[a]),reference=sha(paths[b]),metric='lag-aligned-ssim',
                lag_limit=2048,method='maximum-stereo-summed-cross-correlation',runtime=engine.binding)
            import hashlib
            key=hashlib.sha256(json.dumps(request,sort_keys=True).encode()).hexdigest()
            cache=Path('alignment-metrics')/key;cache.mkdir(parents=True,exist_ok=True)
            if (cache/'result.json').exists():
                answer=json.loads((cache/'result.json').read_text())
                assert sha(cache/'result.json')==json.loads((cache/'complete.json').read_text())['result_sha256']
            else:
                assert not (cache/'intent.json').exists()
                write(cache/'intent.json',request)
                aa,bb,lag=lag_pair(waves[a],waves[b])
                corrected=engine.ns['scalar'](aa,bb,[])['ssim']
                answer=dict(original_ssim=official,aligned_ssim=corrected,lag_samples=lag,
                    frames=len(aa),lag_shared_across_channels=True,official_metric_changed=False)
                write(cache/'result.json',answer);write(cache/'complete.json',dict(result_sha256=sha(cache/'result.json')))
            aligned[a+'_'+b]=answer
        record=dict(source_id=row['source_id'],scores=scores,alignment=aligned)
        write(out/(row['source_id']+'.json'),record);records.append(record)
    means={b:{m:float(np.mean([r['scores'][b][m] for r in records]))
        for m in ('ssim','pq','kl_x1000','lsd','mr_stft')} for b in ('input','vae','sonicmaster','Cv','clean')}
    score=means['Cv']['ssim'];drop=means['clean']['pq']-means['Cv']['pq']
    write(out/'result.json',dict(status='COMPLETE_DESCRIPTIVE',sources=len(records),means=means,
        reconstruction_ceiling_flag=score<=.70 or drop>=.15,codec_not_main_bottleneck_flag=score>=.90,
        universal_decoder_upper_bound_proven=False,selection=False,rows=records,
        wall_s=time.monotonic()-start,imported_metric_results=imported))
