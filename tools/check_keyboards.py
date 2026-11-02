"""Diagnostic measurements only. No modification, normalization or filtering of stems."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.signal import welch

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from msr_lab.common import STEMS,load_audio,write_json

def rms(x):return float(np.sqrt(np.mean(x.astype('float64')**2)))
def relation(x,y):
    a=x.astype('float64').ravel();b=y.astype('float64').ravel()
    corr=float(np.corrcoef(a,b)[0,1]) if np.std(a)>0 and np.std(b)>0 else None
    relative_error=float(np.linalg.norm(a-b)/max(np.linalg.norm(a),1e-12))
    return dict(correlation=corr,relative_l2_error_no_gain_fit=relative_error)

stems={s:load_audio(root/'demo/stems'/f'{s}.wav') for s in STEMS}
mix=load_audio(root/'demo/input.wav');key=stems['keyboards']
records={}
for s,x in stems.items():
    f,p=welch(x,fs=44100,nperseg=2048,axis=-1);p=p.mean(axis=0)
    records[s]=dict(frames=x.shape[-1],channels=x.shape[0],finite=bool(np.isfinite(x).all()),rms=rms(x),rms_dbfs=20*np.log10(max(rms(x),1e-12)),peak=float(abs(x).max()),
        high_band_power_fraction_8khz=float(p[f>=8000].sum()/max(p.sum(),1e-30)),
        broadband_psd_flatness=float(np.exp(np.log(np.maximum(p,1e-30)).mean())/max(p.mean(),1e-30)))
others=sum(x for s,x in stems.items() if s!='keyboards')
result=dict(audio_measurements=records,
    keyboards_vs_other_stems={s:relation(key,x) for s,x in stems.items() if s!='keyboards'},
    keyboards_vs_mixture_minus_other_seven=relation(key,mix-others),
    keyboards_rms_relative_to_mix_db=20*np.log10(max(rms(key),1e-12)/rms(mix)),
    caveat='Correlations and spectral descriptors are diagnostic, not proof of an instrument identity, subjective noise, or a correct clean stem. No keyboards reference is available for this demo clip.')
replay=root/'results/keyboards_recheck/keyboards.wav'
if replay.exists():
    repeat=load_audio(replay);result['replay_comparison']=dict(**relation(key,repeat),max_abs_difference=float(np.max(np.abs(key-repeat))),sample_exact=bool(np.array_equal(key,repeat)),
         original_sha256=hashlib.file_digest((root/'demo/stems/keyboards.wav').open('rb'),'sha256').hexdigest(),
         replay_sha256=hashlib.file_digest(replay.open('rb'),'sha256').hexdigest())
write_json(root/'results/review/keyboards_diagnostics_rerun.json',result)
print(json.dumps(result,indent=2))
