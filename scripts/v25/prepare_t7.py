"""Package the stdlib registry acceptance test; no scientific compute on Mac."""
import ast
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib

parser=argparse.ArgumentParser();parser.add_argument('--job',default='t7-registry-r1')
args=parser.parse_args()
job=args.job;account='sirvesta128';ref=account+'/sc203-v25-'+job
folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
if (folder/'manifest.json').exists():
    assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
files={name:Path(path).read_text() for name,path in {
    'registry.py':'src/v25/toolkit/registry.py','runlog.py':'src/v25/engine/runlog.py',
    'test_registry.py':'tests/v25/test_registry.py'}.items()}
for name,source in files.items():ast.parse(source,filename=name)
blob=base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
code='''import base64,json,zlib,subprocess,sys,time
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    start=time.perf_counter();out=Path('registry-tests');out.mkdir()
    for name,source in json.loads(zlib.decompress(base64.b64decode(BLOB))).items():Path(name).write_text(source)
    with (out/'unit-tests.log').open('w') as log:
        done=subprocess.run([sys.executable,'-m','unittest','test_registry','-v'],stdout=log,stderr=log)
    print((out/'unit-tests.log').read_text(),flush=True)
    result=dict(status='COMPLETE_REGISTRY_TESTS' if done.returncode==0 else 'ERROR_REGISTRY_TESTS',
                wall_s=time.perf_counter()-start,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\\n')
    sys.exit(done.returncode)
'''.replace('__BLOB__',blob)
(folder/'run.py').write_text(code)
metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
              is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
(folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
    inputs=[dict(ref=path,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest()) for path in
            ['src/v25/toolkit/registry.py','src/v25/engine/runlog.py','tests/v25/test_registry.py']],
    script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
    gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,
    created_utc=datetime.now(timezone.utc).isoformat(),result_path='registry-tests/result.json',
    collect_roots=['registry-tests'])
(folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(dict(job=job,script_bytes=len(code))))
