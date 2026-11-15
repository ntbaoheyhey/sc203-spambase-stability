"""Package same-owner CPU diagnostics once K1 proxy inference is verified."""
import ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    source=Path('outputs/v25/jobs/k1-long-infer-aajayagh-r1/collected/k1-long/result.json')
    parent=json.loads(source.parents[2].joinpath('manifest.json').read_text())
    assert parent['status']=='COMPLETE' and any(o['path']==str(source) and o['sha256']==sha(source) for o in parent['outputs'])
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:prior['files'][n] for n in ['kaggle_runtime.py','offline_bootstrap_worker.py','wheels-expected.json']}
    for n,p in {'k1_long_score_worker.py':'scripts/v25/k1_long_score_worker.py','detectors.py':'src/v25/toolkit/detectors.py',
                'align.py':'src/v25/toolkit/align.py','runlog.py':'src/v25/engine/runlog.py'}.items():files[n]=Path(p).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    receipt=Path('outputs/v25/provenance/wheels_aajayagh.json');pin=json.loads(receipt.read_text())
    assert pin['private_verified'] and pin['owner']=='aajayagh' and not pin['error']
    job='k1-long-score-aajayagh-r1';ref='aajayagh/sc203-v25-'+job
    spec=dict(job=job,account='aajayagh',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inference_sha256=sha(source),offline_bootstrap=dict(prior['spec']['offline_bootstrap'],account='aajayagh'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from k1_long_score_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[pin['ref']],kernel_sources=[parent['kernel_ref']])
    manifest=dict(account='aajayagh',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(p),sha256=sha(p)) for p in [source,receipt]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=1800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='k1-long-score/result.json',collect_roots=['k1-long-score','runtime-lock.json','offline-bootstrap'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=4,natural_contiguous_90s=False)))


if __name__=='__main__':main()
