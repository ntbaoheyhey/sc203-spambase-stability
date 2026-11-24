"""Reuse the verified T0 scoring transport and immutable 50-item prefix."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def main():
    p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=p.parse_args()
    old=Path('outputs/v25/jobs/t0-score-r2');b=unpack(old/'run.py');spec=b['spec'];files=b['files']
    files.pop('t0_score_worker.py')
    files['evaluate.py']=Path('src/v25/toolkit/evaluate.py').read_text()
    files['t8_worker.py']=Path('scripts/v25/t8_worker.py').read_text()
    files['test_evaluate.py']=Path('tests/v25/test_evaluate.py').read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    job=f't8-parity-r{args.attempt}';ref='lquangnhtt/sc203-v25-'+job
    spec.update(job=job,kernel_ref=ref,items=spec['items'][:50],
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():
        p=Path(name);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(bundle['spec'])
    import subprocess
    with Path('t8-unit-tests.log').open('w') as log:
        subprocess.run([sys.executable,'-m','unittest','test_evaluate','-v'],stdout=log,stderr=log,check=True)
    from t8_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata=json.loads((old/'kernel-metadata.json').read_text())
    metadata.update(id=ref,title='SC203 v25 '+job,enable_gpu=True)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=spec['input_kernel_ref'],sha256=spec['t0_result_sha256'])],
        source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        item_ids=[r['id'] for r in spec['items']],outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='t8/result.json',
        collect_roots=['t8','t8-unit-tests.log','runtime-lock.json','offline-bootstrap'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_items=50,script_bytes=len(code))))


if __name__=='__main__':main()
