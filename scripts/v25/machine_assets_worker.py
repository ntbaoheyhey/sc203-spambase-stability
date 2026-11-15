"""Stage pinned machine ears and build wheels on Kaggle CPU; no inference."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time
import requests


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def fetch(url,path,pin):
    path.parent.mkdir(parents=True,exist_ok=True)
    for attempt in range(5):
        try:
            h=hashlib.sha256();git=hashlib.sha1(('blob '+str(pin['bytes'])+'\0').encode());size=0
            with requests.get(url,stream=True,timeout=(30,120)) as response:
                response.raise_for_status()
                with path.open('wb') as f:
                    for block in response.iter_content(1024*1024):
                        size+=len(block);assert size<=pin['bytes'];f.write(block);h.update(block);git.update(block)
            assert size==pin['bytes']
            if pin.get('sha256'):assert h.hexdigest()==pin['sha256']
            else:assert git.hexdigest()==pin['git_blob_sha1']
            return dict(bytes=size,sha256=h.hexdigest())
        except requests.RequestException as error:
            status=getattr(getattr(error,'response',None),'status_code',None)
            if status is not None and status not in [408,429,500,502,503,504]:raise RuntimeError('Nonretryable HTTP '+str(status)) from None
            if attempt==4:raise RuntimeError('Transport exhausted for '+path.name) from None
            print('ASSET_RETRY',path.name,attempt+1,status,flush=True);time.sleep(min(160,10*2**attempt))


def main(spec):
    assert Path('/kaggle/input').exists()
    start=time.perf_counter();out=Path('machine-assets');out.mkdir()
    sources=out/'sources';sources.mkdir();wheels=out/'wheels';wheels.mkdir();records=[]
    env=dict(os.environ,PIP_NO_INDEX='1',PIP_DISABLE_PIP_VERSION_CHECK='1')
    for pin in spec['packages']:
        path=sources/pin['filename'];fetch(pin['url'],path,pin)
        if path.suffix=='.whl':shutil.copyfile(path,wheels/path.name)
        else:
            with (out/(pin['package']+'-build.log')).open('w') as log:
                subprocess.run([sys.executable,'-m','pip','wheel','--no-deps','--no-build-isolation','--no-index','--wheel-dir',str(wheels),str(path)],env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        print('ML_WHEEL_BUILT',pin['package'],flush=True)
    wheel_pins=[dict(filename=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(wheels.glob('*.whl'))]
    assert len(wheel_pins)==len(spec['packages'])
    (wheels/'wheel-lock.json').write_text(json.dumps(wheel_pins,indent=2)+'\n')
    archive=out/'machine-wheels.bin'
    with tarfile.open(archive,'w') as tar:
        for path in sorted(wheels.iterdir()):tar.add(path,arcname=path.name)
    for model in spec['models']:
        for pin in model['files']:
            path=out/'models'/model['role']/pin['path']
            checked=fetch('https://huggingface.co/'+model['repo']+'/resolve/'+model['revision']+'/'+pin['path'],path,pin)
            record=dict(role=model['role'],repo=model['repo'],revision=model['revision'],path=str(path.relative_to(out)),**checked)
            records.append(record)
            with (out/'per_asset.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
            print('ML_MODEL_STAGED',model['role'],pin['path'],checked['bytes'],flush=True)
    result=dict(status='COMPLETE_MACHINE_EAR_ASSETS',files=records,wheels=wheel_pins,
        wheel_archive_sha256=sha(archive),wheel_archive_bytes=archive.stat().st_size,
        model_manifest_sha256=spec['model_manifest_sha256'],wheel_sources_sha256=spec['wheel_sources_sha256'],
        wall_s=time.perf_counter()-start,gpu_h=0,model_calls=0,metric_calls=0,network_installs=0,training_steps=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('COMPLETE_MACHINE_EAR_ASSETS',len(records),len(wheel_pins),flush=True)
