"""Transparent diagnostic metrics; these are NOT official challenge MMSNR/FAD."""
import numpy as np
from scipy.signal import stft

def metrics(estimate,target):
    e=np.asarray(estimate,dtype=np.float64);s=np.asarray(target,dtype=np.float64)
    if e.shape!=s.shape: raise ValueError(f'Shape mismatch: {e.shape} vs {s.shape}')
    if not np.isfinite(e).all() or not np.isfinite(s).all(): raise ValueError('Non-finite samples')
    rms=float(np.sqrt(np.mean(s*s)))
    if rms<1e-5: return dict(si_sdr_db=None,snr_db=None,lsd_db=None,target_rms=rms,active=False)
    # One joint stereo projection; mean removed per channel. No alignment to the reference.
    ec=e-e.mean(axis=-1,keepdims=True);sc=s-s.mean(axis=-1,keepdims=True)
    energy=np.sum(sc*sc)
    if energy<1e-12: return dict(si_sdr_db=None,snr_db=None,lsd_db=None,target_rms=rms,active=False)
    projection=np.sum(ec*sc)/(energy+1e-12)*sc
    si=10*np.log10((np.sum(projection**2)+1e-12)/(np.sum((ec-projection)**2)+1e-12))
    snr=10*np.log10((np.sum(s*s)+1e-12)/(np.sum((e-s)**2)+1e-12))
    _,_,es=stft(e,nperseg=2048,noverlap=1536,boundary=None)
    _,_,ss=stft(s,nperseg=2048,noverlap=1536,boundary=None)
    # Fixed -80 dB amplitude floor; RMS across frequency, mean over channel and time.
    logdiff=20*np.log10(np.maximum(np.abs(es),1e-4))-20*np.log10(np.maximum(np.abs(ss),1e-4))
    lsd=np.sqrt(np.mean(logdiff**2,axis=-2)).mean()
    return dict(si_sdr_db=float(si),snr_db=float(snr),lsd_db=float(lsd),target_rms=rms,active=True)

def paired_bootstrap(differences,groups,seed=203,repeats=10000):
    # The grouping unit must be reported; exact target hashes do not prove song independence.
    unique=sorted(set(groups))
    vals=np.array([np.mean([x for x,g in zip(differences,groups) if g==key]) for key in unique])
    if not len(vals): raise ValueError('No paired observations')
    rng=np.random.default_rng(seed)
    boots=vals[rng.integers(len(vals),size=(repeats,len(vals)))].mean(axis=1)
    return dict(mean_delta=float(vals.mean()),ci_low=float(np.quantile(boots,.025)),
                ci_high=float(np.quantile(boots,.975)),n_groups=len(vals),seed=seed,repeats=repeats)
