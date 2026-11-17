"""Package only the locked V0 diagnostic; Mac handles metadata and AST only."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v28/cohorts/v_train72.json')
    prereg = Path('docs/v28/prereg/V0_DIAGNOSTIC.md')
    scope = Path('docs/v28/V_SCOPE.md')
    for p in [cp, prereg, scope]:
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
    cohort = json.loads(cp.read_text())
    assert cohort['status'] == 'LOCKED_FRESH_TRAIN_V_COHORT' and cohort['metric_calls'] == 0
    ids = cohort['phase_source_ids']['diagnostic']
    rows = [r for r in cohort['rows'] if r['source_id'] in ids]
    assert len(rows) == len(set(ids)) == 8
    clean = sorted({(r['clean_stage_ref'], r['clean_stage_sha256']) for r in rows})
    owner = 'lquangnhtt'
    assert all(ref.startswith(owner+'/sc203-') for ref, _ in clean)
    files = {n: Path(p).read_text() for n, p in {
        'v_stage_worker.py': 'scripts/v28/v_stage_worker.py',
        'train_stage_worker.py': 'scripts/v25/train_stage_worker.py'}.items()}
    for name, source in files.items(): ast.parse(source, filename=name)
    spec = dict(cohort=cohort, cohort_sha256=sha(cp), max_transfer_bytes=500_000_000,
                clean_stages=[dict(ref=ref, sha256=digest) for ref, digest in clean])
    job = 'v28-v0-stage-diagnostic-r1'; ref = owner+'/sc203-'+job
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
            'if __name__=="__main__":\n'
            '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
            '    for n,s in b["files"].items():Path(n).write_text(s)\n'
            '    sys.path.insert(0,str(Path.cwd()))\n'
            '    from v_stage_worker import main\n    main(b["spec"])\n')
    ast.parse(code); (folder/'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
                    kernel_type='script', is_private=True, enable_gpu=False, enable_internet=True,
                    dataset_sources=[], kernel_sources=[ref for ref, _ in clean])
    manifest = dict(account=owner, kernel_ref=ref, code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                    inputs=[dict(ref=str(p), sha256=sha(p)) for p in [cp, prereg, scope]],
                    source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
                    script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
                    gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=3600,
                    attempt=1, created_utc=datetime.now(timezone.utc).isoformat(), result_path='v-stage/result.json',
                    collect_roots=['v-stage'], source_ids=ids, phase='diagnostic')
    for name, value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=8,submitted=False,local_scientific_compute=False)))


if __name__ == '__main__':
    main()
