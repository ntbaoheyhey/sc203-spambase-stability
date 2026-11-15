"""Bundle locked train C pilot for a private CPU kernel."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--count',type=int,default=4)
    parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args();assert args.count==4,'Pilot first; batch must reuse successful pilot evidence'
    pool_path=Path('outputs/v25/cohorts/train_pool.json');pool=json.loads(pool_path.read_text())
    items=[next(r for r in pool['rows'] if r['source_id']==sid) for sid in pool['source_ids'][:args.count]]
    account='lquangnhtt';job=f'train-c-pilot-r{args.attempt}';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    spec=dict(dataset_revision=pool['dataset_revision'],items=items,
              pool_sha256=hashlib.sha256(pool_path.read_bytes()).hexdigest(),max_transfer_bytes=100_000_000)
    worker=Path('scripts/v25/train_stage_worker.py').read_text();ast.parse(worker)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,worker=worker)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    sys.path.insert(0,str(Path.cwd()))
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('train_stage_worker.py').write_text(b['worker'])
    from train_stage_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(pool_path),sha256=spec['pool_sha256'])],
        source_hashes={'train_stage_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='train-stage/result.json',collect_roots=['train-stage'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=len(items),script_bytes=len(code))))


if __name__=='__main__':main()
