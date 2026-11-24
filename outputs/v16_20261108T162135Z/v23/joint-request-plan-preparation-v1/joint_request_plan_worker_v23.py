"""Kaggle-only ownership freeze from original reports and verified seals."""
import json
from pathlib import Path
import time


def main(spec, started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.fgd_f0_scoring import verified_cache_root
    from sonic_panel.blend_parallel_render import stage_metadata
    from sonic_panel.blend_request_plan import build_plan, requests_for, require, digest
    from sonic_panel.f0_pq_ownership import build_supplement
    out = Path('joint-request-plan')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def merge(target, items):
        for key, value in items.items():
            require(key not in target or target[key] == value, 'Conflicting original result hash')
            target[key] = value

    stage = 'pins'
    try:
        require(not Path('STOP').exists(), 'Root STOP')
        for name, wanted in spec['planning_sources'].items():
            require(sha256_file(name) == wanted, 'Changed planning source')
        for binding in spec['evidence_pins']:
            require(sha256_file(binding['path']) == binding['sha256'], 'Changed original report')
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        require(runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP'
                and runtime['target_account'] == spec['account'], 'Pinned bootstrap required')
        score_cert, pq_cert = (pinned_json(spec[key]) for key in ('scoring_certificate', 'pq_certificate'))
        require(score_cert['status'] == 'PASS_DISJOINT_BLEND_SCORING_CONTRACTS'
                and score_cert['tests'] == 14 and score_cert['failures'] == score_cert['errors'] == 0,
                'Original score contracts required')
        require(pq_cert['status'] == 'PASS_F0_PQ_OWNERSHIP_CONTRACTS'
                and pq_cert['tests'] == 7 and pq_cert['failures'] == pq_cert['errors'] == 0,
                'Original supplemental PQ contracts required')
        require(score_cert['source_hashes'] == spec['orchestration_sources']
                and pq_cert['source_hashes'] == spec['pq_source_hashes'], 'Contract source mismatch')
        manifest = pinned_json(spec['manifest'])
        original_plan = pinned_json(spec['ownership_plan'])
        reservation = pinned_json(spec['render_reservation'])
        require(reservation['manifest'] == spec['manifest']
                and reservation['original_plan'] == spec['ownership_plan'], 'Reservation binding changed')
        stage = 'original-baseline-seals'
        stage_metadata(spec, '/kaggle/input')
        existing, baseline_seen = {}, set()
        for owner in spec['baseline_owners']:
            _, seals, data = verified_cache_root(owner)
            require(data['result']['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BASELINES', 'Wrong baseline')
            require(data['result']['manifest_sha256'] == spec['manifest']['sha256'], 'Baseline cohort changed')
            merge(existing, seals)
            baseline_seen.update(row['sample_id'] for row in data['result']['rows'])
        require(baseline_seen == {row['id'] for row in manifest['rows']}, 'Incomplete baseline support')
        baseline_seals = dict(existing)
        stage = 'retained-serial-seals'
        require([owner['name'] for owner in spec['retained_serial']] == reservation['retained_owners'],
                'Retained original prefix differs')
        for owner in spec['retained_serial']:
            result, audit, collection = (pinned_json(owner[key]) for key in ('result', 'metric_audit', 'collection'))
            require(result['metric_audit_sha256'] == owner['metric_audit']['sha256']
                    and result['owner_name'] == owner['name'] and result['official_split'] == 'train'
                    and result['role'] == 'fgd-dev' and not result['selection'], 'Serial owner changed')
            require(audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0,
                    'Original serial audit incomplete')
            require(audit['imported_requests'] == len(existing), 'Serial predecessor inventory incomplete')
            members = {row['path']: row['sha256'] for row in collection['files']}
            new = audit['new_request_results']
            require(len(new) == audit['new_requests'] and not set(new).intersection(existing),
                    'Serial requests are not new')
            root = Path(owner['result']['path']).parent.parent
            for key, wanted in new.items():
                paths = {name: root / key / name for name in ('intent.json', 'result.json', 'complete.json')}
                require(all(members.get(str(path)) == sha256_file(path) for path in paths.values()),
                        'Original collected serial seal changed')
                intent, value, seal = (json.loads(paths[name].read_text()) for name in paths)
                require(key.split('/')[1] == digest(intent) and value['request'] == intent
                        and seal['result_sha256'] == wanted and sha256_file(paths['result.json']) == wanted,
                        'Invalid original serial seal')
            merge(existing, new)
            require(len(existing) == audit['sealed_requests'], 'Serial complete inventory differs')
        stage = 'f0-original-request-exclusion'
        # Exclude all existing F0 identities. Any reused collision still needs
        # its full original gate audit before this plan may be frozen.
        f0_declared, f0_batches, seen = {}, [], {'FGD': set(), 'DFT': set()}
        for owner in spec['f0_owners']:
            arm = owner['arm']
            result, lock, audit, render = (pinned_json(owner[key]) for key in ('result', 'run_lock', 'metric_audit', 'render'))
            require(result['metric_audit_sha256'] == owner['metric_audit']['sha256'], 'F0 audit pin changed')
            require(audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0,
                    'F0 audit incomplete')
            require(result['metric_binding'] == lock['metric_binding'] == spec['metric_binding'], 'F0 runtime differs')
            require(result['checkpoint_sha256'] == render['checkpoint_sha256'] == owner['checkpoint_sha256'],
                    'F0 waveform checkpoint differs')
            scored = {row['sample_id']: row for row in result['rows']}
            rendered = {row['sample_id']: row for row in render['rows']}
            require(set(scored) == set(rendered) and not seen[arm].intersection(scored), 'F0 support overlaps')
            seen[arm].update(scored)
            expected = set()
            for sample, row in rendered.items():
                require(row['source_id'] == scored[sample]['source_id']
                        and row['attributes'] == scored[sample]['attributes'], 'F0 row identity differs')
                for label in (('dft',) if arm == 'DFT' else ('oracle', 'clean_condition', 'noise_condition')):
                    requests = requests_for(row['waves'][label]['sha256'], row['clean_sha256'],
                                            row['attributes'], spec['metric_binding'], spec['visqol'])
                    expected.update(requests[kind]['key'] for kind in ('cheap', 'visqol'))
            new = audit['new_request_results']
            require(len(new) == audit['new_requests'] and set(new) <= expected, 'Unexplained original F0 request')
            require(expected <= set(baseline_seals) | set(new), 'Missing original F0 request')
            merge(f0_declared, new)
            f0_batches.append(dict(owner=owner['pq_owner'], arm=arm, metric_binding=result['metric_binding'], rows=render['rows']))
        require(all(samples == baseline_seen for samples in seen.values()), 'Both complete F0 arms required')
        verified_existing = dict(existing)
        merge(existing, f0_declared)
        stage = 'joint-ownership'
        batches = [pinned_json(owner['result']) for owner in spec['blend_renders']]
        plan = build_plan(manifest, original_plan, reservation['retained_owners'], batches,
                          existing, spec['metric_binding'], spec['visqol'])
        supplement = build_supplement(manifest, f0_batches, plan, existing)
        new_blend = {entry['key'] for entry in plan['requests'] if entry['disposition'] == 'SINGLE_NEW_OWNER'}
        new_pq = {entry['key'] for entry in supplement['requests'] if entry['disposition'] == 'SINGLE_NEW_F0_PQ_OWNER'}
        require(not new_blend.intersection(new_pq) and not (new_blend | new_pq).intersection(existing),
                'New request ownership is not disjoint')
        reused = {entry['key'] for entry in plan['requests'] + supplement['requests']
                  if entry['disposition'] == 'REUSE_ORIGINAL_SEAL'}
        pending = sorted(reused.intersection(set(f0_declared) - set(verified_existing)))
        write('request-plan.json', plan)
        write('f0-pq-plan.json', supplement)
        write('existing-seals.json', existing)
        write('pending-f0-collisions.json', pending)
        freeze = dict(status='FROZEN_DISJOINT_BLEND_REQUESTS' if not pending else 'PENDING_ORIGINAL_F0_COLLISION_AUDIT',
                      request_plan_sha256=sha256_file(out / 'request-plan.json'),
                      f0_pq_plan_sha256=sha256_file(out / 'f0-pq-plan.json'),
                      existing_seals_sha256=sha256_file(out / 'existing-seals.json'),
                      original_f0_requests_excluded=len(f0_declared), pending_original_f0_collisions=pending,
                      all_scoring_requires_committed_freeze=True, metric_calls=0, model_calls=0, gate_changes=0)
        write('freeze.json', freeze)
        summary = dict(status='COMPLETE_JOINT_REQUEST_PLAN' if not pending else 'PARKED_F0_COLLISION_VERIFICATION',
                       blend_sources=plan['sources'], f0_sources_per_arm=supplement['sources_per_arm'],
                       new_blend_requests=len(new_blend), new_f0_pq_requests=len(new_pq),
                       existing_requests=len(existing), reused_requests=len(reused), pending_f0_collisions=len(pending),
                       metric_calls=0, model_calls=0, statistical_calls=0, gpu_hours=0, mac_audio_bytes=0,
                       wall_seconds=time.monotonic() - started,
                       outputs={name: sha256_file(out / name) for name in (
                           'request-plan.json', 'f0-pq-plan.json', 'existing-seals.json', 'pending-f0-collisions.json', 'freeze.json')})
        write('result.json', summary)
        print(json.dumps(summary), flush=True)
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVED_JOINT_PLANNING_FAILURE', stage=stage,
                                  error_type=type(exc).__name__, guard=str(exc)[:1000], metric_calls=0))
        raise
