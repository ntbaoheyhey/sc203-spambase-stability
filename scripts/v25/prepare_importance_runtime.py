"""Complete metadata package for the importance runtime, no local install."""
import ast
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--revision',type=int,choices=[1,2,3],default=1)
    parser.add_argument('--account',choices=['sirvesta128','cementtttt'],default='sirvesta128')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    job=f'a-importance-runtime-r{args.revision}';owner=args.account;ref=owner+'/sc203-v25-'+job
    versions=dict(optuna='4.5.0',sklearn='1.7.2',numpy='2.2.6',scipy='1.15.3',joblib='1.5.2',threadpoolctl='3.6.0')
    requirements=[('scikit-learn' if k=='sklearn' else k)+'=='+v for k,v in versions.items()]
    files={'importance_runtime_worker.py':Path('scripts/v25/importance_runtime_worker.py').read_text(),
           'runlog.py':Path('src/v25/engine/runlog.py').read_text()}
    for name,source in files.items():
        ast.parse(source,filename=name)
    spec=dict(job=job,account=owner,kernel_ref=ref,versions=versions,requirements=requirements,
              code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from importance_runtime_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
                  inputs=[dict(ref='docs/v25/learn/A_FINAL.md',sha256=hashlib.sha256(Path('docs/v25/learn/A_FINAL.md').read_bytes()).hexdigest())],
                  source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
                  script_sha256=hashlib.sha256(source.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
                  gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=1,
                  created_utc=datetime.now(timezone.utc).isoformat(),result_path='importance-runtime/result.json',
                  collect_paths=['importance-runtime/result.json','importance-runtime/RUN_REGISTRY.csv',
                                 'importance-runtime/download.log','importance-runtime/install.log'],
                  collect_roots=['importance-runtime'],versions=versions)
    if args.revision>1:
        manifest.update(platform_attempt=args.revision,previous_job=f'a-importance-runtime-r{args.revision-1}',
            remedy='Fresh private CPU session plus bounded PyPI DNS/connectivity preflight and explicit pip transport timeout/retries')
    for name,data in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(data,indent=2)+'\n')
    print(job,'PREPARED; no scientific values read')


if __name__=='__main__':
    main()
