"""Prepare T6 train only after the locked staging batch has verified all 200 C."""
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
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args();stage=Path('outputs/v25/jobs/train-c-batch-r1')
    m=json.loads((stage/'manifest.json').read_text());result_path=stage/'collected/train-stage/result.json'
    assert m['status']=='COMPLETE' and result_path.exists(),'Wait for verified staging batch'
    digest=hashlib.sha256(result_path.read_bytes()).hexdigest()
    assert any(o['path']==str(result_path) and o['sha256']==digest for o in m['outputs'])
    result=json.loads(result_path.read_text());pool_path=Path('outputs/v25/cohorts/train_pool.json')
    pool=json.loads(pool_path.read_text())
    assert result['status']=='COMPLETE_VERIFIED_TRAIN_C' and result['n_sources']==200
    assert result['pool_sha256']==hashlib.sha256(pool_path.read_bytes()).hexdigest()
    assert result['dataset_revision']==pool['dataset_revision']
    assert {r['source_id'] for r in result['rows']}==set(pool['source_ids'])
    sources=[]
    for r in result['rows']:
        assert r['official_split']=='train' and (r['frames'],r['sample_rate'],r['channels'])==(1323000,44100,2)
        sources.append(dict(source_id=r['source_id'],ref=m['kernel_ref']+'/train-stage/'+r['C_file'],
            file=r['C_file'],path_suffix='train-stage/'+r['C_file'],sha256=r['C_sha256'],bytes=r['C_bytes']))
    account='lquangnhtt';job=f't6-vocals-train200-r{args.attempt}';ref=account+'/sc203-v25-'+job
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    rule=hashlib.sha256(Path('docs/v24/VOCAL_LABELS.md').read_bytes()).hexdigest()
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=commit,split='train',sources=sources,rule_sha256=rule)
    files={name:Path(path).read_text() for name,path in {
        'stems.py':'src/v25/toolkit/stems.py','runlog.py':'src/v25/engine/runlog.py',
        'vocal_worker.py':'scripts/v25/vocal_worker.py','test_stems.py':'tests/v25/test_stems.py'}.items()}
    for name,source in files.items():ast.parse(source,filename=name)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in b['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from vocal_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],kernel_sources=[m['kernel_ref']])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=commit,inputs=sources,split='train',
        rule_sha256=rule,staging_result_sha256=digest,pool_sha256=result['pool_sha256'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='v25-vocals/result.json',collect_roots=['v25-vocals'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=len(sources))))


if __name__=='__main__':main()
