"""Package K1 kits using the same offline T4 generator and pinned CPU runtime."""
import ast,base64,hashlib,json,subprocess,zlib
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    d=Path('outputs/v25/jobs/k1-inference-r1');m=json.loads((d/'manifest.json').read_text());r=d/'collected/k1-inference/result.json'
    assert m['status']=='COMPLETE' and any(o['path']==str(r) and o['sha256']==sha(r) for o in m['outputs'])
    job='k1-kits-r1';ref='lquangnhtt/sc203-v25-'+job;folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json','metric_runtime.py']}
    for n,p in {'kit.py':'src/v25/toolkit/kit.py','kit_template.html':'src/v25/toolkit/kit_template.html','k1_kit_worker.py':'scripts/v25/k1_kit_worker.py'}.items():files[n]=Path(p).read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    spec=dict(bootstrap=old['spec']['offline_bootstrap'],inference_sha256=sha(r),stage_sha256=sha('outputs/v25/jobs/k1-stage-r1/collected/k1-stage/result.json'))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    from k1_kit_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=[m['kernel_ref'],'lquangnhtt/sc203-v25-k1-stage-r1'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),inputs=[dict(ref=m['kernel_ref'],sha256=spec['inference_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=10800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='k1-kits/result.json',collect_roots=['k1-kits','runtime-lock.json'],collect_paths=['k1-kits/result.json','k1-kits/input_hashes.json','runtime-lock.json'])
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,listeners=3,items_per_listener=36)))


if __name__=='__main__':main()
