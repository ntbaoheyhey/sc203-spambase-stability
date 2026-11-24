"""Known artifact generators for diagnostic validation, never restoration."""
import numpy as np
from scipy import ndimage,signal

STRENGTHS={
 'E1':[.25,.65,1.], 'E2':[.25,.6,.9], 'E3':[.2,.5,.85],
 'E4':[.1,.3,.6], 'E5':[4.,12.,24.], 'E6':[2.,6.,12.],
 'E7':[.8,.5,.1], 'E8':[.8,.5,.25], 'E9':[.15,.35,.5], 'E10':[10001,10005,10010]}


def fit(x,n):
    if len(x)>=n:return x[:n]
    return np.pad(x,((0,n-len(x)),(0,0)))


def world_variants(vocal,sr=44100):
    import pyworld as pw
    mono=np.ascontiguousarray(np.mean(vocal,axis=1),dtype=np.float64)
    f0,t=pw.dio(mono,sr,f0_floor=60,f0_ceil=1000,frame_period=10.)
    f0=pw.stonemask(mono,f0,t,sr)
    sp=pw.cheaptrick(mono,f0,t,sr);ap=pw.d4c(mono,f0,t,sr)
    voiced=f0>0
    def synth(pitch):
        wave=pw.synthesize(np.ascontiguousarray(pitch),sp,ap,sr,10.)
        stereo=np.repeat(wave[:,None],2,axis=1)
        return fit(stereo,len(vocal))
    sham=synth(f0)
    if voiced.sum()<100:return sham,[],dict(available=False,voiced_frames=int(voiced.sum()))
    semitone=np.zeros_like(f0);semitone[voiced]=12*np.log2(f0[voiced]/440)
    continuous=np.interp(np.arange(len(f0)),np.flatnonzero(voiced),semitone[voiced])
    # A 510 ms median trend removes vibrato before semitone-grid quantization.
    target=np.round(ndimage.median_filter(continuous,size=51,mode='nearest'))
    results=[]
    for amount in STRENGTHS['E1']:
        pitch=f0.copy();pitch[voiced]=440*2**(((1-amount)*semitone[voiced]+amount*target[voiced])/12)
        results.append(synth(pitch))
    return sham,results,dict(available=True,voiced_frames=int(voiced.sum()),frame_period_ms=10,amounts=STRENGTHS['E1'])


def inject(x,code,level,sr=44100,seed=20261115):
    x=np.asarray(x,dtype=np.float64);amount=STRENGTHS[code][level];n=len(x)
    rng=np.random.default_rng(seed)
    if code=='E2':
        env=np.sqrt(ndimage.uniform_filter1d(np.mean(x*x,axis=1),size=round(.005*sr))+1e-16)
        smooth=ndimage.gaussian_filter1d(env,sigma=.06*sr)
        gain=np.clip(smooth/np.maximum(env,1e-8),0,4)
        return x*((1-amount)+amount*gain[:,None])
    if code=='E3':
        low=signal.sosfiltfilt(signal.butter(4,2000,fs=sr,output='sos'),x,axis=0);high=x-low
        env=np.sqrt(ndimage.uniform_filter1d(np.mean(high*high,axis=1),size=round(.02*sr))+1e-16)
        smooth=ndimage.gaussian_filter1d(env,sigma=.2*sr)
        gain=np.clip(smooth/np.maximum(env,1e-8),0,4)
        return low+high*((1-amount)+amount*gain[:,None])
    if code=='E4':
        time=np.arange(round(.8*sr))/sr
        ir=rng.standard_normal(len(time))*np.exp(-time*6.91/.6);ir[:round(.02*sr)]=0
        ir/=max(np.linalg.norm(ir),1e-12)
        wet=np.column_stack([signal.fftconvolve(x[:,ch],ir)[:n] for ch in range(2)])
        return x+amount*wet
    if code=='E5':
        result=x.copy();positions=rng.choice(np.arange(2,n-2),size=max(1,round(n/sr*4)),replace=False)
        amplitude=amount*max(np.sqrt(np.mean(x*x)),1e-6)
        for p,sign in zip(positions,rng.choice([-1,1],len(positions))):
            result[p-1:p+2]+=sign*amplitude*np.array([.25,1.,.25])[:,None]
        return result
    if code=='E6':
        low=signal.sosfiltfilt(signal.butter(4,2000,fs=sr,output='sos'),x,axis=0)
        return low+(x-low)*10**(amount/20)
    if code=='E7':
        mid=(x[:,0]+x[:,1])/2;side=(x[:,0]-x[:,1])/2*amount
        return np.column_stack([mid+side,mid-side])
    if code=='E8':return x*amount
    if code=='E9':
        delay=2040;shifted=np.pad(x[:-delay],((delay,0),(0,0)))
        return (1-amount)*x+amount*shifted
    if code=='E10':return signal.resample_poly(x,amount,10000,axis=0)
    raise ValueError(code)
