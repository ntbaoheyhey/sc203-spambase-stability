"""Kaggle execution of only the frozen supplemental F0 PQ requests."""
import json
from pathlib import Path
import time

from sonic_panel.blend_request_plan import require
from sonic_panel.f0_pq_ownership import CONTRACT, execute_pq, pq_request
from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_scoring import write
from sonic_panel.pareto_resume import record_owned, restore_owned


def validate_assignment(plan, batch, owner, arm):
    require(plan['contract'] == CONTRACT and plan['status'] == 'PREPARED_F0_SUPPLEMENTAL_PQ',
            'Original complete supplemental plan required')
    require(arm in ('FGD', 'DFT') and owner in plan['owners'], 'Unregistered arm or owner')
    require(batch.get('arm', 'FGD') == arm and batch['metric_binding'] == plan['runtime'],
            'Original render arm or runtime differs')
    require(batch['status'] == ('COMPLETE_DFT_F0_ORACLE_RENDER_PENDING_SCORE' if arm == 'DFT'
                               else 'COMPLETE_F0_ORACLE_RENDER_PENDING_SCORE'), 'Incomplete original render')
    rows = {r['sample_id']: r for r in batch['rows']}
    require(len(rows) == len(batch['rows']), 'Duplicate original rendered sample')
    selected = [r for r in plan['requests']
                if r['disposition'] == 'SINGLE_NEW_F0_PQ_OWNER' and r['owner'] == owner]
    require(len({r['key'] for r in selected}) == len(selected), 'Repeated owned request')
    for entry in selected:
        use = entry['locator']
        require(use in entry['uses'] and use['owner'] == owner and use['arm'] == arm,
                'Wrong original waveform locator')
        require(use['sample_id'] in rows, 'Missing original rendered sample')
        row = rows[use['sample_id']]
        label = 'oracle' if arm == 'FGD' else 'dft'
        require(row['role'] == 'fgd-dev' and row['official_split'] == 'train'
                and use['label'] == label, 'Train-only active F0 arm required')
        wave = row['waves'][label]
        require(wave['sha256'] == use['audio_sha256'] and wave['path'] == use['path']
                and wave['sample_rate'] == 44100 and wave['subtype'] == 'PCM_16',
                'Original waveform identity differs')
        wanted = pq_request(wave['sha256'], plan['runtime'])
        require(entry['key'] == wanted['key'] and entry['request'] == wanted['request'],
                'Only original supplemental PQ recipe is allowed')
    return selected


