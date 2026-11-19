"""Preregistered librosa0.10.2 features in an isolated Kaggle subprocess."""
import json
from pathlib import Path
import sys


def main(request_path,output_path):
    assert Path('/kaggle/input').exists()
    import importlib.metadata as md
    import librosa
    import numpy as np
    import soundfile as sf
    assert md.version('librosa')=='0.10.2'
    request=json.loads(Path(request_path).read_text());features={};cache={}
    for name,pin in request['waves'].items():
        key=pin['sha256']
        if key in cache:features[name]=cache[key];continue
        import hashlib
        p=Path(pin['path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==key
        wave,sr=sf.read(p,dtype='float64',always_2d=True);assert sr==44100
        mono=librosa.resample(wave.mean(axis=1),orig_sr=44100,target_sr=22050)
        f0,flag,prob=librosa.pyin(mono,fmin=65,fmax=2093,sr=22050,frame_length=2048,hop_length=256,center=False)
        flat=librosa.feature.spectral_flatness(y=mono,n_fft=2048,hop_length=256,win_length=2048,
            window='hann',center=False,power=2.,amin=1e-10)[0]
        assert len(f0)==len(flag)==len(prob)==len(flat)
        valid=flag & (prob>=.8) & np.isfinite(f0)
        value=(f0,valid,flat);features[name]=value;cache[key]=value
    rows=[]
    for contrast,(candidate,reference) in request['contrasts'].items():
        fa,va,sa=features[candidate];fb,vb,sb=features[reference]
        assert len(fa)==len(fb);joint=va&vb;n=int(joint.sum())
        rows.append(dict(contrast=contrast,jointly_voiced_frames=n,total_frames=len(joint),
            candidate_voiced_frames=int(va.sum()),reference_voiced_frames=int(vb.sum()),
            voiced_disagreement=float(np.mean(va!=vb)),
            pitch_median_absolute_cents=float(np.median(1200*np.abs(np.log2(fa[joint]/fb[joint])))) if n>=100 else None,
            pitch_status='FINITE' if n>=100 else 'NA_FEWER_THAN_100_JOINT_FRAMES',
            flatness_mean_absolute_difference=float(np.mean(np.abs(sa[joint]-sb[joint]))) if n else None,
            flatness_status='FINITE' if n else 'NA_NO_JOINTLY_VOICED_FRAMES'))
    Path(output_path).write_text(json.dumps(dict(librosa_version=md.version('librosa'),rows=rows),indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main(*sys.argv[1:])
