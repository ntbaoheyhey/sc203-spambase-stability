"""Private, offline, CPU-only independent replay transport."""
import base64,hashlib,io,json,os,shutil,subprocess,tarfile,time,zipfile
from pathlib import Path
BUNDLE='__BUNDLE__';BUNDLE_SHA='__BUNDLE_SHA__';OUT_REL='__OUT_REL__';ASSET_SHA='__ASSET_SHA__';INPUT_SHA='__INPUT_SHA__';SPEC_SHA='__SPEC_SHA__';MANIFEST_SHA='__EVIDENCE_MANIFEST_SHA__'
WORK=Path.cwd();TEMP=WORK.parent/'temp/sc203-v8-replay';CODE=TEMP/'code';OUT=WORK/OUT_REL;START=time.monotonic()

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def unique(name):
    paths=list((WORK.parent/'input').rglob(name))
    assert len(paths)==1,name
    return paths[0]
def redact(s):
    for p,label in [(TEMP,'runtime'),(WORK.parent/'input','inputs'),(WORK,'.'),(Path.home(),'runtime-home')]:s=s.replace(str(p),label)
    return s
def command(argv,label):
    p=subprocess.run([str(x) for x in argv],cwd=CODE,env=os.environ,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=max(1,7000-(time.monotonic()-START)))
    (OUT/(label+'.log')).write_text(redact(p.stdout))
    assert p.returncode==0,label+' failed'
def main():
    OUT.mkdir(parents=True,exist_ok=False);CODE.mkdir(parents=True,exist_ok=True)
    binary=base64.b64decode(BUNDLE);assert hashlib.sha256(binary).hexdigest()==BUNDLE_SHA
    with zipfile.ZipFile(io.BytesIO(binary)) as z:
        assert all((CODE/n).resolve().is_relative_to(CODE) for n in z.namelist());z.extractall(CODE)
    evidence=unique('completion.json').parent;assert sha(evidence/'spec.json')==SPEC_SHA and sha(evidence/'artifact-manifest.json')==MANIFEST_SHA
    for name,item in json.loads((evidence/'artifact-manifest.json').read_text())['files'].items():assert sha(evidence/name)==item['sha256']
    selected=set(json.loads((CODE/'selection.json').read_text())['ids']);spec=json.loads((evidence/'spec.json').read_text())
    package=unique('SC203_v8_inputs.bin');assert sha(package)==INPUT_SHA
    inputs=TEMP/'inputs';inputs.mkdir(parents=True,exist_ok=True)
    needed=['630k-audioset-best.pt']+[n for n in spec['audio_files'] if n.split('/')[1] in selected]
    with zipfile.ZipFile(package) as z:
        for name in needed:
            assert (inputs/name).resolve().is_relative_to(inputs);z.extract(name,inputs)
    for name in needed:
        if name in spec['audio_files']:assert sha(inputs/name)==spec['audio_files'][name]
    assets=unique('model-pins.json').parent;assert sha(assets/'manifest.json')==ASSET_SHA
    for name,item in json.loads((assets/'manifest.json').read_text())['files'].items():assert sha(assets/name)==item['sha256']
    runtime=TEMP/'python'
    with tarfile.open(assets/'python-runtime.tar.gz') as z:z.extractall(runtime,filter='data')
    python=list(runtime.glob('*/bin/python3.11'));assert len(python)==1
    command([python[0],'-m','venv',TEMP/'env'],'python');python=TEMP/'env/bin/python'
    command([python,'-m','pip','install','--no-index','--find-links',assets/'wheelhouse','-r',assets/'requirements.txt'],'packages')
    metric=TEMP/'metric-assets';metric.mkdir(parents=True,exist_ok=True)
    with tarfile.open(assets/'huggingface.tar.gz') as z:z.extractall(metric,filter='data')
    for name in ['manifest.json','model-pins.json']:shutil.copyfile(assets/name,metric/name)
    os.environ.update(PYTHONPATH=str(CODE/'src'),HF_HOME=str(metric/'huggingface'),HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TOKENIZERS_PARALLELISM='false',PYTHONUNBUFFERED='1',NUMBA_CACHE_DIR=str(TEMP/'numba'),OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
    command([python,'-m','sonic_v8.cpu_replay','--out',OUT,'--inputs',inputs,'--metric-assets',metric,'--selection',CODE/'selection.json','--evidence',evidence],'replay')
if __name__=='__main__':
    try:main()
    except Exception as e:
        OUT.mkdir(parents=True,exist_ok=True);(OUT/'failure.json').write_text(json.dumps({'error':type(e).__name__,'message':redact(str(e))},sort_keys=True)+'\n')
    finally:
        (OUT/'session.json').write_text(json.dumps({'wall_seconds':time.monotonic()-START,'gpu_enabled':False},sort_keys=True)+'\n')
        files={str(p.relative_to(OUT)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in OUT.rglob('*') if p.is_file()}
        (OUT/'artifact-manifest.json').write_text(json.dumps({'files':files},sort_keys=True)+'\n')
