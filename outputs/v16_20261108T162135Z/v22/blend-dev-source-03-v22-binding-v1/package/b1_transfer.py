"""The pre-registered B1 transforms, without inference, scoring or selection.

Inputs are common-support float waveforms (frames, 2). No automatic alignment,
normalization, clipping or phase correction is performed here. Callers must
verify the real-data gates before rendering any experimental branch.
"""
from dataclasses import dataclass, asdict
import numpy as np
import librosa


@dataclass(frozen=True)
class LockedB1:
    n_fft: int = 2048
    hop_length: int = 512
    win_length: int = 2048
    window: str = 'hann'
    center: bool = True
    pad_mode: str = 'constant'
    eps_relative: float = 1e-8
    ratio_min: float = 1/30
    ratio_max: float = 30.
    sample_rate: int = 44100


LOCK = LockedB1()


def ensure_realdata_gates(step0, parity):
    """Fail closed. A diagnostic_complete result is never an authorization."""
    reasons=[]
    if step0.get('status')!='PASS' or step0.get('ready_for_B1') is not True:
        reasons.append('Step0 not explicitly PASS and ready_for_B1')
    expected=step0.get('expected',0)
    if expected<=0 or step0.get('completed')!=expected:
        reasons.append('Step0 cohort incomplete')
    flags=step0.get('lag_flagged_files')
    if not isinstance(flags,int) or flags>int(expected*.01):
        reasons.append('alignment exceeds locked one-percent limit')
    if step0.get('stochasticity_status')!='PASS':
        reasons.append('encoding-path check missing')
    if parity.get('status')!='PASS' or parity.get('samples',0)<50:
        reasons.append('baseline parity not PASS on at least50 samples')
    if parity.get('failed_checks',1)!=0 or parity.get('relative_tolerance')!=1e-6:
        reasons.append('parity failures or tolerance mismatch')
    if reasons:
        raise RuntimeError('B1_REALDATA_GATE_CLOSED: '+'; '.join(reasons))


def validate(x,v,s,sr):
    if sr!=LOCK.sample_rate:
        raise ValueError('Native sample rate must be44100Hz')
    waves=[np.asarray(a,dtype=np.float64) for a in [x,v,s]]
    if any(a.ndim!=2 or a.shape[1]!=2 for a in waves):
        raise ValueError('Stereo arrays must be (frames,2)')
    if any(a.shape!=waves[0].shape for a in waves) or len(waves[0])<LOCK.n_fft:
        raise ValueError('Equal common support of at least2048frames required')
    if not all(np.isfinite(a).all() for a in waves):
        raise ValueError('Non-finite audio')
    return waves


def transfer(x,v,s,variant,sr=44100):
    if variant not in ['B1-0','B1-C']:
        raise ValueError('Only pre-registered B1-0 and B1-C are implemented')
    x,v,s=validate(x,v,s,sr)
    y=np.empty_like(x); diagnostics=[]
    stft_args=dict(n_fft=LOCK.n_fft,hop_length=LOCK.hop_length,
        win_length=LOCK.win_length,window=LOCK.window,center=LOCK.center,
        pad_mode=LOCK.pad_mode)
    for channel in range(2):
        xx,vv,ss=[librosa.stft(a[:,channel],**stft_args) for a in [x,v,s]]
        magv=np.abs(vv); mags=np.abs(ss)
        peak=float(magv.max()); eps=max(LOCK.eps_relative*peak,np.finfo(np.float64).tiny)
        with np.errstate(over='ignore'):
            raw_ratio=mags/np.maximum(magv,eps)
        ratio=np.clip(raw_ratio,LOCK.ratio_min,LOCK.ratio_max)
        if variant=='B1-0':
            target=xx*ratio
        else:
            target=xx*ratio*np.exp(1j*(np.angle(ss)-np.angle(vv)))
        y[:,channel]=librosa.istft(target,hop_length=LOCK.hop_length,
            win_length=LOCK.win_length,window=LOCK.window,
            center=LOCK.center,length=len(x))
        diagnostics.append(dict(channel=['left','right'][channel],eps=eps,
            maximum_vae_stft_magnitude=peak,zero_vae_channel=peak==0,
            fraction_denominator_floored=float(np.mean(magv<eps)),
            fraction_ratio_low_clamped=float(np.mean(raw_ratio<LOCK.ratio_min)),
            fraction_ratio_high_clamped=float(np.mean(raw_ratio>LOCK.ratio_max))))
    if not np.isfinite(y).all():
        raise FloatingPointError('Non-finite B1 output')
    return y,dict(variant=variant,config=asdict(LOCK),channels=diagnostics,
        frames=len(y),out_of_range_fraction=float(np.mean(np.abs(y)>1)),
        peak_float=float(np.abs(y).max()),clipped=False,aligned=False)


def comparators(x,v,s,sr=44100):
    """Fixed waveform controls. No test-dependent choice is made."""
    x,v,s=validate(x,v,s,sr)
    return {'blend_0p5':.5*x+.5*s,'blend_alpha_0p1':.9*s+.1*x,
        'vrg_residual_0p25':s+.25*(x-v),'vrg_residual_1':s+(x-v)}
