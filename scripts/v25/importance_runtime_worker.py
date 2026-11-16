"""Build and hash-lock an isolated importance-only runtime on Kaggle CPU."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import time
from types import SimpleNamespace
import urllib.request
import urllib.error


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    from packaging.utils import parse_wheel_filename
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('importance-runtime');out.mkdir()
    wheels=out/'wheels';wheels.mkdir()
    # A previous session had temporary DNS failure despite internet=true.
    # Keep transport retries separate from package/version compatibility.
    for attempt in range(3):
        try:
            with urllib.request.urlopen('https://pypi.org/pypi/optuna/4.5.0/json',timeout=30) as response:
                assert json.load(response)['info']['version']=='4.5.0'
            break
        except (urllib.error.URLError,TimeoutError):
            if attempt==2:raise
            time.sleep(20*(attempt+1))
    with (out/'download.log').open('w') as log:
        subprocess.run([sys.executable,'-m','pip','download','--only-binary=:all:','--disable-pip-version-check',
                        '--timeout','30','--retries','3','--dest',str(wheels),*spec['requirements']],stdout=log,stderr=log,check=True,timeout=600)
    pins=[]
    for path in sorted(wheels.glob('*.whl')):
        name,version,_,_=parse_wheel_filename(path.name)
        with urllib.request.urlopen(f'https://pypi.org/pypi/{name}/{version}/json',timeout=60) as response:
            metadata=json.load(response)
        source=next(row for row in metadata['urls'] if row['filename']==path.name)
        assert path.stat().st_size==source['size'] and sha(path)==source['digests']['sha256']
        pins.append(dict(package=str(name),version=str(version),filename=path.name,bytes=path.stat().st_size,sha256=sha(path)))
    assert pins and sum(p['bytes'] for p in pins)<200_000_000
    runtime=out/'runtime'
    with (out/'install.log').open('w') as log:
        subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--target',str(runtime),
                        *map(str,sorted(wheels.glob('*.whl')))],stdout=log,stderr=log,check=True,timeout=300)
    probe="import json,sys,numpy,scipy,sklearn,optuna,joblib,threadpoolctl; print(json.dumps(dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__,optuna=optuna.__version__,joblib=joblib.__version__,threadpoolctl=threadpoolctl.__version__)))"
    environment=dict(os.environ,PYTHONPATH=str(runtime.resolve()))
    observed=json.loads(subprocess.check_output([sys.executable,'-c',probe],env=environment,text=True,timeout=120))
    assert all(observed[k]==v for k,v in spec['versions'].items())
    archive=out/'importance-wheels.bin'
    with tarfile.open(archive,'w') as tar:
        for path in sorted(wheels.glob('*.whl')):
            tar.add(path,arcname=path.name)
    cfg=SimpleNamespace(mode='A_IMPORTANCE_RUNTIME',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
                        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,vae_mode='none',
                        prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id='importance-runtime',official_split='synthetic'),time.monotonic()-start,
               dict(operation='importance_runtime_package_and_import_probe',versions=observed,audio_calls=0,model_calls=0,quality_numbers_read=0))
    with (out/'RUN_REGISTRY.csv').open() as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/importance-runtime/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_IMPORTANCE_RUNTIME',versions=observed,wheels=pins,archive_sha256=sha(archive),
                archive_bytes=archive.stat().st_size,wall_s=time.monotonic()-start,gpu_h=0,
                evaluator_changed=False,quality_numbers_read=0,model_calls=0,audio_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='wheels'}),flush=True)
