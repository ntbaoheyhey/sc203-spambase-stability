"""Metadata-only packaging for pinned A scoring; validate a four-source pilot first."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(job, rel):
    folder = Path('outputs/v25/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    path = folder / 'collected' / rel
    assert manifest['status'] == 'COMPLETE'
    assert any(o['path'] == str(path) and o['sha256'] == sha(path) for o in manifest['outputs'])
    return path, manifest, json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inference-job', default='a-pilot-lquangnhtt-r1')
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--reuse-pilot', action='store_true')
    parser.add_argument('--revision', type=int, default=1)
    parser.add_argument('--account', choices=['aajayagh', 'lquangnhtt'])
    parser.add_argument('--part', type=int, default=0)
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    source, parent, result = verified(args.inference_job, 'a-inference/result.json')
    account = args.account or parent['account']; assert account in {'lquangnhtt', 'aajayagh'}
    if account != parent['account']:
        raise ValueError('Cross-owner scoring requires a verified access receipt before packaging')
    stage_job = 'a-stage-r1' if account == 'lquangnhtt' else 'a-stage-aajayagh-r4'
    stage_path, stage_manifest, stage = verified(stage_job, 'a-stage/result.json')
    assert stage['cohort_sha256'] == result['cohort_sha256'] and stage['n_items'] == 64
    rows = sorted(result['rows'], key=lambda r: (r['config_id'], r['item_id']))
    if args.reuse_pilot:
        assert not args.pilot and args.inference_job=='a-pilot-lquangnhtt-r1' and args.part==0
        plan_path, _, plan=verified('a-projection-r1','a-projection/result.json')
        pilot_table, _, _=verified('a-score-pilot-r1','a-score/result.json')
        from a_score_identity import projection_aliases
        pilot_bundle=unpack(Path('outputs/v25/jobs/a-score-pilot-r1/run.py'))
        aliases=projection_aliases(pilot_bundle['spec']['entries'],plan)
        scored={(r['to_config_id'],r['item_id']) for r in aliases}
        # Derive reuse identity from committed parameters and waveform hashes.
        assert plan['matrix_sha256']==result['matrix_sha256'] and plan['cohort_sha256']==result['cohort_sha256']
        selected=[]
        for config in plan['configs']:
            for item_id,pin in config['reused'].items():
                if (config['id'],item_id) in scored:
                    continue
                matches=[r for r in rows if r['item_id']==item_id and r['params']==config['params'] and r['sha256']==pin['sha256'] and r['file']==pin['file']]
                assert len(matches)==1
                row=dict(matches[0],inference_config_id=matches[0]['config_id'],config_id=config['id'])
                selected.append(row)
        assert len(selected)==32 and len({(r['config_id'],r['item_id']) for r in selected})==32
        expected={(c['id'],item) for c in plan['configs'] for item in c['reused']}
        pending={(r['config_id'],r['item_id']) for r in selected}
        assert not pending & scored and pending | scored == expected and len(expected)==36
        assert args.revision>=1
        job=f'a-reused-pilot-score-r{args.revision}';timeout=10800
    elif args.pilot:
        assert args.inference_job == 'a-pilot-lquangnhtt-r1' and args.part == 0
        config = rows[0]['config_id']
        selected = [r for r in rows if r['config_id'] == config]
        assert len(selected) == len({r['source_id'] for r in selected}) == 4
        job = 'a-score-pilot-r1'; timeout = 3600
    else:
        _, _, pilot = verified('a-score-pilot-r1', 'a-score/result.json')
        assert pilot['status'] == 'COMPLETE_A_SCORE' and pilot['n_sources'] == 4
        fixture, _, checked = verified('a-score-pilot-r1', 'a-score/repeat_fixture.json')
        assert checked['status'] == 'PASS' and checked['independent_forwards']
        assert args.part >= 0
        selected = rows[args.part * 48:(args.part + 1) * 48]
        assert selected
        job = args.inference_job.removesuffix('-r1') + '-score-p' + str(args.part) + '-r1'
        timeout = 10800
    old = unpack(Path('outputs/v16_20261108T162135Z/v20b/baseline-score-dev-pilot/run.py'))
    names = ['metric_runtime.py', 'kaggle_runtime.py', 'evaluate_control_multiple_degs_mass.py',
        'extract_kl_ssim_mass.py', 'upstream_runtime.py', 'paired_metrics.py', 'refine_metrics.py',
        'ablation_metrics.py', 'codec_worker.py', 'offline_bootstrap_worker.py', 'wheels-expected.json',
        'stage_metric_cache.py', 'metric-cache-manifest.json']
    files = {n: old['files'][n] for n in names}
    files['a_score_worker.py'] = Path('scripts/v25/a_score_worker.py').read_text()
    files['runlog.py'] = Path('src/v25/engine/runlog.py').read_text()
    for name, code in files.items():
        if name.endswith('.py'):
            ast.parse(code, filename=name)
    ref = account + '/sc203-v25-' + job
    spec = {k: old['spec'][k] for k in ['metric_pins', 'metric_sources', 'visqol',
        'offline_bootstrap', 'metric_cache_manifest_sha256']}
    spec['offline_bootstrap'] = dict(spec['offline_bootstrap'], account=account)
    spec.update(job=job, account=account, kernel_ref=ref,
        code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        stage_sha256=sha(stage_path), inference_sha256=sha(source),
        cohort_sha256=result['cohort_sha256'], matrix_sha256=result['matrix_sha256'],
        binding='5084447f83e7c298bac97d0e425b90513f1f8c03c2bede18cc7315d7f4b62690',
        entries=[{k: r[k] for k in ['config_id', 'item_id', 'sha256', 'params', 'inference_config_id'] if k in r} for r in selected],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = '''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(b['spec'])
    from a_score_worker import main
    main(b['spec'])
'''.replace('__BLOB__', blob)
    ast.parse(code)
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 v25 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=False, enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        kernel_sources=[parent['kernel_ref'], stage_manifest['kernel_ref'],
                        'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
    manifest = dict(account=account, kernel_ref=ref, code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in [source, stage_path, Path('docs/v25/learn/A.md')]],
        source_hashes=spec['source_hashes'], script_sha256=sha(folder / 'run.py'), outputs=[],
        start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None,
        timeout_s=timeout, attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='a-score/result.json', collect_roots=['a-score', 'runtime-lock.json', 'offline-bootstrap'])
    if args.reuse_pilot:
        manifest['reuse_identity'] = dict(already_scored_aliases=aliases,
            pending_outputs=len(selected),total_projection_reused=len(expected),
            projection_sha256=sha(plan_path),pilot_run_sha256=sha('outputs/v25/jobs/a-score-pilot-r1/run.py'))
        manifest['inputs'].extend(dict(ref=str(p),sha256=sha(p)) for p in
            [plan_path,pilot_table,Path('scripts/v25/a_score_identity.py')])
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, n_outputs=len(selected), status='PREPARED', local_scientific_calls=0)))


if __name__ == '__main__':
    main()
