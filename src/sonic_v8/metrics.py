"""Paper attribute/KL metrics, with intermediate values and exact units."""
import numpy as np
import librosa
from scipy.signal import stft
from sonic_refine.metrics import BAND_MAP, BANDS
from sonic_panel.metrics import paired_metrics


def features(audio, attrs):
    a=np.asarray(audio,dtype=np.float64); y=a.mean(axis=0); out={}
    power=None
    if set(attrs).intersection(set(BAND_MAP)|{'mic','xband','clip'}):
        power=np.abs(librosa.stft(y,n_fft=2048,hop_length=512))**2
        freqs=librosa.fft_frequencies(sr=44100,n_fft=2048)
    for attr in attrs:
        if attr in BAND_MAP:
            lo,hi=BAND_MAP[attr]
            value=power[(freqs>=lo)&(freqs<hi)].sum()/(power.sum()+1e-10)
        elif attr in {'mic','xband'}:
            value=np.array([power[(freqs>=lo)&(freqs<hi)].sum() for lo,hi in zip(BANDS[:-1],BANDS[1:])])
            value=value/(value.sum()+1e-10)
        elif attr=='comp':
            frames=librosa.util.frame(y,frame_length=2048,hop_length=1024)
            value=np.sqrt((frames**2).mean(axis=0)).std()
        elif attr=='punch':
            value=librosa.onset.onset_strength(y=y,sr=44100).mean()
        elif attr=='volume': value=np.sqrt((y*y).mean())
        elif attr=='clip': value=librosa.feature.spectral_flatness(S=power).mean()
        elif attr=='stereo':
            value=np.sqrt(np.mean(((a[0]-a[1])/2)**2))/(np.sqrt(np.mean(((a[0]+a[1])/2)**2))+1e-10)
        elif attr in {'small','big','mix','real'}:
            _,_,z=stft(y,fs=44100,nperseg=1024,noverlap=512)
            mag=np.abs(z);value=np.abs(np.fft.fft(mag-mag.mean(axis=1,keepdims=True),axis=1))[:,:20]
            value=(value/(np.linalg.norm(value)+1e-10)).ravel()
        else: raise ValueError('Unsupported attribute '+attr)
        out[attr]=np.asarray(value)
    return out


def errors(audio,target,attrs):
    left,right=features(audio,attrs),features(target,attrs)
    values={}
    intermediate={}
    for a in attrs:
        x,y=left[a],right[a]
        if a in {'mic','xband'}:
            denom=np.linalg.norm(x)*np.linalg.norm(y)
            if denom==0: raise ValueError('Undefined spectral cosine')
            e=1-np.dot(x,y)/denom
        elif a in {'small','big','mix','real'}: e=np.linalg.norm(x-y)
        else: e=np.abs(x-y)
        values[a]=float(e)
        if x.size<10: intermediate[a]={'estimate':x.tolist(),'target':y.tolist()}
        else: intermediate[a]={'estimate_norm':float(np.linalg.norm(x)),'target_norm':float(np.linalg.norm(y)),'length':int(x.size)}
    return values,intermediate


def log_mel(audio):
    y=np.asarray(audio,dtype=np.float32).mean(axis=0)
    return librosa.power_to_db(librosa.feature.melspectrogram(y=y,sr=44100,n_fft=2048,hop_length=512,n_mels=128),ref=np.max)


def paper_kl(audio,target):
    p,q=(log_mel(x).mean(axis=1) for x in [audio,target])
    p=p/(p.sum()+1e-10);q=q/(q.sum()+1e-10)
    return float(np.sum(p*np.log((p+1e-10)/(q+1e-10))))


def score(audio,target,attrs):
    result=paired_metrics(audio,target)
    result['kl']=paper_kl(audio,target)
    result['attributes'],intermediate=errors(audio,target,attrs)
    return result,intermediate
