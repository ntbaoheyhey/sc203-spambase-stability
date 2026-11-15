"""Package pre-registered T5 E9/E10 fixtures, CPU Kaggle only."""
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
    p=argparse.ArgumentParser();p.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    args=p.parse_args();job=f't5-seam-pilot-r{args.attempt}';account='sirvesta128'
    ref=account+'/sc203-v25-'+job;folder=Path('outputs/v25/jobs')/job
    folder.mkdir(exist_ok=False)
    old=unpack(Path('outputs/v25/jobs/toolkit-synthetic-r1/run.py'))
    files={n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for name,path in {'align.py':'src/v25/toolkit/align.py',
        'detectors.py':'src/v25/toolkit/detectors.py','test_detectors.py':'tests/v25/test_detectors.py',
        'runlog.py':'src/v25/engine/runlog.py','detector_pilot_worker.py':'scripts/v25/detector_pilot_worker.py'}.items():
        files[name]=Path(path).read_text()
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    spec=dict(job=job,account=account,kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        bootstrap=dict(old['spec']['bootstrap'],account=account),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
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
    from detector_pilot_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['sirvesta128/sc203-v21-offline-wheels-20261110'],kernel_sources=[])
    (folder/'kernel-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
    m=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=meta['dataset_sources'][0],sha256=spec['bootstrap']['archive_sha256'])],
        source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(code.encode()).hexdigest(),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',
        failure_cause=None,timeout_s=1200,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='t5-seam/result.json',collect_roots=['t5-seam','offline-bootstrap','runtime-lock.json'])
    (folder/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps(dict(job=job,script_bytes=len(code))))


if __name__=='__main__':main()
