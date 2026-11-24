"""Verify sidecar provenance and coverage without reading audio on the Mac."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'BLOB' for target in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec = payload['spec']
    for path, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][path]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + path]) == source.encode()
    for pin in manifest['outputs']:
        value = Path(pin['path']).read_bytes()
        assert len(value) == pin['bytes'] and sha(value) == pin['sha256']
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['split'] == 'DEV_FIT' and result['gate_eligible'] is False
    assert result['scorer_calls'] == result['model_calls'] == 0
    assert result['waveform_alignment_or_gain_applied'] is False
    assert result['arrays_read_on_mac'] is False
    for key in ['source_hashes', 'request_sha256', 'split_lock_sha256']:
        assert result[key] == spec[key]
    controls = result['controls']
    names = {'identity', 'gain2', 'delay_positive32', 'delay_negative32', 'polarity',
             'silent_reference', 'silent_candidate', 'constant_reference', 'constant_candidate'}
    assert controls['status'] == 'PASS' and set(controls) == names | {'status'}
    assert all(controls[name] is True for name in names)
    expected = {(item['row_id'], arm): item for item in spec['items'] for arm in spec['candidate_arms']}
    actual = {(row['row_id'], row['arm']): row for row in result['rows']}
    assert len(actual) == len(result['rows']) == result['n_rows'] == result['n_requested'] == len(expected)
    assert actual.keys() == expected.keys()
    statuses = {}
    for key, row in actual.items():
        item = expected[key]
        assert row['source_id'] == item['source_id']
        assert row['audio_pin'] == item['arms'][row['arm']]
        assert row['reference_record'] == item['reference_record']
        assert row['native_frames'] in [1320960, 1323000]
        assert row['support'] == [0, 1320960] and row['sample_rate'] == 44100 and row['channels'] == 2
        if row['audio_pin'].get('pcm_float32_sha256'):
            assert row['pcm_float32_sha256'] == row['audio_pin']['pcm_float32_sha256']
        diagnostic = row['diagnostics']
        assert diagnostic['alignment_applied'] is False and diagnostic['gain_fit'] is False
        assert 0 <= diagnostic['out_of_range_fraction'] <= diagnostic['full_scale_fraction'] <= 1
        assert diagnostic['peak'] >= 0 and diagnostic['rms'] >= 0
        lag = diagnostic['lag']
        assert lag['alignment_applied'] is False and lag['native_sample_resolution'] == 8
        assert lag['search_seconds'] == 0.25
        if lag['status'] == 'DIAGNOSTIC_ONLY':
            assert -1 <= lag['correlation_at_peak'] <= 1
            assert abs(lag['lag_seconds']) <= 0.25 and lag['lag_samples'] % 8 == 0
        else:
            assert lag['status'].startswith('UNDEFINED_') and lag['lag_samples'] is None
        statuses[lag['status']] = statuses.get(lag['status'], 0) + 1
    receipt = dict(status='VERIFIED_BOUND_WAVEFORM_DIAGNOSTICS', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                   submission_commit=manifest['submission_commit'], result_sha256=sha(path.read_bytes()),
                   n_rows=len(actual), n_sources=len({row['source_id'] for row in result['rows']}),
                   controls_passed=len(names), lag_status_counts=statuses, worker_wall_s=result['wall_s'],
                   local_audio_or_statistical_execution=False, alignment_or_gain_applied=False,
                   gate_eligible=False, scope='Raw sidecar diagnostics only; no score changes or scientific verdict')
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job')
    verify(parser.parse_args().job)
