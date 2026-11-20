"""Bind complete or partial session output without running scientific code."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib

from join_full_vocal_v33 import join_rows

ROOTS = {'main': 'c3-v33-devfit-scores', 'vocal': 'c3-v33-vocal'}
SETTINGS = dict(model='htdemucs', seed=20261118, shifts=0, tf32=False,
                precision='float32', segment_seconds=[7.8], output_clamp=False,
                split=True, overlap=0.25, cudnn_benchmark=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def parse_rows(raw):
    """Keep complete rows and explicitly identify an interrupted final write."""
    rows, trailing = [], None
    lines = raw.splitlines(keepends=True)
    for number, line in enumerate(lines):
        try:
            row = json.loads(line)
            assert isinstance(row, dict)
        except (ValueError, UnicodeError, AssertionError):
            assert number == len(lines) - 1, 'Corruption before final JSONL record'
            trailing = dict(bytes=len(line), sha256=sha(line))
            break
        rows.append(row)
    return rows, trailing


def bind_rows(name, spec, rows):
    expected = {(item['row_id'], arm): item for item in spec['items'] for arm in spec['candidate_arms']}
    actual = {(row['row_id'], row['arm']): row for row in rows}
    assert len(actual) == len(rows) and actual.keys() <= expected.keys()
    for key, row in actual.items():
        item = expected[key]
        for field in ['source_id', 'row_id', 'split', 'types', 'groups', 'vocal_label', 'reference_record']:
            assert row[field] == item[field], 'Component row identity mismatch: ' + field
        for field in ['request_sha256', 'split_lock_sha256', 'source_hashes']:
            assert row[field] == spec[field]
        assert row['audio_pins'] == item['arms'] and row['split'] == 'DEV_FIT'
        assert row['score_support'] == [0, 1320960] and row['gate_eligible'] is False
        if name == 'main':
            assert row['api_version'] == 'c3-v33-devfit-v1.1' and row['profile'] == 'full'
            assert row['sample_rate'] == 44100 and row['alignment'] == 'raw' and row['gain_fit'] is False
        else:
            assert row['separate_process_from_pq_clap'] is True
            vocal = row['vocal']
            assert vocal['pin'] == spec['vocal_pin']
            assert vocal['reference_kind'] == 'separator_pseudo_reference'
            assert vocal['separation_support'] == [0, 1320960]
            assert vocal['mmsnr']['metric'] == 'msrkit_mmsnr_48k'
            assert vocal['status'] == vocal['mmsnr']['status']
            for field, value in SETTINGS.items():
                assert vocal['extractor'][field] == value
            for role in ['clean', 'candidate']:
                assert len(vocal[role + '_vocal_pcm_sha256']) == 64
                assert vocal[role + '_separation']['native_vocal_unchanged'] is True
    missing = [dict(row_id=row_id, arm=arm) for row_id, arm in expected if (row_id, arm) not in actual]
    return missing


def component(name, spec, record, root):
    result_path = root / name / ROOTS[name] / 'result.json'
    rows_path = result_path.with_name('rows.jsonl')
    log_path = root / name / 'worker.log'
    result, rows, trailing, result_error = None, [], None, None
    if log_path.exists():
        assert sha(log_path.read_bytes()) == record['log_sha256']
    if result_path.exists():
        raw = result_path.read_bytes()
        assert sha(raw) == record['result_sha256']
        try:
            result = json.loads(raw)
            assert isinstance(result, dict)
        except (ValueError, UnicodeError, AssertionError):
            result, result_error = None, 'INVALID_RESULT_JSON'
            assert record['result_status'] == 'INVALID_RESULT'
    if rows_path.exists():
        raw = rows_path.read_bytes()
        assert sha(raw) == record['rows_sha256']
        rows, trailing = parse_rows(raw)
        row_evidence = 'COLLECTED_JSONL'
    elif result is not None:
        rows = result['rows']
        raw = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
        assert sha(raw) == result['rows_sha256'] == record['rows_sha256']
        row_evidence = 'PRODUCER_SERIALIZATION_FROM_COLLECTED_RESULT'
    else:
        row_evidence = 'NO_COLLECTED_ROWS'
    missing = bind_rows(name, spec, rows)
    if result is not None:
        assert result['status'] in {'COMPLETE', 'PARTIAL_CHECKPOINT'} and result['gate_eligible'] is False
        assert result['status'] == record['result_status']
        for field in ['request_sha256', 'split_lock_sha256']:
            assert result[field] == spec[field]
        assert result['n_score_rows'] == len(rows)
        assert result['n_score_rows_requested'] == len(spec['items']) * len(spec['candidate_arms'])
        assert result['rows'] == rows and trailing is None
        assert result['rows_sha256'] == record['rows_sha256']
        if name == 'main':
            assert result['profile'] == 'full' and result['candidate_arms'] == spec['candidate_arms']
        else:
            assert result['source_hashes'] == spec['source_hashes']
            assert result['vocal_pin_sha256'] == spec['vocal_pin_sha256']
            assert result['pq_clap_model_calls'] == 0 and not result['controls']
            for field, value in SETTINGS.items():
                assert result['settings'][field] == value
    complete = bool(result is not None and result['status'] == 'COMPLETE' and not result['failures']
                    and not missing and trailing is None and record.get('returncode') == 0
                    and not record.get('timed_out', True))
    proof = dict(component=name, complete=complete, rows=len(rows), missing=missing,
                 result_collected=result_path.exists(), result_sha256=record.get('result_sha256'),
                 rows_sha256=record.get('rows_sha256'), row_evidence=row_evidence,
                 invalid_trailing_jsonl=trailing, result_parse_error=result_error,
                 timeout_s=record.get('timeout_s'), timed_out=record.get('timed_out'),
                 process_wall_s=record.get('process_wall_s'), returncode=record.get('returncode'),
                 source_hashes=spec['source_hashes'], request_sha256=spec['request_sha256'])
    return result, rows, proof


def verify(job):
    from guard_c3 import guard
    guard()
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}
    assert manifest['private_verified'] and manifest['version'] == 1
    source = (folder / 'run.py').read_bytes()
    assert sha(source) == manifest['script_sha256']
    assert subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')]) == source
    tree = ast.parse(source)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for name, text in payload['files'].items():
        assert sha(text.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == text.encode()
    outputs = {pin['path']: pin for pin in manifest['outputs']}
    for path, pin in outputs.items():
        raw = Path(path).read_bytes()
        assert sha(raw) == pin['sha256'] and len(raw) == pin['bytes']
    result_path = folder / 'collected' / manifest['result_path']
    assert str(result_path) in outputs, 'Parent output not collected; no outcome verification'
    parent = json.loads(result_path.read_text()); root = result_path.parent
    for field in ['source_hashes', 'request_sha256', 'split_lock_sha256', 'gpu_budget',
                  'component_timeout_seconds', 'worker_deadline_seconds']:
        assert parent[field] == spec[field]
    assert parent['status'] in {'COMPLETE_COMPONENT_RUNS', 'PARTIAL_CHECKPOINT'}
    assert parent['gate_eligible'] is False and parent['score_join_applied'] is False
    assert parent['numerical_sources_unchanged'] is True and parent['full_certification'] is False
    assert parent['expected_rows_per_component'] == len(spec['items']) * len(spec['candidate_arms'])
    hardware_path = root / 'physical-gpus.json'
    assert str(hardware_path) in outputs
    hardware = json.loads(hardware_path.read_text())
    assert hardware == parent['physical_gpu_inventory']
    records = {row['component']: row for row in parent['components']}
    assert len(records) == len(parent['components']) and records.keys() <= ROOTS.keys()
    results, row_sets, proofs = {}, {}, {}
    for name in ROOTS:
        child_spec = spec['components'][name]
        for field in ['items', 'candidate_arms', 'split_lock_sha256', 'request_sha256']:
            assert child_spec[field] == spec[field]
        assert all(spec['source_hashes'][path] == digest for path, digest in child_spec['source_hashes'].items())
        record = records.get(name, dict(result_status='NOT_STARTED', timed_out=True))
        if record.get('result_status') in {'NOT_STARTED_DEADLINE', 'NOT_STARTED'}:
            results[name], row_sets[name] = None, []
            proofs[name] = dict(component=name, complete=False, rows=0, missing=bind_rows(name, child_spec, []),
                                result_status=record['result_status'])
        else:
            assert record['separate_process'] and record['numerical_sources_unchanged']
            assert record['timeout_s'] <= spec['component_timeout_seconds'][name]
            results[name], row_sets[name], proofs[name] = component(name, child_spec, record, root)
    complete = all(proof['complete'] for proof in proofs.values())
    assert (parent['status'] == 'COMPLETE_COMPONENT_RUNS') is complete, 'Parent completeness is not verified'
    if complete:
        assert hardware['status'] == 'PASS' and hardware['physical_gpu_count'] == 2
        assert all(row['model'] in {'Tesla T4', 'NVIDIA T4'} for row in hardware['devices'])
        pins = {name: dict(job=job, component=name, kernel_ref=manifest['kernel_ref'], version=1,
                           submission_commit=manifest['submission_commit'], request_sha256=spec['request_sha256'],
                           result_sha256=proofs[name]['result_sha256'], rows_sha256=proofs[name]['rows_sha256'])
                for name in ROOTS}
        joined = join_rows(results['main'], results['vocal'], pins['main'], pins['vocal'])
        for row in joined:
            row['distribution_fad']['status'] = 'PENDING_WHOLE_FUNCTIONAL_FAD'
        target = Path('outputs/lanes/c3/joins') / job; target.mkdir(parents=True, exist_ok=True)
        raw = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in joined).encode()
        row_path = target / 'rows.jsonl'
        assert not row_path.exists() or row_path.read_bytes() == raw, 'Do not overwrite different joined evidence'
        row_path.write_bytes(raw)
        joined_receipt = dict(status='VERIFIED_METADATA_JOIN', n_rows=len(joined),
                              n_sources=len({row['source_id'] for row in joined}), main=pins['main'], vocal=pins['vocal'],
                              rows_sha256=sha(raw), request_sha256=spec['request_sha256'],
                              split_lock_sha256=spec['split_lock_sha256'], candidate_arms=spec['candidate_arms'],
                              gate_eligible=False, numerical_recomputation=False,
                              distribution_fad_status='PENDING_WHOLE_FUNCTIONAL_FAD')
        (target / 'result.json').write_text(json.dumps(joined_receipt, indent=2) + '\n')
    receipt = dict(status='VERIFIED_BOUND_FULL_VOCAL_COMPLETE' if complete else 'VERIFIED_BOUND_FULL_VOCAL_PARTIAL',
                   verified_utc=datetime.now(timezone.utc).isoformat(), kernel_ref=manifest['kernel_ref'], version=1,
                   submission_commit=manifest['submission_commit'], result_sha256=sha(result_path.read_bytes()),
                   request_sha256=spec['request_sha256'], components=proofs, physical_gpu_inventory=hardware,
                   gpu_budget=spec['gpu_budget'], complete=complete, gate_eligible=False,
                   local_audio_model_or_statistical_execution=False)
    (Path('outputs/lanes/c3/provenance') / (job + '_verified.json')).write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); verify(parser.parse_args().job)
