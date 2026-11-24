"""Package the two independent CPU families after verified C/Cv asset creation."""
import argparse,ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('family',choices=['pitch','mix']);p.add_argument('--assets-job',required=True);p.add_argument('--attempt',type=int,default=1,choices=[1,2,3]);a=p.parse_args()
    d=Path('outputs/v25/jobs')/a.assets_job;m=json.loads((d/'manifest.json').read_text());r=d/'collected/t5-assets/result.json'
    assert m['status']=='COMPLETE' and any(o['path']==str(r) and o['sha256']==sha(r) for o in m['outputs'])
    job=f't5-injection-{a.family}-r{a.attempt}';ref='lquangnhtt/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for n,pth in {'artifact_features.py':'src/v25/toolkit/artifact_features.py','injections.py':'src/v25/toolkit/injections.py',
        'detectors.py':'src/v25/toolkit/detectors.py','align.py':'src/v25/toolkit/align.py','runlog.py':'src/v25/engine/runlog.py',
        't5_validation_worker.py':'scripts/v25/t5_validation_worker.py'}.items():files[n]=Path(pth).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        family=a.family,codes=['E1'] if a.family=='pitch' else [f'E{i}' for i in range(2,11)],assets_sha256=sha(r),
        cohort_sha256=sha('outputs/v25/cohorts/t5_train40.json'),bootstrap=old['spec']['offline_bootstrap'])
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,os,sys,zlib,subprocess
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    if b['spec']['family']=='pitch':
        env={k:v for k,v in os.environ.items() if k not in ['PIP_NO_INDEX','PIP_FIND_LINKS']}
        subprocess.run([sys.executable,'-m','pip','install','-q','--no-deps','pyworld==0.3.5'],env=env,check=True)
    import torch
    torch.set_num_threads(2)
    from t5_validation_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=a.family=='pitch',dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=[m['kernel_ref']])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=m['kernel_ref'],sha256=spec['assets_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=43200,attempt=a.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='t5-validation/result.json',collect_roots=['t5-validation','runtime-lock.json'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,codes=spec['codes'],sources=40)))


if __name__=='__main__':main()