def main(spec, session_started, input_root='/kaggle/input', output='f0-supplemental-pq'):
    require(not Path('STOP').exists() and not Path(output).exists(), 'STOP or previous PQ output')
    require(spec['gpu'] is False, 'Pinned CPU scoring required')
    for path, digest in {**spec['source_hashes'], **spec['pq_source_hashes'],
                         **spec['pq_execution_sources']}.items():
        require(sha256_file(path) == digest, 'Supplemental PQ source changed')
    certificate = pinned_json(spec['pq_certificate'])
    require(certificate['status'] == 'PASS_F0_PQ_OWNERSHIP_CONTRACTS'
            and certificate['source_hashes'] == spec['pq_source_hashes']
            and certificate['original_source_hashes'] == spec['source_hashes'],
            'Original PQ certificate absent or changed')
    execution_certificate = pinned_json(spec['pq_execution_certificate'])
    require(execution_certificate['status'] == 'PASS_F0_PQ_LAUNCH_CONTRACTS'
            and execution_certificate['source_hashes'] == spec['pq_execution_sources'],
            'Supplemental PQ execution is not certified')
    bootstrap = json.loads(Path('offline-bootstrap/result.json').read_text())
    require(bootstrap['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
            and bootstrap['target_account'] == spec['account'], 'Pinned bootstrap required')
    plan, freeze, batch = (pinned_json(spec[key])
                           for key in ('pq_plan', 'request_freeze', 'render_result'))
    require(freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS'
            and freeze['f0_pq_plan_sha256'] == spec['pq_plan']['sha256']
            and not freeze['pending_original_f0_collisions'], 'Joint request plan is not frozen')
    require(batch['checkpoint_sha256'] == spec['checkpoint_sha256'], 'Original checkpoint differs')
    entries = validate_assignment(plan, batch, spec['render_owner'], spec['arm'])
    require(entries, 'No new requests: reuse the original owners without a scorer')
    matches = [p for p in Path(input_root).rglob(spec['arm'].lower() + '-f0-rendered/result.json')
               if sha256_file(p) == spec['render_result']['sha256']]
    require(len(matches) == 1, 'Missing or ambiguous original rendered waveforms')
    bounds = spec['execution']
    require(0 < bounds['session_limit_seconds'] <= 43200
            and all(bounds[key] > 0 for key in ('request_seconds_bound', 'setup_seconds_bound',
                                               'finalization_seconds_bound')),
            'Invalid complete-session envelope')
    require(bounds['setup_seconds_bound'] + len(entries) * bounds['request_seconds_bound']
            + bounds['finalization_seconds_bound'] <= bounds['session_limit_seconds'],
            'Original request owner cannot fit session')
    from audit_metric_cache import snapshot, closeout
    restored = restore_owned(spec, entries)
    imported = snapshot()
    from stage_metric_cache import main as stage_models
    stage_models(spec)
    Path('/kaggle/temp').mkdir(exist_ok=True)
    from metric_runtime import Metrics
    engine = Metrics(spec)
    require(engine.binding == plan['runtime'], 'Pinned metric runtime differs')
    require(time.monotonic() - session_started <= bounds['setup_seconds_bound'], 'Setup bound exhausted')
    out = Path(output)
    out.mkdir(exist_ok=False)
    write(out / 'run-lock.json', dict(pq_plan=spec['pq_plan'], request_freeze=spec['request_freeze'],
          render_result=spec['render_result'], owner=spec['render_owner'], account=spec['account'],
          arm=spec['arm'], runtime=plan['runtime'], expected_keys=[r['key'] for r in entries]))
    records = []
    try:
        for entry in entries:
            require(time.monotonic() - session_started + bounds['request_seconds_bound']
                    + bounds['finalization_seconds_bound'] <= bounds['session_limit_seconds'],
                    'Next complete request cannot fit session')
            record = record_owned(entry, restored,
                lambda: execute_pq(entry, spec['render_owner'], matches[0].parent, engine), out)
            records.append(record)
            print(json.dumps(dict(phase='F0_SUPPLEMENTAL_PQ', completed=len(records),
                                  expected=len(entries))), flush=True)
        audit = closeout(imported)
        require(set(audit['new_request_results']) | set(imported) == {r['key'] for r in entries},
                'Produced PQ inventory differs from frozen owner')
        write(out / 'metric-audit.json', audit)
        result = dict(status='COMPLETE_F0_SUPPLEMENTAL_PQ', owner=spec['render_owner'], arm=spec['arm'],
                      pq_plan=spec['pq_plan'], render_result=spec['render_result'], records=records,
                      resumed_requests=len(imported), postmetric_resume=spec.get('postmetric_resume'),
                      metric_audit_sha256=sha256_file(out / 'metric-audit.json'),
                      cheap_metric_calls=0, visqol_metric_calls=0, reused_metric_calls=0,
                      training_steps=0, model_generation_calls=0, gpu_hours=0,
                      official_split='train', role='fgd-dev', fresh_test_accessed=False,
                      selection=False, wall_seconds=time.monotonic() - session_started)
        write(out / 'result.json', result)
        return result
    except BaseException as exc:
        write(out / 'failure.json', dict(status='PARTIAL_F0_PQ_PRESERVED_NO_REPLAY',
              error_type=type(exc).__name__, completed_requests=len(records)))
        raise
