"""Bind complete diagnostic score parts to the locked V0 decision on Kaggle."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v28/cohorts/v_train72.json'); cohort = json.loads(cp.read_text())
    ip, im, ir = verified('v28-v0-inference-diagnostic-r1', 'v0-inference/result.json')
    fixture, fm, fr = verified('v28-v0-contract-tests-r1', 'v0-contract-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 8
    assert sha('scripts/v28/v0_contract.py') == fm['source_hashes']['v0_contract.py']
    assert ir['cohort_sha256'] == sha(cp) and ir['n_sources'] == 8
    ids = cohort['phase_source_ids']['diagnostic']; seen = set(); parts = []; refs = [im['kernel_ref']]
    inputs = [cp, ip, fixture] + [Path('docs/v28/prereg')/n for n in
        ['V0_DIAGNOSTIC.md', 'V0_SCORING_IMPLEMENTATION.md', 'V0_INFERENCE_IMPLEMENTATION.md']]
    binding = None
    for part in range(4):
        p, m, result = verified(f'v28-v0-score-diagnostic-p{part}-r1', 'v0-score/result.json')
        assert result['status'] == 'COMPLETE_V0_SCORE_PART'
        assert result['cohort_sha256'] == sha(cp) and result['inference_sha256'] == sha(ip)
        assert result['source_ids'] == ids[part::4] and result['n_sources'] == 2
        assert not seen.intersection(result['source_ids']); seen.update(result['source_ids'])
        if binding is None: binding = result['source_hashes']
        assert result['source_hashes'] == binding and m['account'] == 'lquangnhtt'
        for pin in result['files']:
            local = p.parent/pin['path']
            assert local.is_file() and sha(local) == pin['sha256']
        parts.append(dict(ref=m['kernel_ref'], sha256=sha(p)))
        refs.append(m['kernel_ref']); inputs.append(p)
    assert seen == set(ids) and len(seen) == 8
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    fad = unpack(Path('outputs/v25/jobs/a-analysis-joint-reference16-r1/run.py'))
    proof, pm, pr = verified('a-analysis-reference-tests-r1', 'a-stats-tests/result.json')
    assert pr['all_pass'] and pr['tests'] >= 9 and pr['actual_train_reference_probe']['passed']
    assert hashlib.sha256(fad['files']['pinned_fad.py'].encode()).hexdigest() == pm['source_hashes']['pinned_fad.py']
    inputs.append(proof)
    files = {n: old['files'][n] for n in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json']}
    files['pinned_fad.py'] = fad['files']['pinned_fad.py']
    for n in ['v0_contract.py', 'v0_aggregate.py']: files[n] = Path('scripts/v28', n).read_text()
    for n, s in files.items():
        if n.endswith('.py'): ast.parse(s, filename=n)
    owner = 'lquangnhtt'; job = 'v28-v0-aggregate-diagnostic-r1'; ref = owner+'/sc203-'+job
    folder = Path('outputs/v25/jobs')/job; assert not folder.exists()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account=owner, kernel_ref=ref, code_commit=commit, cohort=cohort,
        cohort_sha256=sha(cp), inference_sha256=sha(ip), inference_result_path='v0-inference/result.json',
        parts=parts, score_source_hashes=binding,
        offline_bootstrap=dict(old['spec']['offline_bootstrap'], account=owner))
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
        '    from v0_aggregate import main\n    main(b["spec"])\n')
    ast.parse(code)
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'], kernel_sources=refs)
    manifest = dict(account=owner, kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=43200,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(), result_path='v0-aggregate/result.json',
        collect_roots=['v0-aggregate', 'runtime-lock.json'],
        collect_extra_paths=['v0-aggregate/primary-contrasts.png'], source_ids=ids, phase='diagnostic')
    folder.mkdir(); (folder/'run.py').write_text(code)
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, sources=8, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__':
    main()
