"""Package T4 acceptance; model/audio compute remains on Kaggle."""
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
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args();job=f't4-kit-r{args.attempt}';account='sirvesta128';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files={name:old['files'][name] for name in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for name,path in {'kit.py':'src/v25/toolkit/kit.py','kit_template.html':'src/v25/toolkit/kit_template.html',
                     'test_kit.py':'tests/v25/test_kit.py','kit_worker.py':'scripts/v25/kit_worker.py'}.items():
        files[name]=Path(path).read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    spec=dict(bootstrap=dict(old['spec']['offline_bootstrap'],account=account))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in bundle['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(bundle['spec']['bootstrap'])
    from kit_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['sirvesta128/sc203-v21-offline-wheels-20261110'],kernel_sources=[])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=metadata['dataset_sources'][0],sha256=spec['bootstrap']['archive_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='kit-tests/result.json',
        collect_roots=['kit-tests','offline-bootstrap','runtime-lock.json'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,script_bytes=len(code))))


if __name__=='__main__':main()
