"""Load only unchanged upstream metric functions; never execute its file loop."""
import ast
from pathlib import Path
import numpy as np
import librosa
import soundfile as sf
from scipy.spatial.distance import cosine, euclidean
from scipy.signal import stft
from skimage.metrics import structural_similarity as ssim


def functions(filename):
    source=Path(filename).read_text()
    nodes=[x for x in ast.parse(source).body if isinstance(x,ast.FunctionDef)]
    namespace=dict(np=np,librosa=librosa,sf=sf,cosine=cosine,euclidean=euclidean,
                   stft=stft,ssim=ssim,SR=44100,sr=44100,fs=44100)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(filename),'exec'),namespace)
    return namespace


CONTROL=functions('vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py')
MEL=functions('vendor/sonicmaster/evaluation/extract_kl_ssim_mass.py')


def logmel(wave):
    mono=np.asarray(wave,dtype=np.float32).mean(1)
    return librosa.power_to_db(librosa.feature.melspectrogram(
        y=mono,sr=44100,n_fft=2048,hop_length=512,n_mels=128),ref=np.max)


def attributes(wave, clean, specifics):
    values=CONTROL['evaluate_sample'](clean.mean(1),wave.mean(1),wave.mean(1),
                                     specifics,clean,wave,wave)
    result={}
    for attr,record in values.items():
        key=('cosine_abs_error_after' if attr in ['mic','xband'] else
             'msd_abs_error_after' if attr in ['small','big','mix','real'] else 'abs_error_after')
        result[attr]=float(record[key])*(1000 if attr=='clip' else 1)
    return result


def scalar(wave,clean,specifics):
    a,b=logmel(wave),logmel(clean)
    return dict(ssim=float(MEL['compute_ssim'](a,b)),
                kl_x1000=float(MEL['compute_kl'](a,b)*1000),
                **attributes(wave,clean,specifics))
