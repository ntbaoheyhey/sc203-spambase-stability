"""Bind separate vocal scores and recorded controls to their immutable package."""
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
    m = json.loads((folder / 'manifest.json').read_text())
    assert m['status'] == 'COMPLETE' and m['private_verified']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for path, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][path]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + path]) == source.encode()
    for pin in m['outputs']:
        value = Path(pin['path']).read_bytes()
        assert len(value) == pin['bytes'] and sha(value) == pin['sha256']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['pq_clap_model_calls'] == 0 and result['gate_eligible'] is False
    for key in ['request_sha256', 'split_lock_sha256', 'source_hashes', 'vocal_pin_sha256']:
        assert result[key] == spec[key]
    serial = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
    assert sha(serial) == result['rows_sha256']
    expected = {(item['row_id'], arm): item for item in spec['items'] for arm in spec['candidate_arms']}
    actual = {(row['row_id'], row['arm']): row for row in result['rows']}
    assert len(actual) == len(result['rows']) == result['n_score_rows'] == result['n_score_rows_requested'] == len(expected)
    assert actual.keys() == expected.keys()
    for key, row in actual.items():
        item = expected[key]
        for field in ['source_id', 'row_id', 'split', 'types', 'groups', 'vocal_label', 'reference_record']:
            assert row[field] == item[field]
        for field in ['request_sha256', 'split_lock_sha256', 'source_hashes']:
            assert row[field] == spec[field]
        assert row['split'] == 'DEV_FIT' and row['audio_pins'] == item['arms']
        assert row['score_support'] == [0, 1320960] and row['gate_eligible'] is False
        assert row['separate_process_from_pq_clap'] is True
        vocal = row['vocal']
        assert vocal['pin'] == spec['vocal_pin'] and vocal['extractor'] == result['settings']
        assert vocal['reference_kind'] == 'separator_pseudo_reference' and vocal['separation_support'] == [0, 1320960]
        assert vocal['status'] == vocal['mmsnr']['status']
        assert vocal['mmsnr']['metric'] == 'msrkit_mmsnr_48k'
        for role in ['clean', 'candidate']:
            assert len(vocal[role + '_vocal_pcm_sha256']) == 64
            assert vocal[role + '_separation']['native_vocal_unchanged'] is True
    settings = result['settings']
    for key, value in dict(model='htdemucs', seed=20261118, shifts=0, tf32=False,
                           precision='float32', segment_seconds=[7.8], output_clamp=False,
                           split=True, overlap=0.25, cudnn_benchmark=False).items():
        assert settings[key] == value
    controls = {c['name']: c for c in result['controls']}
    if spec.get('controls_row_id'):
        assert len(controls) == len(result['controls']) == 4
        repeat = controls['separator_repeatability']
        assert repeat['row_id'] == spec['controls_row_id'] and repeat['status'] == 'PASS'
        assert repeat['maximum_absolute_delta'] <= repeat['tolerance'] == 1e-6
        silence = controls['silent_reference_missingness']
        assert silence['status'] == 'PASS' and silence['score']['value'] is None
        assert silence['score']['status'] == 'UNDEFINED_SILENT_REFERENCE'
        noise = controls['nested_gaussian_stem_noise']
        assert noise['status'] == 'PASS' and noise['seed'] == 20261120
        assert noise['identity']['value'] > noise['low']['value'] > noise['high']['value']
        assert controls['50Hz_ring_modulated_mixture']['status'] == 'DIAGNOSTIC_ONLY'
    else:
        assert not controls
    receipt = dict(status='VERIFIED_BOUND_VOCAL_ROWS', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=m['kernel_ref'], version=m['version'], submission_commit=m['submission_commit'],
                   result_sha256=sha(path.read_bytes()), n_rows=len(actual),
                   n_sources=len({r['source_id'] for r in result['rows']}), controls={k: v['status'] for k, v in controls.items()},
                   rows_sha256=result['rows_sha256'], vocal_pin_sha256=spec['vocal_pin_sha256'],
                   worker_wall_s=result['wall_s'], reference_kind='separator_pseudo_reference',
                   human_label_auc=None, gate_eligible=False, local_audio_or_tensor_read=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    verify(parser.parse_args().job)
