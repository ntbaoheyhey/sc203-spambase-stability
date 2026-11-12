"""Execute only the uniquely assigned, previously unseen blend requests.

The metric implementations, request formats and waveforms remain unchanged.
All execution is intended for Kaggle, after a complete request-plan freeze.
"""
import json
from pathlib import Path
import time

from sonic_panel.blend_request_plan import assigned_requests, require, requests_for
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_assets import contained
from sonic_panel.fgd_f0_scoring import write
from sonic_panel.pareto_resume import record_owned, restore_owned


def validate_assignment(plan, batch, owner):
    require(batch['status'] == 'COMPLETE_UNSCORED_BLEND_RENDER' and batch['owner'] == owner,
            'Completed original render owner required')
    require(batch['runtime'] == plan['runtime'] and batch['visqol'] == plan['visqol'],
            'Render and request runtime differ')
    rows = {r['sample_id']: r for r in batch['rows']}
    require(len(rows) == len(batch['rows']), 'Duplicate rendered sample')
    selected = assigned_requests(plan, owner)
    for entry in selected:
        use = entry['locator']
        require(use in entry['uses'] and use['owner'] == owner,
                'Assigned request locator must belong to its owner')
        require(use['sample_id'] in rows, 'Assigned waveform missing from owner')
        row = rows[use['sample_id']]
        require(row['official_split'] == 'train' and row['role'] == 'fgd-dev', 'Train-dev only')
        index, kind = use['alpha_index'], use['kind']
        require(type(index) is int and index in range(1, 10), 'Endpoint requests forbidden')
        require(kind in ('cheap', 'pq', 'visqol'), 'Unregistered metric kind')
        wave = row['waves'][str(index)]
        expected = requests_for(wave['sha256'], row['clean_sha256'], row['attributes'],
                                plan['runtime'], plan['visqol'])[kind]
        require(entry['key'] == expected['key'] and entry['request'] == expected['request'],
                'Assigned request differs from original waveform recipe')
    return selected, rows


def execute_one(entry, row, render_root, engine, extra, cache_root=Path('.')):
    """Call one unchanged scorer after checking ownership and original bytes."""
    use = entry['locator']
    require(entry['disposition'] == 'SINGLE_NEW_OWNER', 'Never execute reused seals')
    require(not Path('STOP').exists(), 'Root STOP')
    folder = contained(cache_root, entry['key'])
    require(not folder.exists(), 'Preserve prior request, including partial intent')
    wave = contained(render_root, row['sample_id']) / ('alpha-' + str(use['alpha_index']) + '.wav')
    clean = contained(render_root, row['source_id']) / 'C.wav'
    require(sha256_file(wave) == row['waves'][str(use['alpha_index'])]['sha256'],
            'Rendered waveform changed')
    require(sha256_file(clean) == row['clean_sha256'], 'Original clean reference changed')
    kind = use['kind']
    if kind == 'cheap':
        engine.score(wave, clean, row['attributes'], 'cheap')
    elif kind == 'pq':
        engine.score(wave, None, [], 'pq')
    elif kind == 'visqol':
        extra.visqol(wave, clean)
    else:
        raise ValueError('Unregistered metric kind')
    request = json.loads((folder / 'intent.json').read_text())
    result = json.loads((folder / 'result.json').read_text())
    seal = json.loads((folder / 'complete.json').read_text())
    require(request == entry['request'] == result['request'], 'Produced request differs from frozen plan')
    digest = sha256_file(folder / 'result.json')
    require(seal['result_sha256'] == digest, 'Produced metric seal differs')
    return dict(key=entry['key'], result_sha256=digest, value=result['value'])


