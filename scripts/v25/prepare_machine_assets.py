"""Complete an owner-local CPU asset job before machine-ear validation."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    models=Path('outputs/v25/provenance/machine_listener_models.json')
    wheels=Path('outputs/v25/provenance/machine_listener_wheel_sources.json')
    spec=dict(models=json.loads(models.read_text()),packages=json.loads(wheels.read_text()),
        model_manifest_sha256=sha(models),wheel_sources_sha256=sha(wheels))
    worker=Path('scripts/v25/machine_assets_worker.py').read_text();ast.parse(worker)
    job='machine-assets-r1';account='lquangnhtt';ref=account+'/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('machine_assets_worker.py').write_text(b['worker'])
    sys.path.insert(0,str(Path.cwd()))
    from machine_assets_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(models),sha256=sha(models)),dict(ref=str(wheels),sha256=sha(wheels))],
        source_hashes={'machine_assets_worker.py':hashlib.sha256(worker.encode()).hexdigest()},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='machine-assets/result.json',collect_roots=['machine-assets'])
    for n,v in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,models=len(spec['models']),packages=len(spec['packages']),gpu_h=0)))


if __name__=='__main__':main()
