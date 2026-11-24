"""Package existing scalar receipts only after all three H3 model proofs are committed."""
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
sys.path[:0] = ['scripts/v25', 'scripts/v30']
from prepare_ear_pair import verified
from package_h3 import sha, OWNERS


def main():
    assert not Path('STOP').is_file() and not Path('../../STOP').is_file()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    cp = Path('outputs/v30/cohorts/h3_train16.json')
    prereg = Path('docs/v30/prereg/H3.md')
    pins = Path('outputs/v30/provenance/h3_source_pins.json')
    worker = Path('scripts/v30/h3_summary_worker.py')
    ids = json.loads(cp.read_text())['source_ids']
    models = {}; inputs = [cp, prereg, pins, worker, Path(__file__), Path('docs/v30/REQUEST_v30.md')]
    for model, owner in OWNERS.items():
        job = f'v30-h3-{model}-aggregate-r1'
        path, manifest, result = verified(job, 'h3-aggregate/result.json')
        proof = Path('outputs/v30/provenance')/(job+'_verified.json')
        assert json.loads(proof.read_text())['result_sha256'] == sha(path)
        assert manifest['account'] == owner and result['model'] == model
        assert result['source_ids'] == ids and result['n_sources'] == 16
        models[model] = dict(kernel_ref=manifest['kernel_ref'], sha256=sha(path), result_json=path.read_text())
        inputs += [path, proof]
    inputs = [Path(p.as_posix().removeprefix(str(Path.cwd())+'/')) for p in inputs]
    for path in inputs:
        assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), str(path)
    files = {worker.name:worker.read_text()}; ast.parse(files[worker.name])
    job = 'v30-h3-summary-r1'; ref = 'hoangan269/sc203-'+job
    commit = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    spec = dict(job=job, account='hoangan269', source_ids=ids, models=models,
        cohort_sha256=sha(cp), prereg_sha256=sha(prereg), source_pin_sha256=sha(pins),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items(): Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from h3_summary_worker import main\n    main(b["spec"])\n')
    ast.parse(code); folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    meta = dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[])
    manifest = dict(account='hoangan269', kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs], source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),source_ids=ids,
        result_path='h3-summary/result.json',collect_roots=['h3-summary'],study='H3',phase='summary',
        v30_authority=str(prereg),prereg_sha256=sha(prereg),cohort_sha256=sha(cp),
        new_test_compute=False,data_scope='h3_existing_scalar_receipts')
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,submitted=False,new_statistics=False)))


if __name__ == '__main__': main()
