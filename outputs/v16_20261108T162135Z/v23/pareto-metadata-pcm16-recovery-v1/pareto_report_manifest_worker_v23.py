"""Kaggle-only complete report inputs and original seal ownership; no statistics."""
import hashlib
import json
from pathlib import Path
import time


def main(spec, original):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.pareto_report_inputs import (
        ARMS, baseline_cells, exact_json, f0_cells, metadata, parallel_cells, serial_cells,
    )
    from sonic_panel.pareto_seal_report import read_seal
    from sonic_panel.fgd_f0_scoring import verified_cache_root
    from stage_original_metadata_v22 import restore

    started = time.monotonic()
    out = Path('pareto-report-manifest')
    out.mkdir(exist_ok=False)
    stage = 'pinned-inputs'

    def write(name, value):
        with (out / name).open('x') as stream:
            json.dump(value, stream, separators=(',', ':'), allow_nan=False)
            stream.write('\n')

    def emit(**value):
        print(json.dumps(value), flush=True)

    try:
        assert not Path('STOP').exists()
        for name, wanted in spec['source_hashes'].items():
            assert sha256_file(name) == wanted, name
        certificate = pinned_json(spec['input_certificate'])
        assert certificate['status'] == 'PASS_PCM16_REPORT_CONTRACTS'
        assert certificate['tests'] == 20 and certificate['failures'] == certificate['errors'] == 0
        for name in ('sonic_panel/pareto_report_inputs.py', 'sonic_panel/blend_request_plan.py'):
            assert certificate['source_hashes'][name] == sha256_file(name)
        seal_certificate = pinned_json(spec['seal_certificate'])
        assert seal_certificate['status'] == 'PASS_RESUMED_PARETO_REPORT'
        assert seal_certificate['tests'] == 11 and seal_certificate['errors'] == seal_certificate['failures'] == 0
        for name in ('sonic_panel/pareto_seal_report.py', 'sonic_panel/blend_frontier.py'):
            assert seal_certificate['source_hashes'][name] == sha256_file(name)
        for pin in original['evidence_pins']:
            assert sha256_file(pin['path']) == pin['sha256'], pin['path']
        manifest = pinned_json(original['manifest'])
        rows = metadata(manifest)
        plan_root = Path('/kaggle/input/notebooks') / spec['plan_ref'] / 'joint-request-plan'
        plans = {name: exact_json(plan_root, name, pin) for name, pin in spec['plans'].items()}
        freeze = plans['freeze.json']
        assert freeze['status'] == 'FROZEN_DISJOINT_BLEND_REQUESTS'
        assert freeze['request_plan_sha256'] == spec['plans']['request-plan.json']
        assert freeze['f0_pq_plan_sha256'] == spec['plans']['f0-pq-plan.json']
        assert freeze['existing_seals_sha256'] == spec['plans']['existing-seals.json']
        runtime, visqol = original['metric_binding'], original['visqol']
        assert plans['request-plan.json']['runtime'] == runtime
        stage = 'original-baseline-metadata'
        proof = pinned_json(original['metadata_certification'])
        pins = {p['name']: p for p in proof['files']}
        root = Path('/kaggle/input/datasets') / original['metadata_dataset']
        archive, members = pins['baseline-original-metadata.bin'], pins['baseline-members.json']
        restored = restore(root / archive['name'], archive, root / members['name'], members, Path('.'))
        assert restored['files'] == proof['first']['baseline']['files']
        cells, local_roots, f0_groups = [], {}, []
        existing = plans['existing-seals.json']

        def bind_local(root, hashes):
            for key, wanted in hashes.items():
                assert existing[key] == wanted, key
                if key in local_roots:
                    assert local_roots[key]['sha256'] == wanted
                else:
                    local_roots[key] = dict(root=str(root), sha256=wanted)

        for owner in original['baseline_owners']:
            root, hashes, data = verified_cache_root(owner)
            cells.extend(baseline_cells(data['result'], manifest, runtime, visqol))
            bind_local(root, hashes)
        stage = 'retained-serial-metadata'
        for owner in original['retained_serial']:
            report, audit = pinned_json(owner['result']), pinned_json(owner['metric_audit'])
            assert report['metric_audit_sha256'] == owner['metric_audit']['sha256']
            assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
            cells.extend(serial_cells(report, manifest, runtime, visqol))
            bind_local(Path(owner['result']['path']).parent.parent, audit['new_request_results'])
        stage = 'original-f0-metadata'
        for owner in original['f0_owners']:
            report, audit = pinned_json(owner['result']), pinned_json(owner['metric_audit'])
            assert report['metric_audit_sha256'] == owner['metric_audit']['sha256']
            assert report['checkpoint_sha256'] == owner['checkpoint_sha256']
            assert audit['status'] == 'PASS' and audit['pending_intents'] == audit['changed_imported_results'] == 0
            render = pinned_json(owner['render'])
            added = f0_cells(report, manifest, runtime, visqol, owner['arm'], render)
            cells.extend(added)
            keys = {c['requests'][kind]['key'] for c in added for kind in ('cheap', 'visqol')}
            missing = keys - set(local_roots)
            assert missing <= set(audit['new_request_results'])
            assert all(existing[k] == audit['new_request_results'][k] for k in missing)
            f0_groups.append(dict(result=owner['result'], metric_audit=owner['metric_audit'],
                                  arm=owner['arm'], keys=sorted(missing)))
        cells.extend(parallel_cells(plans['request-plan.json'], manifest))
        stage = 'complete-metadata-support'
        identities, requests = set(), {}
        for cell in cells:
            identity = (cell['sample_id'], cell['system'], cell['alpha_index'])
            assert identity not in identities, identity
            identities.add(identity)
            for binding in cell['requests'].values():
                key, request = binding['key'], binding['request']
                assert key not in requests or requests[key] == request
                requests[key] = request
        expected = {(sample, 'blend', index) for sample in rows for index in range(11)}
        expected |= {(sample, arm, None) for sample in rows for arm in ARMS}
        assert identities == expected and len(cells) == 6720
        assigned = {}
        for kind, plan_name, disposition in (
            ('blend', 'request-plan.json', 'SINGLE_NEW_OWNER'),
            ('pq', 'f0-pq-plan.json', 'SINGLE_NEW_F0_PQ_OWNER'),
        ):
            for entry in plans[plan_name]['requests']:
                if entry['disposition'] == disposition:
                    key = entry['key']
                    assert key not in assigned and key not in existing
                    assert requests[key] == entry['request']
                    assigned[key] = dict(kind=kind, owner=entry['owner'])
        assert set(requests) <= set(existing) | set(assigned)
        stage = 'original-local-seals'
        records = []
        for key in sorted(set(requests) & set(local_roots)):
            item = local_roots[key]
            records.append(read_seal(item['root'], key, item['sha256'], requests[key]))
            if len(records) % 1000 == 0:
                emit(phase=stage, completed=len(records))
        f0_keys = {key for group in f0_groups for key in group['keys']}
        assert set(requests) == {r['key'] for r in records} | f0_keys | set(assigned)
        write('cells.json', cells)
        write('original-records.json', records)
        write('remaining-audit.json', dict(f0_groups=f0_groups, assigned=assigned,
              expected_existing={key: existing[key] for key in f0_keys}, requests=requests))
        write('manifest.json', manifest)
        result = dict(status='PASS_COMPLETE_PARETO_REPORT_METADATA', sources=64, samples=448,
              cells=len(cells), arms=list(ARMS), original_records=len(records),
              f0_requests_pending_seal_audit=len(f0_keys), new_owner_requests=len(assigned),
              source_hashes=spec['source_hashes'], metric_binding=runtime,
              files={name: sha256_file(out / name) for name in
                     ('cells.json', 'original-records.json', 'remaining-audit.json', 'manifest.json')},
              metric_calls=0, statistical_calls=0, model_calls=0, gpu_hours=0,
              f0_gate_repeated=False, full_seal_union_complete=False,
              wall_seconds=time.monotonic() - started)
        write('result.json', result)
        emit(status=result['status'], sources=64, cells=len(cells))
    except BaseException as exc:
        write('failure.json', dict(status='PRESERVED_REPORT_METADATA_FAILURE', stage=stage,
              error_type=type(exc).__name__, guard=str(exc)[:1000],
              metric_calls=0, statistical_calls=0, gpu_hours=0))
        raise
