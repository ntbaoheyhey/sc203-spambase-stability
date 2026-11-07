"""Independent CPU replay: upstream functions and direct framed FFT formulae."""
import ast
from pathlib import Path
import numpy as np
import librosa
from scipy.signal import stft,get_window
from scipy.spatial.distance import cosine,euclidean
from skimage.metrics import structural_similarity


def upstream_functions(path):
    module=ast.parse(Path(path).read_text())
    ns={'np':np,'librosa':librosa,'stft':stft,'cosine':cosine,'euclidean':euclidean,'ssim':structural_similarity}
    selected=ast.Module(body=[n for n in module.body if isinstance(n,ast.FunctionDef)],type_ignores=[])
    exec(compile(selected,'upstream_metric_functions','exec'),ns)
    return ns


def attributes(a,b,attrs):
    ns=upstream_functions('vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')
    aa,bb=np.asarray(a,dtype=np.float64),np.asarray(b,dtype=np.float64)
    x,y=aa.mean(0),bb.mean(0);res={}
    bands={'boom':(20,150),'warm':(20,400),'mud':(200,500),'vocal':(350,3500),'clarity':(4000,22050),'bright':(6000,22050),'dark':(6000,22050),'airy':(10000,22050)}
    for attr in attrs:
        if attr in bands:
            lo,hi=bands[attr];v=[ns['band_energy_ratio'](z,44100,lo,hi) for z in [x,y]];e=abs(v[0]-v[1])
        elif attr in {'mic','xband'}:
            bands9=[(20,60),(60,250),(250,500),(500,2000),(2000,4000),(4000,6000),(6000,10000),(10000,16000),(16000,20000)]
            e=cosine(*[ns['multiband_spectral_profile'](z,44100,bands9) for z in [x,y]])
        elif attr in {'small','big','mix','real'}:e=ns['modulation_spectrum_distance'](x,y)
        elif attr=='stereo':e=abs(ns['stereo_energy_ratio'](aa.T)-ns['stereo_energy_ratio'](bb.T))
        else:
            fn={'clip':'spectral_flatness','comp':'dynamic_range_std','punch':'transient_strength','volume':'rms_energy'}[attr]
            v=[ns[fn](z,44100) if attr in {'clip','punch'} else ns[fn](z) for z in [x,y]];e=abs(v[0]-v[1])
        res[attr]=float(e)
    return res


def magnitude(audio,n):
    padded=np.pad(np.asarray(audio,dtype=np.float64),((0,0),(n//2,n//2)),mode='reflect')
    frames=np.lib.stride_tricks.sliding_window_view(padded,n,axis=1)[:,::n//4,:]
    return np.abs(np.fft.rfft(frames*get_window('hann',n),axis=-1)).transpose(0,2,1)


def paired(a,b):
    from sonic_v8.metrics import log_mel
    # KL and SSIM call original author functions; mel construction is separately specified here.
    ns=upstream_functions('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py')
    m=[]
    for v in [a,b]:
        mono=np.mean(np.asarray(v,dtype=np.float32),axis=0)
        power=librosa.feature.melspectrogram(y=mono,sr=44100,n_fft=2048,hop_length=512,n_mels=128)
        m.append(librosa.power_to_db(power,ref=np.max))
    out={'mel_ssim':float(ns['compute_ssim'](*m)),'kl':float(ns['compute_kl'](*m))}
    losses=[]
    for n in [512,1024,2048]:
        x,y=magnitude(a,n),magnitude(b,n)
        for c in range(2):
            u,v=np.maximum(x[c],1e-7),np.maximum(y[c],1e-7)
            losses.append((np.sqrt(np.sum((u-v)**2))/np.sqrt(np.sum(v*v))+np.mean(np.abs(np.log(u)-np.log(v))))/2)
        if n==2048:
            xd=10*np.log10(np.maximum(x*x,1e-10));yd=10*np.log10(np.maximum(y*y,1e-10))
            out['lsd']=float(np.mean(np.sqrt(np.mean((xd-yd)**2,axis=1))))
    out['mr_stft']=float(np.mean(losses))
    x,y=[np.asarray(v,dtype=np.float64) for v in [a,b]]
    x=(x-x.mean(1,keepdims=True)).ravel();y=(y-y.mean(1,keepdims=True)).ravel()
    if np.sum(y*y)<1e-12: out['si_sdr']=None
    elif np.array_equal(a,b):out['si_sdr']=100.0
    else:
        projection=y*(np.sum(x*y)/(np.sum(y*y)+1e-12))
        out['si_sdr']=min(100.,float(10*np.log10((np.sum(projection**2)+1e-12)/(np.sum((x-projection)**2)+1e-12))))
    return out
