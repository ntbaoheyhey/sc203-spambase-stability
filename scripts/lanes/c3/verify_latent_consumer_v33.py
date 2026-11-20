"""Verify remotely measured file/PCM/tensor receipts without local arrays."""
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
    m = json.loads((folder / 'manifest.json').read_text()); assert m['status'] == 'COMPLETE' and m['private_verified']
    raw = (folder / 'run.py').read_bytes(); assert sha(raw) == m['script_sha256']
    assert subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')]) == raw
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'BLOB' for target in node.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob))); spec = payload['spec']
    for name, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name]) == source.encode()
    for output in m['outputs']:
        data = Path(output['path']).read_bytes(); assert sha(data) == output['sha256'] and len(data) == output['bytes']
    path = folder / 'collected' / m['result_path']; result = json.loads(path.read_text())
    assert result['status'] == 'PASS' and not result['failures']
    for key in ['input_result', 'split_lock_sha256', 'contract_sha256', 'source_hashes', 'canonical_offset']:
        assert result[key] == spec[key]
    assert result['model_calls'] == result['metric_calls'] == result['gpu_calls'] == 0
    assert result['waveform_changes'] is False and result['gate_eligible'] is False
    assert result['local_audio_or_tensor_read'] is False and result['consumer_account'] == spec['account']
    expected = {row['row_id']: row for row in spec['record_pins']}
    actual = {row['row_id']: row for row in result['receipts']}
    assert len(actual) == len(result['receipts']) == result['n_items'] == result['n_requested'] == len(expected) == 196
    assert actual.keys() == expected.keys()
    source_root = Path('outputs/lanes/c3/jobs/c3-v33-latent-fit-p001-r2/collected/c3-v33-latents/items')
    for row_id, row in actual.items():
        pin = expected[row_id]; record_path = source_root / row_id / 'record.json'
        assert sha(record_path.read_bytes()) == pin['record_sha256'] == row['record_sha256']
        record = json.loads(record_path.read_text()); files = {file['name']: file for file in record['files']}
        assert row['source_id'] == pin['source_id'] and row['status'] == 'PASS' and row['n_files_verified'] == len(files)
        assert row['starts'] == [0, 880640] and row['valid_samples'] == [1320960, 442360]
        assert set(row['tensors']) == {'z_hat', 'z_x'}
        for tensor in row['tensors'].values():
            assert tensor['shape'] == [2, 64, 645] and tensor['dtype'] == 'float32' and tensor['finite'] is True
            assert len(tensor['sha256_float32']) == 64
        expected_arms = {'C', 'X', 'S', 'S_FLOAT', 'Cv_FLOAT'}
        if 'S_author_reference.wav' in files:
            expected_arms.add('S_AUTHOR_REFERENCE')
        assert set(row['arms']) == expected_arms
        for arm, audio in row['arms'].items():
            assert audio['sha256'] == files[Path(audio['path']).name]['sha256']
            assert audio['frames'] == 1323000 and audio['channels'] == 2 and audio['sample_rate'] == 44100
            assert audio['scoring_support'] == [0, 1320960]
            assert audio['subtype'] == ('PCM_16' if arm in {'C', 'X', 'S', 'S_AUTHOR_REFERENCE'} else 'FLOAT')
            assert len(audio['pcm_float32_sha256']) == 64
            if arm in {'C', 'X'}:
                assert audio['pcm_float32_sha256'] == record[arm + '_pcm_float32_sha256']
    assert result['n_sources'] == len({row['source_id'] for row in actual.values()})
    receipt = dict(status='VERIFIED_BOUND_LATENT_CONSUMER', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=m['kernel_ref'], version=m['version'], submission_commit=m['submission_commit'],
                   result_sha256=sha(path.read_bytes()), input_result=spec['input_result'],
                   n_items=result['n_items'], n_sources=result['n_sources'], canonical_offset=spec['canonical_offset'],
                   files_verified=sum(row['n_files_verified'] for row in actual.values()),
                   waveform_pcm_checks=sum(len(row['arms']) for row in actual.values()),
                   tensor_array_checks=sum(len(row['tensors']) for row in actual.values()),
                   consumer_account=spec['account'], runtime=result['runtime'], worker_wall_s=result['wall_s'],
                   model_or_metric_calls=0, local_audio_or_tensor_read=False, gate_eligible=False,
                   scope='File/PCM/tensor integrity and geometry; model regeneration and metric equivalence not tested')
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n'); print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job'); verify(parser.parse_args().job)
