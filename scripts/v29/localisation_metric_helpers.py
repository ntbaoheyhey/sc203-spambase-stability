"""Frozen localisation definitions; every numerical call is Kaggle-only."""
import hashlib
import json
from pathlib import Path

N=1320960
SR=44100
VERSIONS=('C','X','Cv','V','S')
CONTRASTS={'A':('Cv','C'),'B':('S','Cv'),'I':('X','C'),'J':('V','X')}
REGIONS={'whole':(0,N),'head':(0,10*SR),'tail':(20*SR,N)}


def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def mounted(pattern,digest):
    paths=[p for p in Path('/kaggle/input').rglob(pattern) if sha(p)==digest]
    assert len(paths)==1,(pattern,len(paths))
    return paths[0]


def distance(a,b):
    import numpy as np
    a,b=a.astype(np.float64),b.astype(np.float64)
    ea,eb=np.mean(a*a),np.mean(b*b)
    if ea<1e-10 and eb<1e-10:return None
    return float(np.sqrt(np.mean((a-b)**2)/(.5*(ea+eb)+1e-12)))


def read(root,pin,field='path'):
    import numpy as np
    import soundfile as sf
    p=root/pin[field];assert sha(p)==pin['sha256']
    wave,sr=sf.read(p,dtype='float64',always_2d=True)
    assert sr==SR and wave.shape[1]==2 and len(wave)>=N and np.isfinite(wave).all()
    return wave[:N]


def aligned_versions(waves):
    from align import estimate_lag
    from k4_contract import common_limits
    lags={k:estimate_lag(waves[k],waves['C'],4410,'xcorr',SR)['lag_samples'] for k in VERSIONS}
    limits=common_limits(list(lags.values()),N)
    return lags,limits


def crop_versions(waves,lags,limits,region):
    left,right=REGIONS[region]
    if limits is None:return None,dict(reason='undefined_global_lag')
    left=max(left,limits[0]);right=min(right,limits[1])
    assert right>left
    return {k:wave[left+lags[k]:right+lags[k]] for k,wave in waves.items()},dict(
        reference_start=left,reference_stop=right,frames=right-left,lags=lags,gain_fit=False)


def sisdr(a,b):
    import numpy as np
    if float(np.sqrt(np.mean(b*b)))<1e-5:return dict(value=None,status='NA_REFERENCE_RMS_BELOW_1E5')
    x=a-a.mean(axis=0);y=b-b.mean(axis=0)
    den=float(np.sum(y*y))
    if den==0:return dict(value=None,status='NA_CONSTANT_REFERENCE')
    target=y*(float(np.sum(x*y))/(den+1e-12))
    power=float(np.sum(target*target));error=float(np.sum((x-target)**2))
    if not np.any(x):return dict(value=None,status='NEGATIVE_INFINITY_ZERO_CANDIDATE')
    if np.array_equal(a,b):return dict(value=100.,status='POSITIVE_INFINITY_IDENTITY_REPRESENTATION_CAP')
    value=float(10*np.log10((power+1e-12)/(error+1e-12)))
    return dict(value=value,status='FINITE',epsilon=1e-12)


def write_json(p,r):
    Path(p).write_text(json.dumps(r,indent=2,allow_nan=False)+'\n')
