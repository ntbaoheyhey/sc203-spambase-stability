"""Time/band/stem measurements on explicitly equal support."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np
from scipy import signal


def equal_support(*waves, valid_frames=None):
    lengths=[len(x) for x in waves]
    n=min(lengths+([int(valid_frames)] if valid_frames is not None else []))
    if n<=0:raise ValueError('Empty common support')
    return [np.asarray(x[:n],dtype=np.float64) for x in waves],dict(
        common_frames=n,original_frames=lengths,trim_frames=[m-n for m in lengths])


def regions(n,sr=44100):
    rows=[]
    for width in [1,5]:
        for start in range(0,n-width*sr+1,width*sr):
            rows.append(dict(region=f'sliding_{width}s',start=start,stop=start+width*sr))
    fixed=[('0_20',0,20),('20_30',20,30),('20_22.5',20,22.5),
        ('22.5_25',22.5,25),('25_27.5',25,27.5),('27.5_30',27.5,30)]
    for name,a,b in fixed:
        start,stop=round(a*sr),min(round(b*sr),n)
        if stop>start:rows.append(dict(region=name,start=start,stop=stop))
    return rows


def erb_edges(sr=44100):
    lo,hi=20.,min(20000.,sr*.499)
    erb=lambda x:21.4*np.log10(1+.00437*x)
    return (10**(np.linspace(erb(lo),erb(hi),9)/21.4)-1)/.00437


def local_pair(x,y):
    x=np.asarray(x,dtype=np.float64);y=np.asarray(y,dtype=np.float64)
    a=x-x.mean(0);b=y-y.mean(0)
    if np.sum(b*b)<1e-20:return dict(si_sdr_local=None,lsd_local=None)
    target=b*(np.sum(a*b)/np.sum(b*b))
    sisdr=10*np.log10(max(np.sum(target*target),1e-30)/max(np.sum((a-target)**2),1e-30))
    _,_,sx=signal.stft(x,fs=44100,nperseg=2048,noverlap=1536,axis=0,boundary=None)
    _,_,sy=signal.stft(y,fs=44100,nperseg=2048,noverlap=1536,axis=0,boundary=None)
    delta=20*np.log10(np.maximum(np.abs(sx),1e-7))-20*np.log10(np.maximum(np.abs(sy),1e-7))
    return dict(si_sdr_local=float(sisdr),lsd_local=float(np.sqrt(np.mean(delta**2,axis=0)).mean()))


def short_term_lufs(wave,sr):
    """BS.1770 K-weighted stereo energy in ungated 3 s windows, mean in LUFS."""
    if len(wave)<3*sr:return None
    import pyloudnorm as pyln
    weighted=wave.copy();meter=pyln.Meter(sr)
    for filt in meter._filters.values():
        for channel in range(weighted.shape[1]):
            weighted[:,channel]=filt.apply_filter(weighted[:,channel])
    values=[]
    for start in range(0,len(wave)-3*sr+1,sr):
        energy=np.mean(weighted[start:start+3*sr]**2,axis=0).sum()
        if energy>0:values.append(-.691+10*np.log10(energy))
    return float(np.mean(values)) if values else None


class WindowVisqol:
    def __init__(self,binary,model):self.binary,self.model=Path(binary),Path(model)

    def __call__(self,wave,reference,sr):
        if len(wave)<3*sr:return None
        import librosa
        import soundfile as sf
        with tempfile.TemporaryDirectory(prefix='v25-window-visqol-') as name:
            folder=Path(name);paths=[]
            for label,x in [('reference',reference),('degraded',wave)]:
                y=librosa.resample(x.mean(1),orig_sr=sr,target_sr=48000,res_type='soxr_hq')
                p=folder/(label+'.wav');sf.write(p,np.clip(y,-1,1),48000,subtype='PCM_16');paths.append(p)
            with (folder/'pairs.csv').open('w') as stream:
                w=csv.writer(stream);w.writerow(['reference','degraded']);w.writerow(paths)
            subprocess.run([str(self.binary),'--batch_input_csv',str(folder/'pairs.csv'),
                '--results_csv',str(folder/'scores.csv'),'--similarity_to_quality_model',str(self.model)],
                capture_output=True,text=True,check=True)
            rows=list(csv.DictReader((folder/'scores.csv').open()));assert len(rows)==1
            value=float(rows[0]['moslqo']);assert np.isfinite(value);return value


def analyze(wave,reference,sr=44100,valid_frames=None,pinned_scalar=None,visqol=None,
            include_bands=True,stem='mixture'):
    if sr!=44100:raise ValueError('Pinned scalar protocol requires 44.1 kHz')
    (x,y),trim=equal_support(wave,reference,valid_frames=valid_frames)
    assert x.shape==y.shape and x.ndim==2 and x.shape[1]==2
    assert np.isfinite(x).all() and np.isfinite(y).all()
    pairs=[('full',x,y)]
    if include_bands:
        edges=erb_edges(sr)
        for i,(lo,hi) in enumerate(zip(edges[:-1],edges[1:])):
            sos=signal.butter(4,[lo,hi],fs=sr,btype='bandpass',output='sos')
            pairs.append((f'ERB{i+1}_{lo:.1f}_{hi:.1f}',signal.sosfiltfilt(sos,x,axis=0),signal.sosfiltfilt(sos,y,axis=0)))
    import librosa
    rows=[]
    for band,a,b in pairs:
        for reg in regions(len(x),sr):
            start,stop=reg['start'],reg['stop'];aa,bb=a[start:stop],b[start:stop]
            row=dict(**reg,start_s=start/sr,stop_s=stop/sr,frames=stop-start,band=band,stem=stem,**local_pair(aa,bb))
            for label,z in [('candidate',aa),('reference',bb)]:
                row[label+'_rolloff_hz']=float(librosa.feature.spectral_rolloff(y=z.T,sr=sr,
                    n_fft=2048,hop_length=512,center=False,roll_percent=.85).mean())
                row[label+'_short_term_lufs']=short_term_lufs(z,sr)
            row['mel_ssim']=float(pinned_scalar(aa,bb,[])['ssim']) if pinned_scalar else None
            row['mel_ssim_status']='pinned_scalar' if pinned_scalar else 'unavailable_no_pinned_evaluator'
            row['visqol']=visqol(aa,bb,sr) if visqol and len(aa)>=3*sr else None
            row['visqol_status']='one_window_audio48k_PCM16' if visqol and len(aa)>=3*sr else (
                'unavailable_below_3s' if len(aa)<3*sr else 'unavailable_no_pinned_binary')
            rows.append(row)
    return dict(trim=trim,rows=rows,local_metrics_note='SI-SDR/LSD local; not mentor metrics',
        visqol_note='Pinned binary/model; window score differs from full-clip mean of 3 crops')


def main():
    import soundfile as sf
    p=argparse.ArgumentParser();p.add_argument('candidate');p.add_argument('reference')
    p.add_argument('--output',required=True);p.add_argument('--valid-frames',type=int)
    p.add_argument('--metric-spec');p.add_argument('--basic',action='store_true')
    p.add_argument('--no-bands',action='store_true');p.add_argument('--stem-pairs')
    args=p.parse_args();assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    scalar=visqol=None
    if not args.basic:
        if not args.metric_spec:p.error('--metric-spec required unless explicitly --basic')
        from metric_runtime import Metrics
        from ablation_metrics import Extras
        spec=json.loads(Path(args.metric_spec).read_text());engine=Metrics(spec,learned=False)
        extra=Extras(engine,spec);scalar=engine.ns['scalar'];visqol=WindowVisqol(extra.binary,extra.model)
    x,sr=sf.read(args.candidate,always_2d=True);y,rr=sf.read(args.reference,always_2d=True);assert sr==rr
    results=[analyze(x,y,sr,args.valid_frames,scalar,visqol,not args.no_bands)]
    if args.stem_pairs:
        for stem,paths in json.loads(Path(args.stem_pairs).read_text()).items():
            with np.load(paths['candidate'],allow_pickle=False) as a,np.load(paths['reference'],allow_pickle=False) as b:
                results.append(analyze(a[stem].T,b[stem].T,sr,args.valid_frames,scalar,visqol,not args.no_bands,stem))
    Path(args.output).write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main()
