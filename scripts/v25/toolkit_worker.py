"""Numerical and CLI acceptance on Kaggle; no model inference or dataset selection."""
import json
from pathlib import Path
import subprocess
import sys
import time


def main(spec):
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();out=Path('toolkit-tests');out.mkdir(exist_ok=False)
    tests=['test_engine','test_stems','test_trace','test_align','test_segments']
    with (out/'unit-tests.log').open('w') as log:
        done=subprocess.run([sys.executable,'-m','unittest',*tests,'-v'],stdout=log,stderr=log)
    if done.returncode:
        print((out/'unit-tests.log').read_text(),flush=True)
        raise RuntimeError('Synthetic acceptance failed; inspect unit-tests.log')
    import numpy as np
    import soundfile as sf
    from align import estimate_lag
    from metric_runtime import Metrics
    from segments import analyze
    from stems import sha
    for seconds in [30,70]:
        subprocess.run([sys.executable,'trace.py','structure','--seconds',str(seconds),
            '--output',str(out/f'trace{seconds}.json')],check=True)
    rng=np.random.default_rng(20261115);x=rng.normal(0,.05,(44100*3,2))
    sf.write(out/'reference.wav',x,44100,subtype='FLOAT')
    sf.write(out/'delayed.wav',np.pad(x,((2040,0),(0,0))),44100,subtype='FLOAT')
    subprocess.run([sys.executable,'align.py',str(out/'delayed.wav'),str(out/'reference.wav'),
        '--output',str(out/'lag.json'),'--gain-match'],check=True)
    engine=Metrics(spec['metrics'],learned=False)
    result=analyze(x,x,44100,pinned_scalar=engine.ns['scalar'],include_bands=False)
    assert all(abs(r['mel_ssim']-1)<1e-12 for r in result['rows'])
    (out/'identical-segments.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    lags=[]
    for lag in [0,1,2040,4410]:
        y=np.pad(x,((lag,0),(0,0)))
        lags.append(dict(injected=lag,**{m:estimate_lag(y,x,5000,m)['lag_samples']
            for m in ['xcorr','gcc_phat']}))
    result=dict(status='COMPLETE_SYNTHETIC_TOOL_TESTS',unit_test_modules=tests,
        lags=lags,identical_mel_ssim=1.,metric_binding=engine.binding,
        real_model_tracer_test=False,window_visqol_test=False,
        wall_s=time.perf_counter()-started,gpu_h=0,training_steps=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
