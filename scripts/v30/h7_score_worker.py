"""Zimtohrli secondary measurements on existing, hash-pinned TRAIN outputs."""
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import subprocess
import sys
import sysconfig
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, value):
    Path(path).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')


def main(spec):
    assert Path('/kaggle/input').is_dir(), 'Kaggle execution only'
    for name,digest in spec['source_hashes'].items(): assert sha(name)==digest
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    import soundfile as sf
    from scipy.signal import resample_poly
    versions={name:md.version(name) for name in ['numpy','scipy','soundfile']}
    assert versions=={'numpy':'2.1.3','scipy':'1.16.3','soundfile':'0.14.0'}
    envs=[p for p in Path('/kaggle/input').rglob('h7-environment/result.json') if sha(p)==spec['environment']['sha256']]
    assert len(envs)==1; envpath=envs[0]; environment=json.loads(envpath.read_text())
    assert environment['status']=='COMPLETE_H7_ENVIRONMENT'
    assert environment['prereg_sha256']==spec['prereg_sha256']
    assert environment['source_pin_sha256']==spec['source_pin_sha256']
    assert environment['packages']==versions and environment['soabi']==sysconfig.get_config_var('SOABI')
    wheel=envpath.parent/environment['wheel']['path']; assert sha(wheel)==environment['wheel']['sha256']
    out=Path('h7-score');out.mkdir()
    target=Path('/kaggle/temp/h7-module');target.mkdir(parents=True)
    with (out/'install.log').open('w') as log:
        subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--target',str(target),str(wheel)],
            stdout=log,stderr=subprocess.STDOUT,check=True,timeout=120)
    sys.path.insert(0,str(target))
    import pyohrli
    assert environment['settings']==dict(sample_rate=48000,full_scale_sine_db=78.3,nsim_step_window=8,nsim_channel_window=5)
    # Constructor defaults are pinned and verified by the environment receipt.
    # Upstream Python property setters are not implemented in this C++ binding.
    metric=pyohrli.Pyohrli()
    assert metric.sample_rate==48000
    started=time.perf_counter();rows=[];missing=[];calls=0
    assert [r['source_id'] for r in spec['entries']]==spec['source_ids'] and len(spec['source_ids'])==16
    regions={'whole':(0,1320960),'tail':(882000,1320960)}
    for entry in spec['entries']:
        assert entry['official_split']=='train' and set(entry['arms'])=={'C','S_off','S_on','P5'}
        audio={};input_pins={}
        for arm,pin in entry['arms'].items():
            assert pin['source_id']==entry['source_id']
            hits=[p for p in Path('/kaggle/input').rglob(pin['path']) if sha(p)==pin['sha256']]
            assert len(hits)==1
            value,sr=sf.read(hits[0],dtype='float64',always_2d=True)
            assert sr==44100 and value.shape==(pin['frames'],2) and pin['frames']>=1320960
            assert np.isfinite(value).all()
            audio[arm]=value[:1320960];input_pins[arm]=dict(pin,verified=True)
        scores={};amplitude={}
        for region,(start,end) in regions.items():
            converted={arm:resample_poly(value[start:end],160,147,axis=0,
                window=('kaiser',5.0),padtype='constant',cval=0).astype(np.float32) for arm,value in audio.items()}
            assert len({v.shape for v in converted.values()})==1
            amplitude[region]={a:dict(max_abs=float(np.abs(v).max()),outside_unit=int(np.count_nonzero(np.abs(v)>1)))
                for a,v in converted.items()}
            scores[region]={}
            for arm in ['S_off','S_on','P5']:
                distances=[];error=None
                try:
                    for channel in range(2):
                        calls+=1
                        d=float(metric.distance(converted['C'][:,channel],converted[arm][:,channel]))
                        if not np.isfinite(d): raise ValueError('Nonfinite Zimtohrli distance')
                        distances.append(d)
                    combined=float(np.sqrt(np.mean(np.square(distances))))
                except Exception as exc:
                    error=dict(type=type(exc).__name__,detail=str(exc)[:400]);combined=None
                    missing.append(dict(source_id=entry['source_id'],region=region,arm=arm,error=error))
                scores[region][arm]=dict(channel_distances=distances,distance=combined,error=error)
        row=dict(source_id=entry['source_id'],item_id=entry['item_id'],group=entry['group'],
            vocal_class=entry['domain'],input_pins=input_pins,scores=scores,resampled_amplitude=amplitude)
        rows.append(row);save(out/(entry['source_id']+'.json'),row)
        print('H7_SOURCE_COMPLETE',entry['source_id'],len(rows),flush=True)
    save(out/'result.json',dict(status='COMPLETE_H7_SCORE',study='H7',source_ids=spec['source_ids'],n_sources=16,
        source_hashes=spec['source_hashes'],cohort_sha256=spec['cohort_sha256'],prereg_sha256=spec['prereg_sha256'],
        source_pin_sha256=spec['source_pin_sha256'],environment=spec['environment'],packages=versions,
        source_commit=environment['source_commit'],regions=regions,settings=environment['settings'],
        rows=rows,missing=missing,coverage_complete=not missing,metric_calls=calls,
        model_calls=0,new_inference_calls=0,bootstrap_calls=0,official_split='train',test_accessed=False,
        internal_dtw=True,internal_energy_matching=True,external_alignment=False,external_normalization=False,
        stereo_aggregation='RMS channel distances',predicted_mos=False,wall_s=time.perf_counter()-started))
