"""Equal-support lag/gain analysis; positive lag means candidate is late."""
import argparse
import json
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.fft import next_fast_len, rfft, irfft


def stereo(x):
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    if x.ndim != 2 or not len(x) or not np.isfinite(x).all():
        raise ValueError('Expected finite audio [frames, channels]')
    return x


def estimate_lag(candidate, reference, max_lag=4410, method='gcc_phat', sr=44100):
    x, y = stereo(candidate), stereo(reference)
    if x.shape[1] != y.shape[1]:
        raise ValueError('Channel mismatch')
    x = x-x.mean(axis=0); y = y-y.mean(axis=0)
    if np.linalg.norm(x) < 1e-10 or np.linalg.norm(y) < 1e-10:
        return dict(lag_samples=None, method=method, reason='silence_or_constant', peaks=[])
    n = next_fast_len(len(x)+len(y)-1)
    cross = np.sum(rfft(x, n=n, axis=0)*np.conj(rfft(y, n=n, axis=0)), axis=1)
    if not np.any(np.abs(cross)>0):
        return dict(lag_samples=None, method=method, reason='zero_cross_spectrum', peaks=[])
    if method == 'gcc_phat':
        cross /= np.maximum(np.abs(cross), np.max(np.abs(cross))*1e-12)
    elif method != 'xcorr':
        raise ValueError(method)
    circular = irfft(cross, n=n)
    lags = signal.correlation_lags(len(x), len(y), mode='full')
    corr = np.r_[circular[-(len(y)-1):], circular[:len(x)]] if len(y)>1 else circular[:len(x)]
    keep = np.abs(lags) <= max_lag; corr, lags = corr[keep], lags[keep]
    score = np.abs(corr)
    indices, _ = signal.find_peaks(score, distance=max(1, round(sr*.001)))
    indices = np.unique(np.r_[indices, np.argmax(score)])
    indices = sorted(indices, key=lambda i:score[i], reverse=True)[:5]
    peak = float(score.max())
    return dict(lag_samples=int(lags[int(np.argmax(score))]), method=method,
        convention='positive=candidate_delayed', peaks=[dict(lag_samples=int(lags[i]),
            relative_height=float(score[i]/peak), signed_height=float(corr[i])) for i in indices])


def compensate(candidate, reference, lag_samples, gain_match=False):
    x, y = stereo(candidate), stereo(reference)
    if lag_samples is None:
        raise ValueError('Undefined lag cannot be compensated')
    lag = int(lag_samples); sx, sy = max(lag,0), max(-lag,0)
    n = min(len(x)-sx, len(y)-sy)
    if n <= 0:
        raise ValueError('No common support after lag compensation')
    a, b = x[sx:sx+n].copy(), y[sy:sy+n].copy()
    gain = float(np.sum(a*b)/max(np.sum(a*a),1e-30)) if gain_match else 1.
    return a*gain, b, dict(lag_samples=lag, gain=gain, common_frames=n,
        candidate_start=sx, reference_start=sy, candidate_trim=len(x)-n, reference_trim=len(y)-n)


def window_lags(candidate, reference, sr=44100, window_s=1., hop_s=1., max_lag=4410):
    x,y = stereo(candidate),stereo(reference); n=min(len(x),len(y))
    width,hop=round(window_s*sr),round(hop_s*sr)
    if min(width,hop)<=0: raise ValueError('Positive window/hop required')
    return [dict(start_s=start/sr,end_s=(start+width)/sr,
        **{m:estimate_lag(x[start:start+width],y[start:start+width],max_lag,m,sr)
            for m in ['xcorr','gcc_phat']}) for start in range(0,n-width+1,hop)]


def main():
    import soundfile as sf
    p=argparse.ArgumentParser();p.add_argument('candidate');p.add_argument('reference')
    p.add_argument('--output',required=True);p.add_argument('--max-lag',type=int,default=4410)
    p.add_argument('--window',type=float,default=1);p.add_argument('--gain-match',action='store_true')
    args=p.parse_args();assert Path('/kaggle/input').exists(),'Kaggle-only analysis'
    x,sr=sf.read(args.candidate,always_2d=True);y,rr=sf.read(args.reference,always_2d=True);assert sr==rr
    records={m:estimate_lag(x,y,args.max_lag,m,sr) for m in ['xcorr','gcc_phat']}
    result=dict(global_lags=records,windows=window_lags(x,y,sr,args.window,args.window,args.max_lag))
    lag=records['xcorr']['lag_samples']
    if lag is not None:
        a,b,info=compensate(x,y,lag,args.gain_match);result['compensation']=info
        dest=Path(args.output).with_suffix('');sf.write(str(dest)+'-candidate.wav',a,sr,subtype='FLOAT')
        sf.write(str(dest)+'-reference.wav',b,sr,subtype='FLOAT')
    Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main()
