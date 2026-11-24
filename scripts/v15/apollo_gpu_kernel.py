"""Private WS4 inference template. Metrics stay on the locked local CPU path."""
import base64
import datetime as dt
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import types
import zipfile

BUNDLE = '__BUNDLE__'
BUNDLE_SHA = '__BUNDLE_SHA__'
START = time.monotonic()
WORK = Path.cwd()
DEST = WORK/'sc203-v15-apollo-t4'
TEMP = WORK.parent/'temp/sc203-v15-apollo'
HARD_SECONDS = 2700


def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(value,f,ensure_ascii=False,allow_nan=False,indent=2)
def safe(message):
    message = str(message)
    for path in [WORK.parent/'input',TEMP,WORK,Path.home()]:message=message.replace(str(path),'<RUNTIME>')
    message = re.sub(r'https?://\S+\?\S+','<SIGNED_URL>',message)
    return re.sub(r'(?<![\w:/])/(?:[\w.\-]+/)+[\w./\-]*','<RUNTIME_PATH>',message)


def worker():
    import numpy as np
    import requests
    import soundfile as sf
    import torch
    assert torch.cuda.is_available()
    count = torch.cuda.device_count()
    names = [torch.cuda.get_device_name(i) for i in range(count)]
    assert 1 <= count <= 2 and all('T4' in name for name in names)
    torch.set_num_threads(2);torch.manual_seed(15007)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.backends.cudnn.benchmark=False
    payload = base64.b64decode(BUNDLE)
    assert hashlib.sha256(payload).hexdigest()==BUNDLE_SHA
    code = TEMP/'code';code.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        assert all((code/n).resolve().is_relative_to(code) for n in z.namelist())
        z.extractall(code)
    spec = json.loads((code/'spec.json').read_text())
    for name,digest in spec['code_hashes'].items():assert sha(code/name)==digest
    candidates = list((WORK.parent/'input').rglob('SC203_development.bin'))
    assert len(candidates)==1 and sha(candidates[0])==spec['input_archive_sha256']
    audio = TEMP/'input';audio.mkdir(exist_ok=True)
    with zipfile.ZipFile(candidates[0]) as z:
        for row in spec['rows']:
            name = row['archive_input']
            data = z.read(name)
            assert hashlib.sha256(data).hexdigest()==row['input_sha256']
            with (audio/(row['id']+'.flac')).open('xb') as f:f.write(data)
    put(DEST/'input-verified.json',{'utc':now(),'archive_sha256':sha(candidates[0]),'sources':64,
        'all_inputs_sha256_verified':True,'no_target_audio_extracted':True})
    try:import omegaconf
    except ImportError:
        # Public dependency only; no automatic retry on network failure.
        subprocess.run([sys.executable,'-m','pip','install','--retries','0','--timeout','30','omegaconf==2.3.0'],check=True)
    checkpoint = TEMP/'pytorch_model.bin'
    session=requests.Session()
    assert all(a.max_retries.total==0 for a in session.adapters.values())
    response=session.get(spec['checkpoint_url'],stream=True,timeout=(30,120))
    put(DEST/'checkpoint-http.json',{'utc':now(),'status':response.status_code,
        'redirect_statuses':[r.status_code for r in response.history],
        'url':spec['checkpoint_url'],'automatic_retries':0})
    response.raise_for_status()
    with checkpoint.open('xb') as f:
        for chunk in response.iter_content(8*1024*1024):f.write(chunk)
    assert sha(checkpoint)==spec['checkpoint_sha256']
    package=types.ModuleType('sc203_apollo');package.__path__=[str(code/'apollo')]
    sys.modules['sc203_apollo']=package
    for name in ['base_model','apollo']:
        source=code/'apollo'/(name+'.py')
        loader=importlib.util.spec_from_file_location('sc203_apollo.'+name,source)
        module=importlib.util.module_from_spec(loader);sys.modules[loader.name]=module;loader.loader.exec_module(module)
    model=module.Apollo(sr=44100,win=20,feature_dim=256,layer=6)
    weights=torch.load(checkpoint,map_location='cpu',weights_only=False)
    assert weights['model_name']=='Apollo'
    model.load_state_dict(weights['state_dict'],strict=True)
    del weights
    model=model.to('cuda:0').eval().requires_grad_(False)
    put(DEST/'runtime.json',{'utc':now(),'python':sys.version.split()[0],'torch':torch.__version__,
        'cuda':torch.version.cuda,'gpu_count':count,'gpu_names':names,'checkpoint_sha256':sha(checkpoint),
        'versions':{n:importlib.metadata.version(n) for n in ['numpy','soundfile','huggingface-hub','omegaconf']},
        'full_file':True,'float32':True,'autocast':False,'tf32':False,'seed':15007,'metrics_computed':False})
    wave_dir=TEMP/'waveforms';wave_dir.mkdir()
    rows=[];durations=[]
    for row in spec['rows']:
        # Respect both the session endpoint and the export reserve.
        expected=max(durations,default=90.)*1.25
        if time.monotonic()-START+expected > HARD_SECONDS-240:break
        if dt.datetime.now(dt.timezone.utc)>=dt.datetime(2026,11,9,tzinfo=dt.timezone.utc):break
        begun=time.monotonic()
        wave,sr=sf.read(audio/(row['id']+'.flac'),dtype='float32',always_2d=True)
        wave=np.ascontiguousarray(wave.T[:,:1320960]);assert sr==44100 and wave.shape==(2,1320960)
        with torch.inference_mode():
            output=model(torch.from_numpy(wave).unsqueeze(0).to('cuda:0'))[0].cpu().numpy()
        assert output.shape==wave.shape and np.isfinite(output).all()
        path=wave_dir/(row['id']+'.npy')
        with path.open('xb') as f:np.save(f,output,allow_pickle=False)
        elapsed=time.monotonic()-begun;durations.append(elapsed)
        receipt={'utc':now(),'id':row['id'],'source_id':row['source_id'],'device':'NvidiaTeslaT4',
            'waveform_file':path.name,'sha256':sha(path),'bytes':path.stat().st_size,'wall_s':elapsed}
        put(DEST/'receipts'/(row['id']+'.json'),receipt);rows.append(receipt)
        print('Apollo T4',len(rows),'/64',row['id'],round(elapsed,3),flush=True)
    with zipfile.ZipFile(DEST/'audio.zip','x',compression=zipfile.ZIP_STORED) as z:
        for row in rows:z.write(wave_dir/row['waveform_file'],row['waveform_file'])
    put(DEST/'inference-result.json',{'utc':now(),'status':'complete' if len(rows)==64 else 'partial',
        'sources':len(rows),'planned_sources':64,'rows':rows,'audio_archive_sha256':sha(DEST/'audio.zip'),
        'device':'NvidiaTeslaT4','metrics_computed':False,'test_scored':False})


