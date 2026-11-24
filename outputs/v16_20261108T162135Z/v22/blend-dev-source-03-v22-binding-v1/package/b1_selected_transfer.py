"""Exact WS5 arithmetic for applying a committed choice to test, never fitting."""
from dataclasses import asdict
import numpy as np
import librosa
from b1_transfer import LOCK, validate
from b1_selection_transform import SelectionConfig, smooth_ratio
from b1_selection_finalization import selected_branch


def _arithmetic(x, v, s, config, branch):
    """Pure numerical kernel; the public entry requires OfficialFreeze."""
    config.validate()
    if branch not in ('S','B1-0','B1-C'):
        raise ValueError('Unknown resolved frozen branch')
    x,v,s = validate(x,v,s,44100)
    if config.alpha == 0 or branch == 'S':
        return s.copy()
    args = dict(n_fft=LOCK.n_fft, hop_length=LOCK.hop_length, win_length=LOCK.win_length,
        window=LOCK.window, center=LOCK.center, pad_mode=LOCK.pad_mode)
    y = np.empty_like(x)
    for c in range(2):
        xx,vv,ss = [librosa.stft(a[:,c], **args) for a in (x,v,s)]
        ratio,_ = smooth_ratio(np.abs(vv),np.abs(ss),config)
        target = xx*ratio
        if branch == 'B1-C':
            target = target*np.exp(1j*(np.angle(ss)-np.angle(vv)))
        transferred = librosa.istft(target,hop_length=LOCK.hop_length,win_length=LOCK.win_length,
            window=LOCK.window,center=LOCK.center,length=len(x))
        y[:,c] = config.alpha*transferred+(1-config.alpha)*s[:,c]
    if not np.isfinite(y).all():
        raise FloatingPointError('Nonfinite frozen transfer')
    return y


def apply_frozen(freeze, row, x, v, s):
    from b1_official_freeze import OfficialFreeze
    if not isinstance(freeze,OfficialFreeze):
        raise TypeError('A verified committed official freeze is required')
    freeze.verify()
    if row != next((r for r in freeze.rows if r['sample_id']==row.get('sample_id')),None):
        raise ValueError('Original official test identity required')
    config = SelectionConfig(**freeze.value['config'])
    branch = selected_branch(config,freeze.value['routes'],row['attributes'])
    wave = _arithmetic(x,v,s,config,branch)
    return wave,dict(config=asdict(config),resolved_branch=branch,freeze=freeze.pin,
        out_of_range_fraction=float(np.mean(abs(wave)>1)),peak_float=float(abs(wave).max()),
        route_inputs='deterministic target attribute labels only',test_fit=False)
