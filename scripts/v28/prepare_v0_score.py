"""Prepare four owner-local CPU score parts from verified V0 inference exports."""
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
    ip, im, inference = verified('v28-v0-inference-diagnostic-r1', 'v0-inference/result.json')
    fixture, fm, fr = verified('v28-v0-contract-tests-r1', 'v0-contract-tests/result.json')
    assert inference['status'] == 'COMPLETE_V0_DIAGNOSTIC_INFERENCE'
    ids = cohort['phase_source_ids']['diagnostic']
    assert len(ids) == len(set(ids)) == inference['n_sources'] == 8
    assert inference['source_ids'] == ids and [r['source_id'] for r in inference['rows']] == ids
    assert inference['cohort_sha256'] == sha(cp)
    assert inference['support_frames'] == inference['extractor_support_frames'] == 1320960
    locked = {r['source_id']: r for r in cohort['rows'] if r['source_id'] in ids}
    arms = {'identity', 'separation_only', 'codec_only', 'codec_after_resum', 'split_native', 'split_residual'}
    for row in inference['rows']:
        original = locked[row['source_id']]
        assert row['item_id'] == original['id'] and row['group'] == original['group']
        assert row['official_split'] == 'train' and row['extractor_support_frames'] == 1320960
        assert set(row['references']) == {'mix', 'vocal'} and set(row['branches']) == {'C', 'X'}
        pins = list(row['references'].values())
        for branch in ('C', 'X'):
            assert set(row['branches'][branch]) == arms
            for pair in row['branches'][branch].values():
                assert set(pair) == {'mix', 'vocal'}
                pins.extend(pair.values())
        for pin in pins:
            assert pin['frames'] == 1320960 and pin['source_id'] == row['source_id']
            assert len(pin['sha256']) == 64 and '..' not in Path(pin['path']).parts
            assert pin['path'].startswith('v0-inference/audio/'+row['item_id']+'/')
        # WAV containers may carry distinct creation metadata. Sample equality
        # is checked on Kaggle by the scorer, separately from transport hashes.
    assert fr['all_pass'] and fr['tests'] == 8
    assert sha('scripts/v28/v0_contract.py') == fm['source_hashes']['v0_contract.py']
    old = unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files = {n: s for n, s in old['files'].items() if n != 't0_score_worker.py'}
    for name, path in {
        'v0_score_worker.py': 'scripts/v28/v0_score_worker.py',
        'v0_contract.py': 'scripts/v28/v0_contract.py',
        'k4_contract.py': 'scripts/v26/k4_contract.py',
        'segments.py': 'src/v25/toolkit/segments.py',
        'align.py': 'src/v25/toolkit/align.py'}.items():
        files[name] = Path(path).read_text()
    for n, s in files.items():
        if n.endswith('.py'): ast.parse(s, filename=n)
    owner = 'lquangnhtt'; assert im['account'] == owner
    inputs = [cp, ip, fixture] + [Path('docs/v28/prereg')/n for n in
        ['V0_DIAGNOSTIC.md', 'V0_SCORING_IMPLEMENTATION.md', 'V0_INFERENCE_IMPLEMENTATION.md']]
    entries = [{k: row[k] for k in ['source_id', 'item_id', 'official_split', 'group', 'references', 'branches']}
               for row in inference['rows']]
    jobs = []
    for part in range(4):
        selected = entries[part::4]
        job = f'v28-v0-score-diagnostic-p{part}-r1'; ref = owner+'/sc203-'+job
        folder = Path('outputs/v25/jobs')/job
        assert not folder.exists(), 'No package overwrite or implicit resubmission'
        spec = dict(old['spec'], job=job, account=owner, kernel_ref=ref,
            code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
            phase='diagnostic', part=part, entries=selected, source_ids=[r['source_id'] for r in selected],
            diagnostic_source_ids=ids, cohort_sha256=sha(cp), inference_sha256=sha(ip),
            source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
        spec['offline_bootstrap'] = dict(spec['offline_bootstrap'], account=owner)
        blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
        code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
            'if __name__=="__main__":\n'
            '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
            '    for n,s in b["files"].items():\n'
            '        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
            '    sys.path.insert(0,str(Path.cwd()))\n'
            '    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n'
            '    from stage_metric_cache import main as stage\n    stage(b["spec"])\n'
            '    from v0_score_worker import main\n    main(b["spec"])\n')
        ast.parse(code)
        metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
            kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
            dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
            kernel_sources=[im['kernel_ref'], 'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
        manifest = dict(account=owner, kernel_ref=ref, code_commit=spec['code_commit'],
            inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=spec['source_hashes'],
            script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None,
            end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
            timeout_s=43200, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
            result_path='v0-score/result.json', collect_roots=['v0-score', 'runtime-lock.json'],
            source_ids=spec['source_ids'], phase='diagnostic')
        jobs.append((folder, code, metadata, manifest))
    for folder, code, metadata, manifest in jobs:
        folder.mkdir(); (folder/'run.py').write_text(code)
        for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
            (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(parts=4, sources=8, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__':
    main()