def parent():
    DEST.mkdir(parents=True,exist_ok=False);TEMP.mkdir(parents=True,exist_ok=True)
    raw=TEMP/'worker.raw.log'
    with raw.open('xb') as log:
        child=subprocess.Popen([sys.executable,__file__,'--worker'],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=child.wait(timeout=HARD_SECONDS-120)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGTERM)
            try:code=child.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    (DEST/'worker.redacted.log').write_text(safe(raw.read_text(errors='replace')))
    files={str(p.relative_to(DEST)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in DEST.rglob('*') if p.is_file()}
    put(DEST/'artifact-manifest.json',{'utc':now(),'files':files})
    wall=time.monotonic()-START
    put(DEST/'session.json',{'utc':now(),'wall_seconds':wall,'allocated_gpu_count_budget':2,
        'conservative_t4_hours':2*wall/3600,'hard_timeout_seconds':HARD_SECONDS,'worker_returncode':code,
        'internet_enabled':True,'input_hash_required':True,'private_kernel_required':True})
    print(json.dumps({'worker_returncode':code,'wall_seconds':wall,'result':'sc203-v15-apollo-t4'}))


if __name__=='__main__':
    if '--worker' in sys.argv:
        try:worker()
        except BaseException as error:
            put(DEST/'failure.json',{'utc':now(),'type':type(error).__name__,'message':safe(str(error))})
            raise
    else:parent()
