"""Prepare one CPU metadata census, without downloading or analyzing data locally."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path.insert(0, 'scripts/v25')
from account_pool import ready_accounts


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').is_file() and not Path('../../STOP').is_file()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    owner = 'hoangan269'; assert owner in ready_accounts()
    prereg = Path('docs/v30/prereg/H2.md'); worker = Path('scripts/v30/h2_geometry_worker.py')
    inputs = [prereg, worker, Path('scripts/v30/prepare_h2_geometry.py'), Path('docs/v30/REQUEST_v30.md'),
        Path('src/v25/engine/core.py'), Path('outputs/v30/provenance/upstream_pr5/readback.json')]
    for path in inputs: assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), str(path)
    ast.parse(worker.read_text()); files = {worker.name: worker.read_text()}
    spec = dict(prereg_sha256=sha(prereg),
        metadata_url='https://os.unil.cloud.switch.ch/fma/fma_metadata.zip',
        metadata_sha1='f0df49ffe5f2a6008d7dc83c6915b31835dfe733',
        clocks=dict(legacy_nominal=dict(chunk=1323000, stride=882000), pr5_native=dict(chunk=1320960, stride=880640)),
        source_hashes={worker.name:sha(worker)})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(),9)).decode()
    code = ('import base64,json,zlib,sys\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from h2_geometry_worker import main\n    main(b["spec"])\n')
    ast.parse(code); job='v30-h2-geometry-r1'; ref=owner+'/sc203-'+job
    folder=Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False); (folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=7200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        source_ids=[],result_path='h2-geometry/result.json',collect_roots=['h2-geometry'],
        study='H2',phase='geometry',v30_authority=str(prereg),prereg_sha256=sha(prereg),
        new_test_compute=False,data_scope='external_duration_metadata',model_calls=0,metric_calls=0)
    for name, value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,account=owner,submitted=False)))


if __name__=='__main__': main()
