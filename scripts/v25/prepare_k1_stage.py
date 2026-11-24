"""Package the immutable K1 train cohort for private CPU staging."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    job = 'k1-stage-r1'; ref = 'lquangnhtt/sc203-v25-'+job
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=True)
    assert not (folder/'manifest.json').exists() or json.loads((folder/'manifest.json').read_text())['status'] == 'PREPARED'
    path = Path('outputs/v25/cohorts/k1_train12.json')
    spec = dict(cohort=json.loads(path.read_text()), cohort_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    files = {n: (Path('scripts/v25')/n).read_text() for n in ['k1_stage_worker.py', 'train_stage_worker.py']}
    for n, source in files.items(): ast.parse(source, filename=n)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(spec=spec, files=files)).encode(), 9)).decode()
    code = '''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from k1_stage_worker import main
    main(b['spec'])
'''.replace('__BLOB__', blob)
    ast.parse(code); (folder/'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 v25 '+job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=False, enable_internet=True, dataset_sources=[],
        kernel_sources=['lquangnhtt/sc203-v25-train-c-batch-r3'])
    manifest = dict(account='lquangnhtt', kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(path), sha256=spec['cohort_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=1800, attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(), result_path='k1-stage/result.json', collect_roots=['k1-stage'])
    for name, data in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder/name).write_text(json.dumps(data, indent=2)+'\n')
    print(json.dumps(dict(job=job, items=len(spec['cohort']['rows']))))


if __name__ == '__main__': main()
