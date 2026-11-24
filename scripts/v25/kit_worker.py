"""Kaggle acceptance fixture, never a human listening response."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import zipfile


def main(spec):
    assert Path('/kaggle/input').exists()
    started=time.perf_counter();out=Path('kit-tests');out.mkdir()
    with (out/'unit-tests.log').open('w') as stream:
        done=subprocess.run([sys.executable,'-m','unittest','test_kit','-v'],stdout=stream,stderr=stream)
    print((out/'unit-tests.log').read_text(),flush=True)
    if done.returncode:raise RuntimeError('Kit unit tests failed')
    import numpy as np
    import soundfile as sf
    from kit import build
    sr=44100;t=np.arange(sr*3)/sr
    c=np.column_stack([.13*np.sin(2*np.pi*440*t),.12*np.sin(2*np.pi*550*t)])
    x=c.copy();x[44100:44130]+=.4
    v=c+.01*np.column_stack([np.sin(2*np.pi*880*t),np.sin(2*np.pi*1100*t)])
    inputs=out/'inputs';inputs.mkdir()
    paths={}
    for name,wave in [('C',c),('X',x),('S',v)]:
        path=inputs/(name+'.wav');sf.write(path,wave,sr,subtype='FLOAT');paths[name]=str(path)
    request=dict(kit_id='v25-synthetic-dryrun-r1',listener='DRY_RUN',dry_run=True,seed=20261115,items=[
        dict(id='synthetic-AB',mode='AB',versions=paths,pair=['C','S'],region=[0,3],degradation='Tín hiệu tổng hợp'),
        dict(id='synthetic-ABX',mode='ABX',versions=paths,pair=['C','S'],region=[0,3],degradation='Tín hiệu tổng hợp'),
        dict(id='synthetic-MUSHRA',mode='MUSHRA-lite',versions=paths,reference='C',anchor='X',region=[0,3],degradation='Tín hiệu tổng hợp')])
    (out/'spec.json').write_text(json.dumps(request,indent=2)+'\n')
    subprocess.run([sys.executable,'kit.py',str(out/'spec.json'),'--output',str(out/'public'),
                    '--key',str(out/'private-key.json')],check=True)
    archive=out/'dryrun-kit.zip'
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for path in (out/'public').rglob('*'):
            if path.is_file():z.write(path,path.relative_to(out/'public'))
    assert 'private-key.json' not in zipfile.ZipFile(archive).namelist()
    result=dict(status='COMPLETE_KIT_PYTHON_TESTS_BROWSER_PENDING',unit_tests=2,synthetic_items=3,
        archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=hashlib.sha256(archive.read_bytes()).hexdigest()),
        browser_verified=False,listener_responses=0,dry_run=True,wall_s=time.perf_counter()-started,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
