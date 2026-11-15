"""Package a fourteen-output fingerprint verification from inspected metadata."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def main():
    account='tietietie';job='k0-headers-benchmark-r1';ref=account+'/sc203-v25-'+job
    source=Path('outputs/v25/provenance/k0/tietietie/sonicmaster-7000-runtime-benchmark.json')
    record=json.loads(source.read_text());base=source.with_suffix('')/'run7000_benchmark'
    receipts=json.loads((base/'baseline_receipts.json').read_text());assert len(receipts)==14
    originals={Path(r['path']).name:r['original_sha256'] for r in record['collected_metadata']}
    spec=dict(ref=record['ref'],source_sha256=record['original_source_sha256'],
        item_ids=[r['sample_id'] for r in receipts],config=json.loads((base/'run_lock.json').read_text()),
        receipts_sha256=originals['baseline_receipts.json'],measurements_sha256=originals['measurements.json'])
    worker=Path('scripts/v25/k0_benchmark_headers_worker.py').read_text();ast.parse(worker)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('k0_benchmark_headers_worker.py').write_text(b['worker'])
    sys.path.insert(0,str(Path.cwd()))
    from k0_benchmark_headers_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[record['ref']])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=record['ref'],sha256=record['original_source_sha256'])],
        source_hashes={'k0_benchmark_headers_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='k0-headers/result.json',collect_roots=['k0-headers'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_items=len(receipts))))


if __name__=='__main__':main()
