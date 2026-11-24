"""Package only committed v29 TRAIN metadata. No local scientific execution."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zlib


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    paths = [Path(p) for p in ['outputs/v29/cohorts/train24.json', 'outputs/v29/cohorts/test60.json',
        'docs/v29/REQUEST_v29.md', 'docs/v29/LEARNING_v29.md', 'docs/v29/PREREG_LOCALISATION.md',
        'docs/v29/TEST_SUBSET_RULING.md', 'outputs/v29/provenance/separator_assets_requested.json']]
    for p in paths:
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(p)]) == p.read_bytes(), str(p)
    cohort = json.loads(paths[0].read_text())
    assert cohort['status'] == 'LOCKED_V29_TRAIN_SELECTION24'
    refs = {r['clean_stage_ref'] for r in cohort['rows']}
    hashes = {r['clean_stage_sha256'] for r in cohort['rows']}
    assert len(refs) == len(hashes) == 1 and next(iter(refs)).startswith('lquangnhtt/')
    source = Path('scripts/v29/train_stage_worker.py').read_text(); ast.parse(source)
    files = {'v29_train_stage_worker.py': source}
    source_hashes = {k: hashlib.sha256(v.encode()).hexdigest() for k, v in files.items()}
    spec = dict(cohort=cohort, cohort_sha256=sha(paths[0]), clean_stage_sha256=next(iter(hashes)),
        assets=json.loads(paths[-1].read_text())['assets'], max_transfer_bytes=3_500_000_000,
        source_hashes=source_hashes)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from v29_train_stage_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    job = 'v29-train-stage-r1'; ref = 'lquangnhtt/sc203-' + job
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    meta = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=True,
        dataset_sources=[], kernel_sources=sorted(refs))
    manifest = dict(account='lquangnhtt', kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in paths], source_hashes=source_hashes,
        script_sha256=sha(folder / 'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=3600,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v29-train-stage/result.json', collect_roots=['v29-train-stage'],
        source_ids=cohort['source_ids'], phase='train_selection',
        v29_authority='docs/v29/PREREG_LOCALISATION.md', new_test_compute=False)
    for name, value in [('kernel-metadata.json', meta), ('manifest.json', manifest)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, source_count=24, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__':
    main()
