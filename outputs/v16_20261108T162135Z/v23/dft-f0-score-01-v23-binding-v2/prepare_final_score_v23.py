"""Bind one completed original F0 render to a unique unchanged CPU scorer."""
import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def unpack(folder):
    meta = read(pin(folder / 'spec.json')['path'])
    assert pin(meta['script'])['sha256'] == meta['script_sha256']
    tree = ast.parse(Path(meta['script']).read_text())
    encoded, = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == 'b64decode']
    payload = json.loads(zlib.decompress(base64.b64decode(encoded)))
    assert payload['spec'] == read(pin(folder / 'inputs.json')['path'])
    return meta, payload


def main():
    render = Path(sys.argv[1])
    assert render.parent == BASE
    documents = reenter()
    meta, payload = unpack(render)
    spec = copy.deepcopy(payload['spec'])
    arm = spec['arm']
    assert arm in ('FGD', 'DFT') and not meta['gpu']
    collection_pin = pin(render / 'summary-collection.json')
    collection = read(collection_pin['path'])
    assert collection['status'] == 'COMPLETE'
    for item in collection['files']:
        assert pin(item['path'])['sha256'] == item['sha256']
    root = render / 'collected-summary' / (arm.lower() + '-f0-rendered')
    result = read(pin(root / 'result.json')['path'])
    assert result['checkpoint_sha256'] == spec['checkpoint']['sha256']
    assert result['samples'] == len(spec['rows']) and result['metric_calls'] == 0
    assert set(r['sample_id'] for r in result['rows']) == set(r['id'] for r in spec['rows'])
    name = arm.lower() + '-f0-score-' + format(spec['partition_index'], '02d') + '-v23'
    assert not (BASE / name).exists()
    assert not any(name in r['ref'] for r in read(BASE / 'kaggle-runs.json')['runs'])
    dest = BASE.parent / 'v23' / (name + '-binding-v2')
    assert not dest.exists()
    progress('PRE-STEP v23/F0 original final scoring binding: authority=section 2/W.6/5b; '
             'duplicate check=original complete render, fixed final checkpoint, absent unique score owner '
             'and global job registry; account=' + meta['account'] + '/CPU/GPU=0. '
             'Reuse sealed Cv and unchanged certified scorer/metric bytes; no Mac metric, audio or model call.')
    dest.mkdir(parents=True)
    package = dest / 'package'
    files = {}
    for key, body in payload['files'].items():
        path = package / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        files[key] = str(path)
    baseline_meta, baseline = unpack(BASE / 'baseline-score-dev-pilot')
    needed = set(baseline['spec']['metric_sources']) | {'ablation_metrics.py', 'codec_worker.py'}
    metrics = {}
    for key in sorted(needed):
        body = baseline['files'][key]
        digest = hashlib.sha256(body.encode()).hexdigest()
        assert digest == baseline['spec']['source_hashes'][key]
        if key in files:
            assert sha(files[key]) == digest, 'Conflicting original metric source: ' + key
        else:
            path = package / key
            path.write_text(body)
            files[key] = str(path)
        metrics[key] = digest
    for item in collection['files']:
        files[item['path']] = item['path']
    files[collection_pin['path']] = collection_pin['path']
    spec['render_owners'] = [dict(collection=collection_pin,
        result=pin(root / 'result.json'), run_lock=pin(root / 'run-lock.json'))]
    spec.update(metric_sources=baseline['spec']['metric_sources'], visqol=baseline['spec']['visqol'],
                metric_source_hashes=metrics, gpu=False, prior_f0_score_owners=[], prior_dft_score_owners=[])
    timing_pin = pin(BASE / 'baseline-score-dev-pilot/collected/fgd-baseline-scored/result.json')
    timing = read(timing_pin['path'])
    # Scheduling metadata only. Bound each sample by the original full baseline work,
    # which included more branches plus learned metrics than either new scorer.
    sample_bound = 2 * timing['wall_s'] / timing['samples']
    envelope = dict(status='PASS_CPU_DFT_F0_SCORING' if arm == 'DFT' else 'PASS_CPU_F0_SCORING',
        samples=len(spec['rows']), device='cpu', t4_count=0, gpu_hours=0,
        setup_seconds_bound=7200, sample_seconds_bound=sample_bound,
        finalization_seconds_bound=1800, session_limit_seconds=43200,
        projected_session_seconds=7200 + len(spec['rows']) * sample_bound,
        original_timing=timing_pin,
        interpretation='Twice original measured full baseline time per sample; fewer branches and no learned metrics. '
                       'Conservative scheduling bound, not an F0 quality result.')
    assert envelope['projected_session_seconds'] + envelope['finalization_seconds_bound'] < 43200
    envelope_path = dest / 'envelope.json'
    envelope_path.write_text(json.dumps(envelope, indent=2) + '\n')
    runtime_path = dest / 'runtime-binding.json'
    runtime_path.write_text(json.dumps(dict(
        status='PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS' if arm == 'DFT' else 'PASS_SYNTHETIC_F0_SCORING_CONTRACTS',
        source_hashes=spec['source_hashes'], original_certificate=spec['original_native_certificate'],
        original_tests=112, new_test_execution=False,
        meaning='Binding to the original certified scorer contracts; no new test execution.'), indent=2) + '\n')
    for key, path in [('execution_feasibility', envelope_path), ('runtime_bootstrap', runtime_path)]:
        spec[key] = dict(path=str(path), sha256=sha(path))
        files[str(path)] = str(path)
    worker = dest / 'f0_final_score_worker_v23.py'
    shutil.copyfile('.qa/v21/scripts/f0_final_score_worker_v23.py', worker)
    files[worker.name] = str(worker)
    spec['orchestration_sha256'] = sha(worker)
    spec['execution']['remote_timeout_seconds'] = envelope['session_limit_seconds']
    files[timing_pin['path']] = timing_pin['path']
    # The original setup receipt predates tracked submission JSON. Its exact
    # dependency is already committed in the sealed baseline bundle.
    visqol, = [ref for ref in baseline_meta['kernels'] if '/sc203-v20-visqol-setup-' in ref]
    render_ref = read(pin(render / 'submission.json')['path'])['ref'].removeprefix('/code/')
    kernels = [render_ref, spec['training_owner_ref'], visqol]
    entry = ('import time\nsession_started=time.monotonic()\n'
             'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
             'from f0_final_score_worker_v23 import main\nmain(bundle["spec"],session_started)')
    folder = pack(name, meta['account'], files, entry, spec, timeout=43200,
                  datasets=meta['datasets'], kernels=kernels)
    record = dict(utc=utc(), status='PREPARED_UNIQUE_FINAL_F0_SCORE_OWNER', documents=documents,
        account=meta['account'], arm=arm, folder=str(folder), original_render=collection_pin,
        original_metric_bundle=pin(BASE / 'baseline-score-dev-pilot/spec.json'),
        source_hashes=spec['source_hashes'], metric_source_hashes=metrics,
        samples=len(spec['rows']), original_timing=timing_pin, projected_session_seconds=envelope['projected_session_seconds'],
        scientific_changes=0, training_steps=0, model_calls=0, metrics=0, gpu_hours=0, mac_audio_bytes=0,
        private_input_access='Verify existing owner and ViSQOL recipient metadata before sole submission',
        local_preparation_remedy='Resolve original ViSQOL from the committed baseline bundle; preserve incomplete v1 preparation. No remote attempt or scientific change.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    progress('RESULT v23/F0 score binding: ' + name + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 bind original final ' + arm + ' score partition ' + str(spec['partition_index']),
        'Verify private scoring inputs and submit this unique CPU scorer once; distribute remaining renders. '
        'Preserve original seals; F0 quality and dependent F1/F2 remain gated.',
        [dest / 'receipt.json', dest / Path(__file__).name, worker, envelope_path, runtime_path, folder])
    print(json.dumps(dict(status=record['status'], folder=str(folder), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
