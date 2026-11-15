"""Package the four K1 FP32 arms; no separate generator call for S_fix."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    job='k1-inference-r1';ref='lquangnhtt/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    stage=Path('outputs/v25/jobs/k1-stage-r1');m=json.loads((stage/'manifest.json').read_text())
    p=stage/'collected/k1-stage/result.json';assert m['status']=='COMPLETE'
    assert any(o['path']==str(p) and o['sha256']==sha(p) for o in m['outputs'])
    cohort=Path('outputs/v25/cohorts/k1_train12.json')
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files={n:old['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml','kaggle_runtime.py']}
    for n,pth in {'core.py':'src/v25/engine/core.py','runlog.py':'src/v25/engine/runlog.py',
        'k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py','k1_inference_worker.py':'scripts/v25/k1_inference_worker.py'}.items():files[n]=Path(pth).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        stage_sha256=sha(p),cohort_sha256=sha(cohort),runtime_sha256=sha('outputs/v25/jobs/k0-stage-lquangnhtt-r1/collected/k0-stage/result.json'),wheels=json.loads(old['files']['wheels-expected.json']))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,os,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from k0_regeneration_worker import sha
    roots=[p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==b['spec']['runtime_sha256']]
    assert len(roots)==1
    for pin in b['spec']['wheels']['files']:assert sha(roots[0]/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1';os.environ['PIP_FIND_LINKS']=str(roots[0]/'wheels')
    from kaggle_runtime import configure
    configure()
    from k1_inference_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=True,enable_internet=False,dataset_sources=[],kernel_sources=[m['kernel_ref'],'lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(cohort),sha256=spec['cohort_sha256']),dict(ref=m['kernel_ref'],sha256=spec['stage_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='k1-inference/result.json',collect_roots=['k1-inference','runtime-lock.json'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_items=24,timeout_s=600)))


if __name__=='__main__':main()
