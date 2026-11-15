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
    args=parser.parse_args();assert args.count in [4,200],'Only the four-source pilot or locked 200-source pool'
    pool_path=Path('outputs/v25/cohorts/train_pool.json');pool=json.loads(pool_path.read_text())
    items=[next(r for r in pool['rows'] if r['source_id']==sid) for sid in pool['source_ids'][:args.count]]
    account='lquangnhtt';job=f'train-c-{"pilot" if args.count==4 else "batch"}-r{args.attempt}';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    spec=dict(dataset_revision=pool['dataset_revision'],items=items,
              pool_sha256=hashlib.sha256(pool_path.read_bytes()).hexdigest(),
              max_transfer_bytes=100_000_000 if args.count==4 else 3_000_000_000)
    kernel_sources=[];inputs=[dict(ref=str(pool_path),sha256=spec['pool_sha256'])]
    if args.count==200:
        pilot=Path('outputs/v25/jobs/train-c-pilot-r1');manifest=json.loads((pilot/'manifest.json').read_text())
        result_path=pilot/'collected/train-stage/result.json';result=json.loads(result_path.read_text())
        digest=hashlib.sha256(result_path.read_bytes()).hexdigest()
        assert manifest['status']=='COMPLETE' and result['status']=='COMPLETE_VERIFIED_TRAIN_C'
        assert any(o['path']==str(result_path) and o['sha256']==digest for o in manifest['outputs'])
        assert result['n_sources']==4 and result['pool_sha256']==spec['pool_sha256']
        assert result['dataset_revision']==spec['dataset_revision']
        assert {r['source_id'] for r in result['rows']}==set(pool['source_ids'][:4])
        spec.update(reuse_result_sha256=digest,reuse_ref=manifest['kernel_ref'])
        kernel_sources=[manifest['kernel_ref']]
        inputs.append(dict(ref=manifest['kernel_ref']+'/train-stage/result.json',sha256=digest))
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
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=kernel_sources)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=inputs,
        source_hashes={'train_stage_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800 if args.count==4 else 7200,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='train-stage/result.json',collect_roots=['train-stage'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=len(items),script_bytes=len(code))))


if __name__=='__main__':main()
