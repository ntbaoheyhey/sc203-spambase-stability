"""Package offline browser acceptance without downloading synthetic audio to Mac."""
import ast
import argparse
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[1,2,3,4],default=1)
    args=parser.parse_args();account='sirvesta128' if args.attempt==1 else 'lquangnhtt'
    job=f't4-browser-r{args.attempt}';ref=account+'/sc203-v25-'+job
    result=json.loads(Path('outputs/v25/jobs/t4-kit-r1/collected/kit-tests/result.json').read_text())
    assert result['unit_tests']==2 and result['synthetic_items']==3
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    spec=dict(archive_sha256=result['archive']['sha256'])
    worker=Path('scripts/v25/kit_browser_worker.py').read_text();ast.parse(worker)
    files={};bootstrap=None
    if args.attempt>1:
        original=unpack(Path('outputs/v25/jobs/t4-kit-r1/run.py'))
        files=original['files'];bootstrap=dict(original['spec']['bootstrap'],account=account)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=spec,files=files,bootstrap=bootstrap)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('kit_browser_worker.py').write_text(bundle['worker'])
    sys.path.insert(0,str(Path.cwd()))
    if bundle['files']:
        for name,source in bundle['files'].items():Path(name).write_text(source)
        from offline_bootstrap_worker import main as bootstrap
        bootstrap(bundle['bootstrap'])
        from kit_worker import main as build_fixture
        build_fixture({})
        result=json.loads(Path('kit-tests/result.json').read_text())
        bundle['spec'].update(local_archive=result['archive']['path'],archive_sha256=result['archive']['sha256'])
    from kit_browser_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],
        kernel_sources=['sirvesta128/sc203-v25-t4-kit-r1'] if args.attempt==1 else [])
    if args.attempt>1:metadata['dataset_sources']=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110']
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=([dict(ref=metadata['kernel_sources'][0]+'/kit-tests/dryrun-kit.zip',sha256=spec['archive_sha256'])]
                if args.attempt==1 else [dict(ref=metadata['dataset_sources'][0],sha256=bootstrap['archive_sha256'])]),
        source_hashes={'kit_browser_worker.py':hashlib.sha256(worker.encode()).hexdigest(),
                       **{n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='kit-browser/result.json',
        collect_roots=['kit-browser','kit-tests','offline-bootstrap','runtime-lock.json'],collect_extra_paths=['kit-browser/browser.png'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,script_bytes=len(code))))


if __name__=='__main__':main()
