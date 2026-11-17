"""Recover only missing K3 work, preserving the completed common-support bytes."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25', 'scripts/v26']
from prepare_scale_analysis import package, unpack, verified


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write_package(p):
    folder = Path('outputs/v25/jobs')/p['job']; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(p['code'])
    for name, key in [('manifest.json', 'manifest'), ('kernel-metadata.json', 'metadata')]:
        (folder/name).write_text(json.dumps(p[key], indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--tests', action='store_true'); args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prereg = Path('docs/v26/prereg/K3_SCORER_RECOVERY.md')
    worker = Path('scripts/v26/boundary_score_worker.py')
    if args.tests:
        old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
        files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
        paths = {'boundary_score_worker.py': str(worker), 'paired_score_worker.py': 'scripts/v26/paired_score_worker.py',
            'test_boundary_workspace.py': 'tests/v28/test_boundary_workspace.py',
            'boundary_workspace_test_worker.py': 'scripts/v28/boundary_workspace_test_worker.py'}
        files.update({n: Path(p).read_text() for n, p in paths.items()})
        p = package('v26-k3-workspace-tests-r1', 'sirvesta128', files, {},
                    [prereg, *map(Path, paths.values())], 'boundary-workspace-tests')
        write_package(p); print(json.dumps(dict(job=p['job'], tests=3, submitted=False))); return
    proof, pm, pr = verified('v26-k3-workspace-tests-r1', 'boundary-workspace-tests/result.json')
    assert pr['all_pass'] and pr['tests'] == 3 and pm['source_hashes']['boundary_score_worker.py'] == sha(worker)
    assert pm['source_hashes']['paired_score_worker.py'] == sha('scripts/v26/paired_score_worker.py')
    origin = Path('outputs/v25/jobs/v26-k3-score-pilot-p0-r1')
    oldm = json.loads((origin/'manifest.json').read_text()); common = origin/'collected/boundary-score/common/result.json'
    assert oldm['status'] == 'ERROR' and oldm['end_utc']
    assert any(o['path'] == str(common) and o['sha256'] == sha(common) for o in oldm['outputs'])
    result = json.loads(common.read_text()); assert result['status'] == 'COMPLETE_FRESH_PAIRED_SCORE_PART'
    assert result['n_sources'] == 4 and result['support_id'] == 'common' and result['support_frames'] == 1320960
    pins = {o['path']: o['sha256'] for o in oldm['outputs']}
    remote = {o['path']: o['sha256'] for o in oldm.get('remote_only_outputs', [])}
    for f in result['files']:
        local = common.parent/f['path']; rel = 'boundary-score/common/'+f['path']
        if str(local) in pins: assert pins[str(local)] == f['sha256'] == sha(local)
        else: assert remote[rel] == f['sha256']
    prepared = []
    for part in range(4):
        base = Path(f'outputs/v25/jobs/v26-k3-score-pilot-p{part}-r1')
        m = json.loads((base/'manifest.json').read_text()); meta = json.loads((base/'kernel-metadata.json').read_text())
        assert m['status'] == ('ERROR' if part == 0 else 'SUPERSEDED_PRE_SUBMIT')
        if part: assert m['absence_readback'] and not m.get('start_utc')
        body = unpack(base/'run.py'); files = dict(body['files']); spec = dict(body['spec'])
        assert files['paired_score_worker.py'] == Path('scripts/v26/paired_score_worker.py').read_text()
        files['boundary_score_worker.py'] = worker.read_text()
        for n, source in files.items():
            if n.endswith('.py'): ast.parse(source, filename=n)
        job = f'v26-k3-score-pilot-p{part}-r2'; ref = 'aajayagh/sc203-'+job
        spec.update(job=job, kernel_ref=ref, code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
            source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
        if part == 0:
            assert result['source_ids'] == spec['source_ids'] and result['cohort_sha256'] == spec['cohort_sha256']
            spec['reuse_supports'] = dict(common=dict(kernel_ref=oldm['kernel_ref'], result_path='boundary-score/common/result.json', sha256=sha(common)))
            meta['kernel_sources'].append(oldm['kernel_ref'])
        blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
        code = re.sub(r'BLOB="[^"]+"', 'BLOB="'+blob+'"', (base/'run.py').read_text()); ast.parse(code)
        assert len(code.encode()) < 1_000_000
        meta.update(id=ref, title='SC203 '+job)
        inputs = list(m['inputs'])+[dict(ref=str(p), sha256=sha(p)) for p in [prereg, proof, worker]]
        if part == 0: inputs.append(dict(ref=str(common), sha256=sha(common)))
        manifest = dict(account='aajayagh', kernel_ref=ref, code_commit=spec['code_commit'], inputs=inputs,
            source_hashes=spec['source_hashes'], script_sha256=hashlib.sha256(code.encode()).hexdigest(),
            status='PREPARED', outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0,
            failure_cause=None, timeout_s=43200, attempt=2, created_utc=datetime.now(timezone.utc).isoformat(),
            result_path='boundary-score/result.json', collect_roots=['boundary-score', 'runtime-lock.json'],
            source_ids=spec['source_ids'], phase='pilot', recovery=dict(remedy=1, previous_ref=m['kernel_ref'],
                only_missing_full_support=part == 0, metrics_unchanged=True))
        prepared.append(dict(job=job, code=code, manifest=manifest, metadata=meta))
    assert all(not (Path('outputs/v25/jobs')/p['job']).exists() for p in prepared)
    for p in prepared: write_package(p)
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='PREPARED', remedy=1,
        common_result=dict(path=str(common), sha256=sha(common)), fixture=dict(path=str(proof), sha256=sha(proof)),
        parts={str(i): p['job'] for i, p in enumerate(prepared)}, metric_sources_unchanged=True, submitted=False)
    Path('outputs/v28/provenance/k3_score_recovery.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(jobs=receipt['parts'], submitted=False, common_support_rerun=False)))


if __name__ == '__main__': main()
