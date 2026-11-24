"""Bundle synthetic T1/T2/T3/T6 acceptance into a private CPU job."""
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
    args=p.parse_args();job=f'toolkit-synthetic-r{args.attempt}'
    account='sirvesta128';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(parents=True,exist_ok=False)
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    names=['metric_runtime.py','kaggle_runtime.py','evaluate_control_multiple_degs_mass.py',
        'extract_kl_ssim_mass.py','upstream_runtime.py','paired_metrics.py','refine_metrics.py',
        'offline_bootstrap_worker.py','wheels-expected.json']
    files={n:old['files'][n] for n in names}
    for n in ['core.py','runlog.py']:files[n]=Path('src/v25/engine',n).read_text()
    for n in ['stems.py','trace.py','segments.py','align.py']:files[n]=Path('src/v25/toolkit',n).read_text()
    for n in ['test_engine.py','test_stems.py','test_trace.py','test_align.py','test_segments.py']:
        files[n]=Path('tests/v25',n).read_text()
    files['toolkit_worker.py']=Path('scripts/v25/toolkit_worker.py').read_text()
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(job=job,account=account,kernel_ref=ref,code_commit=commit,
        bootstrap=dict(old['spec']['offline_bootstrap'],account=account),
        metrics={k:old['spec'][k] for k in ['metric_sources','metric_pins']})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    from toolkit_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['sirvesta128/sc203-v21-offline-wheels-20261110'],kernel_sources=[])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=metadata['dataset_sources'][0],sha256=spec['bootstrap']['archive_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='toolkit-tests/result.json',
        collect_roots=['toolkit-tests','offline-bootstrap','runtime-lock.json'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,script_bytes=len(code))))


if __name__=='__main__':main()
