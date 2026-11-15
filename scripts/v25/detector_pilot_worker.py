"""Synthetic E9/E10 fixtures on Kaggle; no music/human validation claim."""
import csv
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import time
import uuid


def main(spec):
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();out=Path('t5-seam');out.mkdir()
    for name,digest in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest
    import numpy as np
    from scipy import signal
    from detectors import drift_features
    fixture=np.random.default_rng(20261115).normal(0,.05,(8000*6,2))
    fixture=signal.sosfilt(signal.butter(4,1500,fs=8000,output='sos'),fixture,axis=0)
    diagnostic=drift_features(signal.resample_poly(fixture,1001,1000,axis=0),fixture,8000)
    (out/'drift-diagnostic.json').write_text(json.dumps(diagnostic,indent=2)+'\n')
    with (out/'unit-tests.log').open('w') as log:
        done=subprocess.run([sys.executable,'-m','unittest','test_detectors','-v'],stdout=log,stderr=log)
    print((out/'unit-tests.log').read_text(),flush=True)
    if done.returncode:
        (out/'result.json').write_text(json.dumps(dict(status='ERROR_DETECTOR_UNIT_TESTS',
            wall_s=time.perf_counter()-started,gpu_h=0))+'\n')
        raise RuntimeError('Detector unit fixture failed')
    import soundfile as sf
    from runlog import FIELDS
    rng=np.random.default_rng(20261115);sr=44100
    x=rng.normal(0,.05,(sr*3,2));y=x.copy();y[2040:]+=.5*x[:-2040]
    sf.write(out/'reference.wav',x,sr,subtype='FLOAT')
    sf.write(out/'echo.wav',y,sr,subtype='FLOAT')
    tick=time.perf_counter()
    subprocess.run([sys.executable,'detectors.py',str(out/'echo.wav'),str(out/'reference.wav'),
        '--output',str(out/'cli.json')],check=True)
    elapsed=time.perf_counter()-tick
    measured=json.loads((out/'cli.json').read_text())
    assert measured['E9']['valid_windows']==3
    assert all(abs(r['peak_delay_samples']-2040)<=1 for r in measured['E9']['windows'])
    assert measured['E9']['summary']['target_excess']>.1
    row={k:'' for k in FIELDS}
    row.update(run_id=uuid.uuid4().hex,date_utc=datetime.now(timezone.utc).isoformat(),
        job=spec['job'],account=spec['account'],code_commit=spec['code_commit'],
        engine_mode='DETECTOR_PILOT_CPU',split='synthetic',n_items=1,
        item_list_sha256=hashlib.sha256(b'synthetic-delay-2040\n').hexdigest(),seed=20261115,
        other_params_json=json.dumps(dict(operation='detector_scoring',codes=['E9','E10'],
            sr=sr,delay_samples=2040,alpha=.5,unit_tests=7,music_sources=0)),
        outputs_ref=spec['kernel_ref']+'/t5-seam',metrics_ref=spec['kernel_ref']+'/t5-seam/cli.json',
        wall_s=elapsed,s_per_item=elapsed,gpu_h=0,backfilled=0)
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerow(row)
    result=dict(status='COMPLETE_DETECTOR_SEAM_UNIT_PILOT',unit_tests=7,drift_summary=diagnostic['summary'],
        cli_echo_delay_samples=[r['peak_delay_samples'] for r in measured['E9']['windows']],
        cli_echo_target_excess=measured['E9']['summary']['target_excess'],
        source_hashes=spec['source_hashes'],packages={n:importlib.metadata.version(n)
            for n in ['numpy','scipy','soundfile']},
        real_music_sources=0,real_Cv_sources=0,human_labels=0,
        music_auc_validated=False,wall_s=time.perf_counter()-started,gpu_h=0,
        method_runs=0,training_steps=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main(json.loads(Path('spec.json').read_text()))
