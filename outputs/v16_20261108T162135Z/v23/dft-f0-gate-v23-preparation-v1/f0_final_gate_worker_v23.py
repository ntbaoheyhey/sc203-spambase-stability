"""Audit original full-dev seals, then run one unchanged F0 arm gate on Kaggle."""
import copy
import json
from pathlib import Path
import time


def main(spec, started):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    from sonic_panel.fgd_f0_assets import locate
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    from f0_eval_transport_v22 import stage_final, validate_final
    from f0_score_receipt_audit_v23 import audit_owner
    import torch

    out = Path('final-gate-launch')
    out.mkdir(exist_ok=False)

    def write(path, value):
        with Path(path).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    stage = 'runtime-and-immutable-inputs'
    try:
        assert not Path('STOP').exists() and not torch.cuda.is_available()
        for name, digest in spec['orchestration_sources'].items():
            assert sha256_file(name) == digest, name
        runtime = json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime, spec['account'])
        certificate = pinned_json(spec['audit_certificate'])
        assert certificate['status'] == 'PASS_F0_SCORE_RECEIPT_AUDIT_CONTRACTS'
        assert certificate['tests'] == 7 and certificate['errors'] == certificate['failures'] == 0
        assert certificate['source_hashes']['f0_score_receipt_audit_v23.py'] == spec['orchestration_sources']['f0_score_receipt_audit_v23.py']
        gate = copy.deepcopy(spec['gate'])
        for name, digest in gate['source_hashes'].items():
            assert sha256_file(name) == digest, name
        native = pinned_json(gate['original_native_certificate'])
        assert native['status'] == 'PASS_ORIGINAL_DEV_NATIVE_IO_PROFILE'
        assert native['tests'] == 112 and native['runtime'] == runtime['runtime']
        assert native['source_hashes'] == gate['source_hashes']
        torch.set_num_threads(2)
        manifest = pinned_json(gate['manifest'])
        assert manifest['role'] == 'fgd-dev' and manifest['sources'] == 64
        assert gate['rows'] == manifest['rows'] and len(gate['rows']) == 448
        assert len(spec['score_inputs']) == 19
        assert {s['scorer']['partition_index'] for s in spec['score_inputs']} == set(range(1, 20))
        counts, sources = {}, set()
        for owner in spec['score_inputs']:
            scorer = owner['scorer']
            assert scorer['arm'] == gate['arm']
            for key in ('manifest', 'sigma_receipt', 'training_result', 'training_config',
                        'checkpoint', 'checkpoint_receipt', 'evaluation_spec', 'matched_plans',
                        'phase_r_audit', 'phase_r_analysis', 'metadata_certification', 'source_hashes'):
                assert scorer[key] == gate[key], key
            owned = {row['source_id'] for row in scorer['rows']}
            assert not owned.intersection(sources), 'Duplicate full-source owner'
            sources.update(owned)
            for row in scorer['rows']:
                assert row['id'] not in counts, 'Duplicate dev sample'
                counts[row['id']] = row
        assert counts == {row['id']: row for row in manifest['rows']}
        assert len(sources) == 64
        stage = 'original-baseline-evidence'
        proof = pinned_json(gate['metadata_certification'])
        assert proof['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
        pins = {item['name']: item for item in proof['files']}
        for label, archive, members in [('baseline', 'baseline-original-metadata.bin', 'baseline-members.json'),
                                       ('f0', 'f0-gate-evidence.bin', 'f0-members.json')]:
            ap, lp = pins[archive], pins[members]
            staged = restore(unique_pin('/kaggle/input', ap['name'], ap), ap,
                             unique_pin('/kaggle/input', lp['name'], lp), lp, Path.cwd())
            assert staged['files'] == proof['first'][label]['files']
        stage = 'original-final-checkpoint'
        stage_final(gate['training_owner_ref'], gate['arm'], gate, '/kaggle/input', Path.cwd())
        final = validate_final(gate['arm'], gate)
        stage = 'complete-original-score-seals'
        gate['score_owners'] = []
        requests, audits = set(), []
        for owner in spec['score_inputs']:
            assert not Path('STOP').exists()
            scorer = owner['scorer']
            prefix = scorer['arm'].lower() + '-f0-scored'
            mounted = locate('/kaggle/input', prefix + '/result.json',
                             owner['expected_pins']['result']['sha256'], owner_ref=owner['ref'])
            summary, collection, extras = audit_owner(mounted.parent.parent, scorer, owner['expected_pins'])
            local = out / ('owner-' + format(scorer['partition_index'], '02d'))
            local.mkdir(exist_ok=False)
            for name, value in [('audit.json', summary), ('collection.json', collection), ('extra-sealed-values.json', extras)]:
                write(local / name, value)
            mapping = {key: summary[key] for key in ('result', 'run_lock', 'metric_audit')}
            mapping['collection'] = dict(path=str(local / 'collection.json'), sha256=sha256_file(local / 'collection.json'))
            audit = json.loads(Path(mapping['metric_audit']['path']).read_text())
            new = set(audit['new_request_results'])
            assert not new.intersection(requests), 'Duplicate new metric ownership'
            requests.update(new)
            gate['score_owners'].append(mapping)
            audits.append(dict(ref=owner['ref'], audit=summary))
        # No numerical aggregation is reached before complete support and every seal pass.
        gate['output'] = str(out / 'gate.json')
        assert time.monotonic() - started < spec['pre_analysis_limit_seconds']
        write(out / 'intent.json', dict(arm=gate['arm'], sources=64, samples=448,
              checkpoint=final, audits=audits, source_hashes=gate['source_hashes'],
              gate_output=gate['output'], metric_calls=0, inference_calls=0))
        stage = 'unchanged-full-support-gate'
        if gate['arm'] == 'DFT':
            from sonic_panel.dft_f0 import run_gate
        else:
            from sonic_panel.fgd_f0_gates import run_f0_gate as run_gate
        result = run_gate(gate)
        stage = 'final-result-receipt'
        write(out / 'result.json', dict(status='COMPLETE_UNCHANGED_FULL_SUPPORT_F0_GATE',
              arm=gate['arm'], sources=result['sources'], samples=result['samples'],
              f0_1=result['f0_1'], f0_2=result.get('f0_2'),
              f1_allowed=result['dft_f1_allowed' if gate['arm'] == 'DFT' else 'f1_allowed'],
              gate_sha256=sha256_file(gate['output']), original_score_owners=len(audits),
              source_hashes=gate['source_hashes'], session_wall_seconds=time.monotonic()-started,
              metric_calls=0, inference_calls=0, training_steps=0, gpu_hours=0, fresh_test=False))
    except BaseException as exc:
        write(out / 'failure.json', dict(status='PRESERVED_FINAL_F0_GATE_FAILURE', stage=stage,
              error_type=type(exc).__name__, guard=str(exc)[:1000],
              sealed_gate_exists=(out / 'gate.json').exists(), metric_calls=0,
              inference_calls=0, training_steps=0, gpu_hours=0))
        raise
