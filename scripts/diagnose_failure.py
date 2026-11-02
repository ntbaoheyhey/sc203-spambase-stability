"""Explain the observed failure without changing audio or the primary metric."""
import argparse
import csv
import json
import time
from pathlib import Path
import numpy as np
from scipy.signal import correlate, correlation_lags, stft
from msr_lab.common import load_audio, digest, SR
from msr_lab.metrics import metrics


def main():
    p=argparse.ArgumentParser();p.add_argument('--pilot-root',type=Path,required=True);a=p.parse_args()
    out=Path('results/v2/failure-diagnostics-20261102');out.mkdir(parents=True,exist_ok=False);start=time.perf_counter()
    root=a.pilot_root/'results/pilot_validation/audio/215_DT0';target=load_audio(root/'target.wav').astype('float64')
    t=target-target.mean(axis=-1,keepdims=True);energy=float(np.sum(t*t));rows=[];spectra=[];hashes=[]
    for method in ['mixture','base','pre','post','full']:
        path=root/(method+'.wav');x=load_audio(path).astype('float64');e=x-x.mean(axis=-1,keepdims=True)
        alpha=float(np.sum(e*t)/energy);projection=alpha*t;residual=e-projection
        rho=float(np.sum(e*t)/np.sqrt(np.sum(e*e)*energy))
        cross=sum(correlate(e[c],t[c],mode='full',method='fft') for c in range(2));lags=correlation_lags(e.shape[-1],t.shape[-1],mode='full');mask=np.abs(lags)<=int(.1*SR)
        lag=int(lags[mask][np.argmax(np.abs(cross[mask]))])
        f,tt,X=stft(x,fs=SR,nperseg=2048,noverlap=1536,boundary=None);_,_,T=stft(target,fs=SR,nperseg=2048,noverlap=1536,boundary=None)
        for lo,hi in [(0,200),(200,2000),(2000,8000),(8000,22050)]:
            use=(f>=lo)&(f<hi);ratio=10*np.log10((np.sum(abs(X[:,use,:])**2)+1e-20)/(np.sum(abs(T[:,use,:])**2)+1e-20))
            crossstft=X[:,use,:]*np.conj(T[:,use,:]);alignment=float(np.real(crossstft).sum()/(np.abs(crossstft).sum()+1e-20))
            spectra.append({'method':method,'band_low_hz':lo,'band_high_hz':hi,'estimate_vs_target_power_db':float(ratio),'weighted_phase_cosine':alignment})
        score=metrics(x,target)
        rows.append({'method':method,**score,'rms_dbfs':float(20*np.log10(np.sqrt(np.mean(x*x)))),'projection_alpha':alpha,
            'projection_energy':float(np.sum(projection**2)),'residual_energy':float(np.sum(residual**2)),
            'zero_lag_correlation':rho,'max_abs_xcorr_lag_samples_diagnostic_only':lag,
            'max_abs_xcorr_lag_ms_diagnostic_only':lag*1000/SR,'audio_or_metric_adjusted':False})
        hashes.append({'method':method,'source_sha256':digest(path)})
    for filename,data in [('metrics.csv',rows),('bands.csv',spectra),('sources.csv',hashes)]:
        stream=(out/filename).open('w',newline='');writer=csv.DictWriter(stream,list(data[0]));writer.writeheader();writer.writerows(data);stream.close()
    lookup={r['method']:r for r in rows};contrasts=[]
    for m,b in [('pre','base'),('post','base'),('full','pre'),('full','post'),('full','base')]:
        contrasts.append({'contrast':m+'-'+b,'delta_si_sdr_db':lookup[m]['si_sdr_db']-lookup[b]['si_sdr_db'],'delta_snr_db':lookup[m]['snr_db']-lookup[b]['snr_db'],'delta_lsd_db':lookup[m]['lsd_db']-lookup[b]['lsd_db']})
    stream=(out/'contrasts.csv').open('w',newline='');writer=csv.DictWriter(stream,list(contrasts[0]));writer.writeheader();writer.writerows(contrasts);stream.close()
    (out/'run.json').write_text(json.dumps({'command':'python scripts/diagnose_failure.py --pilot-root <original-pilot>','elapsed_seconds':time.perf_counter()-start,'new_inference':False,'primary_metric_unchanged':True,'correlation_lag_not_applied':True},indent=2)+'\n')
    print(json.dumps(rows,indent=2));print(json.dumps(contrasts,indent=2))


if __name__=='__main__':main()
