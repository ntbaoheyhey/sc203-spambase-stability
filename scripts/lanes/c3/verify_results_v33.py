"""Independently bind small Kaggle score/reload results to committed payloads."""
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
    for name, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == source.encode()
    for output in manifest['outputs']:
        data = Path(output['path']).read_bytes()
        assert len(data) == output['bytes'] and sha(data) == output['sha256']
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    assert result['split_lock_sha256'] == spec['split_lock_sha256']
    receipt = dict(verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                   submission_commit=manifest['submission_commit'], code_commit=spec['code_commit'],
                   result_sha256=sha(path.read_bytes()), local_audio_or_tensor_read=False,
                   worker_wall_s=result['wall_s'],
                   allocated_two_gpu_worker_hours=manifest.get('gpu_hours'),
                   session_gpu_hours='not measured by worker timer')
    if 'receipts' in result:
        assert result['status'] == 'PASS' and result['gate_eligible'] is False
        assert result['source_hashes'] == spec['source_hashes'] and result['contract_sha256'] == spec['contract_sha256']
        expected = {item['row_id']: item for item in spec['items']}
        actual = {row['row_id']: row for row in result['receipts']}
        assert len(actual) == len(result['receipts']) == result['n_items'] == len(expected)
        assert actual.keys() == expected.keys()
        anchors = {}
        for row_id, item in expected.items():
            anchors.setdefault(item['source_id'], row_id)
            row = actual[row_id]
            assert row['source_id'] == item['source_id']
            assert row['latent_record'] == item['latent_record'] and row['reference_record'] == item['reference_record']
            local_paths = [Path(pin['ref']) for pin in manifest['inputs']
                           if pin['ref'].endswith('/' + item['latent_record']['path'])
                           and pin['sha256'] == item['latent_record']['sha256']]
            assert len(local_paths) == 1
            raw = local_paths[0].read_bytes()
            assert sha(raw) == item['latent_record']['sha256']
            latent = json.loads(raw)
            assert row['n_files_verified'] == len(latent['files'])
            assert row['tensor_shape'] == [2, 64, 645] and row['tensor_dtype'] == 'float32'
            files = {file['name']: file for file in latent['files']}
            assert set(row['arms']) == {'C', 'X', 'S', 'Cv_FLOAT'}
            for arm, pin in row['arms'].items():
                assert pin['frames'] == 1323000 and pin['scoring_support'] == [0,1320960]
                assert pin['sha256'] == files[Path(pin['path']).name]['sha256']
                assert len(pin['pcm_float32_sha256']) == 64
                if arm in {'C', 'X'}:
                    assert pin['pcm_float32_sha256'] == latent[arm + '_pcm_float32_sha256']
            assert row['arms']['S']['subtype'] == 'PCM_16' and row['arms']['Cv_FLOAT']['subtype'] == 'FLOAT'
        controls = {(row['row_id'], row['arm']): row for row in result['controls']}
        assert set(controls) == {(row_id, arm) for row_id in anchors.values() for arm in ['S', 'Cv_FLOAT']}
        assert len(controls) == len(result['controls']) == result['n_prefix_controls']
        for row in controls.values():
            assert row['exact_all_score_fields'] and row['full'] == row['prefix']
            assert row['full_frames'] == 1323000 and row['prefix_frames'] == 1320960
            assert row['full']['api_version'] == 'c3-v33-devfit-v1.1'
            assert row['full']['gate_eligible'] is False and row['full']['profile'] == 'fast'
        assert result['n_sources'] == len(anchors)
        receipt.update(status='VERIFIED_REFERENCE_CHECKS', n_items=len(actual), n_sources=len(anchors),
                       n_files_verified=sum(row['n_files_verified'] for row in actual.values()),
                       n_pcm_pins=sum(len(row['arms']) for row in actual.values()),
                       n_prefix_controls=len(controls), exact_all_fast_score_fields=True,
                       consumer_account=manifest['account'],
                       scope='Kaggle same-owner file/tensor/PCM consumer plus numerical fast full/prefix equivalence; no full certification')
    elif 'rows' in result:
        assert result['status'] == 'COMPLETE' and not result['failures']
        assert result['profile'] == spec['profile'] and result['candidate_arms'] == spec['candidate_arms']
        assert result['request_sha256'] == spec['request_sha256']
        expected = {(item['row_id'], arm): item for item in spec['items'] for arm in spec['candidate_arms']}
        actual = {(row['row_id'], row['arm']): row for row in result['rows']}
        assert len(actual) == len(result['rows']) == result['n_score_rows'] == result['n_score_rows_requested'] == len(expected)
        assert actual.keys() == expected.keys()
        # Reconstruct the exact JSONL serialization used by the pinned worker.
        serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
        assert sha(serialized) == result['rows_sha256']
        identities = []
        for key, row in actual.items():
            item = expected[key]
            for field in ['source_id', 'row_id', 'split', 'types', 'groups', 'vocal_label']:
                assert row[field] == item[field]
            assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
            assert row['source_hashes'] == spec['source_hashes']
            assert row['split_lock_sha256'] == spec['split_lock_sha256']
            assert row['request_sha256'] == spec['request_sha256']
            assert row['sample_rate'] == 44100 and row['score_support'] == [0, 1320960]
            assert row['alignment'] == 'raw' and row['gain_fit'] is False and row['gate_eligible'] is False
            if row['arm'] == 'C':
                assert row['mel_ssim'] == 1 and row['kl'] == 0 and row['lsd']['value'] == 0
                identities.append(row['row_id'])
        assert result['n_sources'] == len({row['source_id'] for row in result['rows']})
        receipt.update(status='VERIFIED_BOUND_SCORE_ROWS', n_rows=len(actual), n_sources=result['n_sources'],
                       candidate_arms=spec['candidate_arms'], rows_sha256=result['rows_sha256'],
                       identity_controls=identities, gate_eligible=False,
                       scope='Independent exploratory DEV_FIT score rows with source/input/runtime bindings; statistical aggregation and full certification remain separate')
    else:
        assert result['status'] == 'PASS' and result['metric_calls'] == 0
        assert result['source_hashes'] == spec['source_hashes'] and result['contract_sha256'] == spec['contract_sha256']
        expected = {pin['row_id']: pin for pin in spec['records']}
        assert len(expected) == result['n_items'] == len(result['checks'])
        assert {row['row_id'] for row in result['checks']} == expected.keys()
        maxima = {}
        for row in result['checks']:
            assert row['status'] == 'PASS' and row['record_sha256'] == expected[row['row_id']]['sha256']
            assert row['latent_shape'] == [2, 64, 645] and row['latent_dtype'] == 'float32'
            assert row['n_files_verified'] >= 6
            assert set(row['deltas']) == {'S.wav', 'S_FLOAT.wav', 'Cv_FLOAT.wav'}
            for name, values in row['deltas'].items():
                delta = values['max_abs_delta']
                assert 0 <= delta <= 0.0001
                maxima[name] = max(maxima.get(name, 0), delta)
        assert result['runtime']['tf32_matmul'] is True and result['runtime']['tf32_cudnn'] is True
        receipt.update(status='VERIFIED_BOUND_RELOAD_CHECKS', n_items=result['n_items'],
                       n_files_verified=sum(row['n_files_verified'] for row in result['checks']),
                       maximum_absolute_delta=maxima, bitwise_reload_parity=False,
                       numerical_execution='Kaggle same-owner consumer job; independently checked metadata/source bindings',
                       scope='Saved file integrity and VAE re-decode; no scientific metric equivalence claim')
    destination = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    destination.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job')
    verify(parser.parse_args().job)