def main(spec, session_started, input_root='/kaggle/input', output='blend-parallel-scored'):
    require(not Path('STOP').exists() and not Path(output).exists(), 'STOP or previous scorer output')
    require(spec['gpu'] is False, 'Pinned CPU scoring required')
    for path, digest in {**spec['source_hashes'], **spec['orchestration_sources']}.items():
        require(sha256_file(path) == digest, 'Scoring orchestration changed')
    certificate = pinned_json(spec['scoring_certificate'])
    require(certificate['status'] == 'PASS_DISJOINT_BLEND_SCORING_CONTRACTS'
            and certificate['source_hashes'] == spec['orchestration_sources']
            and certificate['original_source_hashes'] == spec['source_hashes'], 'Uncertified scorer')
    bootstrap = json.loads(Path('offline-bootstrap/result.json').read_text())
    require(bootstrap['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
            and bootstrap['target_account'] == spec['account'], 'Pinned account bootstrap required')
    plan = pinned_json(spec['request_plan'])
    freeze = pinned_json(spec['request_freeze'])
    require(freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS'
            and freeze['request_plan_sha256'] == spec['request_plan']['sha256'], 'Request plan is not frozen')
    batch = pinned_json(spec['render_result'])
    entries, rows = validate_assignment(plan, batch, spec['render_owner'])
    matches = [p for p in Path(input_root).rglob('blend-parallel-render/result.json')
               if sha256_file(p) == spec['render_result']['sha256']]
    require(len(matches) == 1, 'Missing or ambiguous original rendered waveforms')
    render_root = matches[0].parent
    bounds = spec['execution']
    require(0 < bounds['session_limit_seconds'] <= 43200 and bounds['request_seconds_bound'] > 0
            and bounds['setup_seconds_bound'] > 0 and bounds['finalization_seconds_bound'] > 0,
            'Invalid CPU execution envelope')
    require(bounds['setup_seconds_bound'] + len(entries) * bounds['request_seconds_bound']
            + bounds['finalization_seconds_bound'] <= bounds['session_limit_seconds'],
            'Complete request owner cannot fit its session')
    from audit_metric_cache import snapshot, closeout
    restored = restore_owned(spec, entries)
    imported = snapshot()
    from stage_metric_cache import main as stage_models
    stage_models(spec)
    Path('/kaggle/temp').mkdir(exist_ok=True)
    from metric_runtime import Metrics
    from ablation_metrics import Extras
    engine = Metrics(spec)
    extra = Extras(engine, spec)
    require(engine.binding == plan['runtime'] and extra.pin == plan['visqol'], 'Pinned runtime differs')
    require(time.monotonic() - session_started <= bounds['setup_seconds_bound'], 'Setup envelope exhausted')
    out = Path(output)
    out.mkdir(exist_ok=False)
    write(out / 'run-lock.json', dict(request_plan=spec['request_plan'], request_freeze=spec['request_freeze'],
          render_result=spec['render_result'], owner=spec['render_owner'], account=spec['account'],
          runtime=plan['runtime'], visqol=plan['visqol'], expected_keys=[e['key'] for e in entries]))
    completed = []
    try:
        for entry in entries:
            require(time.monotonic() - session_started + bounds['request_seconds_bound']
                    + bounds['finalization_seconds_bound'] <= bounds['session_limit_seconds'],
                    'Next complete request cannot fit session')
            record = record_owned(entry, restored,
                lambda: execute_one(entry, rows[entry['locator']['sample_id']], render_root, engine, extra), out)
            completed.append(record)
            print(json.dumps(dict(phase='DISJOINT_BLEND_REQUEST', complete=len(completed),
                                  expected=len(entries))), flush=True)
        audit = closeout(imported)
        require(set(audit['new_request_results']) | set(imported) == {e['key'] for e in entries},
                'Produced request inventory differs from unique assignment')
        write(out / 'metric-audit.json', audit)
        result = dict(status='COMPLETE_DISJOINT_BLEND_REQUESTS', owner=spec['render_owner'],
                      request_plan=spec['request_plan'], render_result=spec['render_result'],
                      records=completed, metric_audit_sha256=sha256_file(out / 'metric-audit.json'),
                      resumed_requests=len(imported), postmetric_resume=spec.get('postmetric_resume'),
                      endpoint_metric_calls=0, reused_metric_calls=0, model_generation_calls=0,
                      training_steps=0, gpu_hours=0, official_split='train', role='fgd-dev',
                      selection=False, fresh_test_accessed=False,
                      wall_seconds=time.monotonic() - session_started)
        write(out / 'result.json', result)
        return result
    except Exception as exc:
        write(out / 'failure.json', dict(status='PARTIAL_DISJOINT_SCORE_PRESERVED_NO_REPLAY',
              error_type=type(exc).__name__, completed_requests=len(completed)))
        raise
