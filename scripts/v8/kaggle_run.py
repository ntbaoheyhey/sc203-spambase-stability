"""Private offline v8 transport. All exported paths are relative."""
import base64,hashlib,io,json,os,shutil,signal,subprocess,tarfile,time,zipfile
from pathlib import Path
BUNDLE='__BUNDLE__'
BUNDLE_SHA='__BUNDLE_SHA__'
OUT_REL='__OUT_REL__'
ASSET_SHA='__ASSET_SHA__'
INPUT_SHA='__INPUT_SHA__'
HARD_SECONDS=6300
START=time.monotonic();WORK=Path.cwd();TEMP=WORK.parent/'temp/sc203-v8';CODE=TEMP/'code';OUT=WORK/OUT_REL

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,value):
    OUT.mkdir(parents=True,exist_ok=True);(OUT/name).write_text(json.dumps(value,sort_keys=True)+'\n')
def unique(name):
    p=list((WORK.parent/'input').rglob(name))
    if len(p)!=1:raise ValueError('Expected one input: '+name)
    return p[0]
def redact(s):
    for p,label in [(TEMP,'runtime'),(WORK.parent/'input','inputs'),(WORK,'.'),(Path.home(),'runtime-home')]:s=s.replace(str(p),label)
    return s

def command(argv,label):
    proc=subprocess.Popen([str(v) for v in argv],cwd=CODE,env=os.environ,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=True)
    try:output,_=proc.communicate(timeout=max(1,HARD_SECONDS-180-(time.monotonic()-START)))
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid,signal.SIGTERM)
        try:output,_=proc.communicate(timeout=15)
        except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);output,_=proc.communicate()
        raise TimeoutError('Session export reserve') from None
    finally:
        if 'output' in locals():(OUT/(label+'.log')).write_text(redact(output))
    if proc.returncode:raise RuntimeError(label+' returned '+str(proc.returncode))
    print(label,'complete',flush=True)

def main():
    OUT.mkdir(parents=True,exist_ok=False);CODE.mkdir(parents=True,exist_ok=True)
    bundle=base64.b64decode(BUNDLE)
    assert hashlib.sha256(bundle).hexdigest()==BUNDLE_SHA
    with zipfile.ZipFile(io.BytesIO(bundle)) as z:
        assert all((CODE/n).resolve().is_relative_to(CODE) for n in z.namelist());z.extractall(CODE)
    (CODE/'outputs').symlink_to(WORK/'outputs',target_is_directory=True)
    spec=json.loads((CODE/'spec.json').read_text())
    for name,h in spec['source_files'].items():assert sha(CODE/name)==h
    shutil.copyfile(CODE/'spec.json',OUT/'spec.json')
    package=unique('SC203_v8_inputs.bin');assert sha(package)==INPUT_SHA
    inputs=TEMP/'inputs';inputs.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(package) as z:
        needed=['630k-audioset-best.pt',*spec['audio_files']]
        assert all((inputs/n).resolve().is_relative_to(inputs) for n in needed)
        for name in needed:z.extract(name,inputs)
    assets=unique('model-pins.json').parent;assert sha(assets/'manifest.json')==ASSET_SHA
    for name,v in json.loads((assets/'manifest.json').read_text())['files'].items():assert sha(assets/name)==v['sha256']
    runtime=TEMP/'python';runtime.mkdir(parents=True,exist_ok=True)
    with tarfile.open(assets/'python-runtime.tar.gz') as z:z.extractall(runtime,filter='data')
    p=list(runtime.glob('*/bin/python3.11'));assert len(p)==1
    command([p[0],'-m','venv',TEMP/'env'],'python')
    python=TEMP/'env/bin/python'
    command([python,'-m','pip','install','--no-index','--find-links',assets/'wheelhouse','-r',assets/'requirements.txt'],'packages')
    metric=TEMP/'metric-assets';metric.mkdir(parents=True,exist_ok=True)
    with tarfile.open(assets/'huggingface.tar.gz') as z:z.extractall(metric,filter='data')
    for name in ['manifest.json','model-pins.json']:shutil.copyfile(assets/name,metric/name)
    os.environ.update(SC203_ASSET_MANIFEST=str(unique('SC203_ASSETS.json')),PYTHONPATH=str(CODE/'src'),HF_HOME=str(metric/'huggingface'),HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false',PYTHONUNBUFFERED='1',NUMBA_CACHE_DIR=str(TEMP/'numba'),OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
    seconds=int(HARD_SECONDS-240-(time.monotonic()-START))
    command([python,'scripts/v8/run_worker.py','--out',OUT_REL,'--inputs',inputs,'--metric-assets',metric,'--max-seconds',seconds],'worker')

if __name__=='__main__':
    try:main()
    except Exception as e:save('failure.json',{'error':type(e).__name__,'message':redact(str(e))})
    finally:
        for name in ['runtime','runtime-assets.json']:
            p=OUT/name
            if p.is_dir():shutil.rmtree(p)
            elif p.exists():p.unlink()
        files={str(p.relative_to(OUT)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in OUT.rglob('*') if p.is_file()}
        save('artifact-manifest.json',{'files':files})
        wall=time.monotonic()-START
        save('session.json',{'wall_seconds':wall,'allocated_gpu_count_budget':2,'conservative_t4_hours':2*wall/3600,'hard_timeout_seconds':HARD_SECONDS,'internet_enabled':False})
