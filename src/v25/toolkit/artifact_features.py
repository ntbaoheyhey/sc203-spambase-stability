"""Continuous E1–E8 diagnostic scores, frozen before music injection results."""
import numpy as np
from scipy import signal, ndimage


def pair(x, y):
    x,y=np.asarray(x,dtype=np.float64),np.asarray(y,dtype=np.float64)
    n=min(len(x),len(y));x,y=x[:n],y[:n]
    if x.shape!=y.shape or x.ndim!=2 or x.shape[1]!=2 or n<2048:
        raise ValueError('Equal stereo support of at least 2048 samples is required')
    if not np.isfinite(x).all() or not np.isfinite(y).all():raise ValueError('Nonfinite signal')
    return x,y


def rms(x):return float(np.sqrt(np.mean(np.asarray(x)**2)))
def db(x):return 20*np.log10(max(float(x),1e-12))


def spectrum(x,sr,n_fft=2048,hop=512):
    f,t,z=signal.stft(x,fs=sr,nperseg=n_fft,noverlap=n_fft-hop,axis=0,boundary=None,padded=False)
    return f,t,np.mean(np.abs(z)**2,axis=1)


def pitch_profile(x,sr=44100):
    import librosa
    mono=librosa.resample(np.mean(x,axis=1),orig_sr=sr,target_sr=22050,res_type='soxr_hq')
    f0,voiced,prob=librosa.pyin(mono,sr=22050,fmin=60,fmax=1000,frame_length=2048,
                              hop_length=220,resolution=.1,center=True,fill_na=np.nan)
    mask=np.isfinite(f0)&voiced
    if mask.sum()<100:return dict(available=False,reason='fewer_than_100_voiced_frames',coverage=float(mask.mean()))
    semitone=np.full(len(f0),np.nan);semitone[mask]=12*np.log2(f0[mask]/440)
    # Interpolation is only for the local trend, never counted as voiced coverage.
    track=np.interp(np.arange(len(f0)),np.flatnonzero(mask),semitone[mask])
    trend=ndimage.median_filter(track,size=51,mode='nearest')
    residual=track-trend
    adjacent=mask[1:]&mask[:-1]
    micro=float(np.std(np.diff(track)[adjacent])) if adjacent.sum() else None
    extent=float(np.percentile(np.abs(residual[mask]),90)*100)
    hnr=[];lpc=[]
    for index in np.flatnonzero(mask)[::max(1,int(mask.sum()//64))]:
        center=int(index*220);start=max(0,center-1024);frame=mono[start:start+2048]
        if len(frame)!=2048 or rms(frame)<1e-6:continue
        frame=(frame-frame.mean())*np.hanning(2048)
        ac=signal.fftconvolve(frame,frame[::-1],mode='full')[2047:]
        lag=round(22050/f0[index]);peak=np.max(ac[max(1,lag-1):lag+2])/max(ac[0],1e-30)
        peak=float(np.clip(peak,1e-6,1-1e-6));hnr.append(10*np.log10(peak/(1-peak)))
        try:
            coeff=librosa.lpc(frame,order=24)
            _,response=signal.freqz([1.],coeff,worN=256)
            curve=20*np.log10(np.maximum(np.abs(response),1e-8));lpc.append(curve-curve.mean())
        except (FloatingPointError,np.linalg.LinAlgError):pass
    return dict(available=True,coverage=float(mask.mean()),voiced_frames=int(mask.sum()),
        adjacent_voiced_frames=int(adjacent.sum()),micro_variation_semitone=micro,vibrato_extent_cents=extent,
        hnr_db=float(np.median(hnr)) if hnr else None,
        lpc_envelope_db=np.mean(lpc,axis=0).tolist() if lpc else None,
        tracker=dict(name='librosa.pyin',resolution_semitone=.1,hop_samples=220,sr=22050))


def pitch_compare(a,b):
    if not a['available'] or not b['available'] or a.get('micro_variation_semitone') is None or b.get('micro_variation_semitone',0) is None or b.get('micro_variation_semitone',0)<1e-6:
        return dict(available=False,score=None,reason='insufficient_voicing_or_reference_microvariation',candidate=a,reference=b)
    ratio=a['micro_variation_semitone']/b['micro_variation_semitone']
    lpc=None
    if a['lpc_envelope_db'] is not None and b['lpc_envelope_db'] is not None:
        lpc=float(np.sqrt(np.mean((np.array(a['lpc_envelope_db'])-np.array(b['lpc_envelope_db']))**2)))
    return dict(available=True,score=float(1-ratio),f0_microvariation_ratio=float(ratio),
        vibrato_extent_ratio=a['vibrato_extent_cents']/max(b['vibrato_extent_cents'],1e-6),
        hnr_difference_db=a['hnr_db']-b['hnr_db'] if a['hnr_db'] is not None and b['hnr_db'] is not None else None,
        lpc_envelope_distance_db=lpc,candidate_coverage=a['coverage'],reference_coverage=b['coverage'])


def onset_profile(x,sr):
    import librosa
    onset=librosa.onset.onset_strength(y=x.mean(1),sr=sr,n_fft=2048,hop_length=256,center=False)
    envelope=np.sqrt(ndimage.uniform_filter1d(np.mean(x*x,axis=1),size=max(1,round(.005*sr))))
    peaks,_=signal.find_peaks(envelope,distance=round(.1*sr),prominence=max(1e-7,float(np.percentile(envelope,90))*.2))
    peaks=sorted(peaks,key=lambda p:envelope[p],reverse=True)[:30]
    attacks=[]
    for p in peaks:
        start=max(0,p-round(.1*sr));trace=envelope[start:p+1]
        lo=np.flatnonzero(trace<=.1*envelope[p]);hi=np.flatnonzero(trace>=.9*envelope[p])
        if len(lo) and len(hi):
            left=int(lo[-1]);after=hi[hi>=left]
            if len(after):attacks.append((int(after[0])-left)*1000/sr)
    return dict(onset_p95=float(np.percentile(onset,95)),attack_ms=float(np.median(attacks)) if attacks else None,n_attacks=len(attacks))


def loudness_profile(x,sr):
    import pyloudnorm as pyln
    weighted=x.copy()
    for filt in pyln.Meter(sr)._filters.values():
        for ch in range(2):weighted[:,ch]=filt.apply_filter(weighted[:,ch])
    values=[]
    for begin in range(0,len(x)-3*sr+1,sr):
        energy=float(np.mean(weighted[begin:begin+3*sr]**2,axis=0).sum())
        if energy>1e-20:values.append(-.691+10*np.log10(energy))
    return dict(rms_db=db(rms(x)),lufs_std=float(np.std(values)) if values else None,n_windows=len(values))


def basic_compare(candidate,reference,sr=44100,codes=None):
    x,y=pair(candidate,reference);codes=set(codes or ['E2','E3','E4','E5','E6','E7','E8']);out={}
    if rms(y)<1e-9:return {c:dict(available=False,score=None,reason='silent_reference') for c in codes}
    if 'E2' in codes:
        a,b=onset_profile(x,sr),onset_profile(y,sr)
        out['E2']=dict(available=b['onset_p95']>1e-8,score=float(1-a['onset_p95']/b['onset_p95']) if b['onset_p95']>1e-8 else None,
            onset_strength_ratio=a['onset_p95']/max(b['onset_p95'],1e-8),candidate_attack_ms=a['attack_ms'],reference_attack_ms=b['attack_ms'])
    need=bool(codes&{'E3','E5','E6'})
    if need:f,t,px=spectrum(x,sr);_,_,py=spectrum(y,sr)
    if 'E3' in codes:
        edges=np.geomspace(2000,min(20000,sr*.48),9);correlations=[]
        for lo,hi in zip(edges[:-1],edges[1:]):
            mask=(f>=lo)&(f<hi);a=np.sqrt(px[mask].mean(0));b=np.sqrt(py[mask].mean(0))
            if np.std(a)>1e-10 and np.std(b)>1e-10:correlations.append(float(np.corrcoef(a,b)[0,1]))
        out['E3']=dict(available=bool(correlations),score=float(1-np.mean(correlations)) if correlations else None,band_envelope_correlations=correlations)
    if 'E4' in codes:
        width=max(1,round(.01*sr));energy=ndimage.uniform_filter1d(np.mean(y*y,axis=1),size=width)
        peaks,_=signal.find_peaks(energy,distance=round(.3*sr),prominence=float(np.percentile(energy,90))*.2)
        ratios=[]
        for z in [x,y]:
            values=[]
            for p in peaks:
                if p+round(.25*sr)>=len(z):continue
                early=np.mean(z[p:p+round(.05*sr)]**2);late=np.mean(z[p+round(.05*sr):p+round(.25*sr)]**2)
                if early>1e-12:values.append(10*np.log10(max(late,1e-20)/early))
            ratios.append(float(np.median(values)) if values else None)
        out['E4']=dict(available=all(v is not None for v in ratios),score=ratios[0]-ratios[1] if all(v is not None for v in ratios) else None,
            candidate_late_early_db=ratios[0],reference_late_early_db=ratios[1],n_reference_peaks=len(peaks))
    if 'E5' in codes:
        quiet=np.mean(py,axis=0)<=np.percentile(np.mean(py,axis=0),20);mask=f>=5000
        flat=[];counts=[];crest=[]
        for z,p in [(x,px),(y,py)]:
            high=p[mask][:,quiet]+1e-20
            flat.append(float(np.mean(np.exp(np.mean(np.log(high),axis=0))/np.mean(high,axis=0))))
            derivative=np.max(np.abs(np.diff(z,axis=0)),axis=1)/max(rms(z),1e-12)
            counts.append(int(np.sum(derivative>8)))
            crest.append(db(np.max(np.abs(z))/max(rms(z),1e-12)))
        out['E5']=dict(available=True,score=float((counts[0]-counts[1])/(len(x)/sr)+100*(flat[0]-flat[1])),
            derivative_peak_count=counts,quiet_hf_flatness=flat,crest_db=crest)
    if 'E6' in codes:
        ff,_,a=spectrum(x,sr,8192,2048);_,_,b=spectrum(y,sr,8192,2048)
        a,b=a.mean(1),b.mean(1);centers=1000*2.**(np.arange(-13,14)/3)
        differences=[];kept=[]
        for center in centers:
            mask=(ff>=center/2**(1/6))&(ff<center*2**(1/6))
            if mask.any() and b[mask].sum()>1e-16:
                differences.append(float(10*np.log10(max(a[mask].sum(),1e-20)/b[mask].sum())));kept.append(float(center))
        delta=np.array(differences);shape=delta-np.median(delta)
        out['E6']=dict(available=bool(len(delta)),score=float(np.sqrt(np.mean(shape**2))) if len(delta) else None,
            centers_hz=kept,difference_db=differences,global_gain_db=float(np.median(delta)) if len(delta) else None)
    if 'E7' in codes:
        ratio=[]
        for z in [x,y]:ratio.append(db(rms((z[:,0]-z[:,1])/2))-db(rms((z[:,0]+z[:,1])/2)))
        out['E7']=dict(available=True,score=float(abs(ratio[0]-ratio[1])),side_mid_db=ratio)
    if 'E8' in codes:
        a,b=loudness_profile(x,sr),loudness_profile(y,sr)
        valid=a['lufs_std'] is not None and b['lufs_std'] is not None
        out['E8']=dict(available=valid,score=float(abs(a['rms_db']-b['rms_db'])+abs(a['lufs_std']-b['lufs_std'])) if valid else None,candidate=a,reference=b)
    return out
