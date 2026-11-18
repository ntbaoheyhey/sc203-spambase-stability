"""Verify collected AudioSR cost metadata; no local audio/model/metric compute."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, 'scripts/v25')
from prepare_t0 import unpack


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('job', nargs='?', default='v26-generality-audiosr-cost-r1')
    args = parser.parse_args()
    assert args.job.startswith('v26-generality-audiosr-cost-')
    folder = Path('outputs/v25/jobs') / args.job
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] in ['COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED']
    assert manifest['end_utc'], 'Collect terminal metadata first'
    assert sha(folder / 'run.py') == manifest['script_sha256']
    committed = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(committed).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert spec['source_hashes'] == manifest['source_hashes']
    for name, source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
    for pin in manifest['inputs']:
        assert sha(pin['ref']) == pin['sha256'], pin['ref']
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
    result_path = folder / 'collected' / manifest['result_path']
    assert any(p['path'] == str(result_path) for p in manifest['outputs'])
    result = read(result_path); base = result_path.parent
    assert result['source_hashes'] == spec['source_hashes']
    assert result['environment_result_sha256'] == spec['environment_result_sha256']
    assert result['metric_calls'] == 0 and result['official_test_accessed'] is False
    assert result['quality_verdict'] == 'NOT_MEASURED'
    for pin in result['files']:
        assert sha(base / pin['path']) == pin['sha256']
        assert (base / pin['path']).stat().st_size == pin['bytes']
    registry = base / 'RUN_REGISTRY.csv'
    assert sha(registry) == result['registry_sha256']
    with registry.open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 1
    row = rows[0]; details = json.loads(row['other_params_json'])
    assert row['job'] == args.job and row['account'] == manifest['account']
    assert row['code_commit'] == manifest['code_commit'] == spec['code_commit']
    assert details['model_calls'] == result['model_calls'] and details['metric_calls'] == 0
    assert details['settings'] == spec['settings'] and details['quality_measured'] is False
    assert details['allocated_gpu_count'] == 2 and details['model_gpu_indices'] == [0]
    assert float(row['wall_s']) == result['wall_s'] and float(row['gpu_h']) == result['gpu_h']
    model = result.get('model_result')
    status = 'VERIFIED_INFRASTRUCTURE_FAILURE'
    if result['status'] == 'COMPLETE_AUDIOSR_COST_PROBE':
        assert manifest['status'] == 'COMPLETE' and result['child_returncode'] == 0
        assert result['archive_verified'] == spec['environment_archive']
        assert result['upstream_source_hashes_verified'] == len(spec['upstream_file_hashes'])
        assert result['input_download']['sha256'] == spec['source']['X_flac_sha256']
        assert result['checkpoint_download']['sha256'] == spec['checkpoint']['sha256']
        assert result['checkpoint_download']['bytes'] == spec['checkpoint']['bytes']
        assert model['source_id'] == spec['source']['source_id'] == '1430325'
        assert model['settings'] == spec['settings']
        assert model['source_commit'] == spec['source_commit']
        assert model['model_calls'] == result['model_calls'] and model['metric_calls'] == 0
        assert model['feasibility'] in ['PASS_LOCKED_COST_GATE', 'NOT_CHEAP_AT_LOCKED_SETTINGS']
        if model.get('error', {}).get('type') == 'OutOfMemoryError':
            assert model['feasibility'] == 'NOT_CHEAP_AT_LOCKED_SETTINGS'
        else:
            assert model['model_calls'] == 1
            assert model['state_keys'] == [dict(missing=[], unexpected=[])]
            runtime = model['runtime']
            assert runtime['torch'] == '2.1.2+cu118' and runtime['torchaudio'] == '2.1.2+cu118'
            assert runtime['numpy'] == '1.23.5' and 'T4' in runtime['device']
            assert runtime['cudnn_deterministic'] and runtime['cudnn_benchmark']
            assert not runtime['cudnn_allow_tf32'] and not runtime['matmul_allow_tf32']
            assert runtime['float32_matmul_precision'] == 'highest'
            audio = model['audio_output']
            assert (audio['sample_rate'], audio['frames'], audio['channels'], audio['subtype']) == (48000, 720000, 1, 'FLOAT')
            gate = model['cheap_gate']
            assert gate['first_chunk_wall_le_180s'] == (model['first_chunk_wall_s'] <= 180)
            assert gate['peak_reserved_le_14GiB'] == (max(model['peak_reserved_bytes'], model['load_peak_reserved_bytes']) <= 14 * 1024**3)
            assert gate['finite_float32_full_chunk'] and gate['complete_checkpoint_state']
            assert gate['all_pass'] == all(value for name, value in gate.items() if name != 'all_pass')
            assert (model['feasibility'] == 'PASS_LOCKED_COST_GATE') == gate['all_pass']
        status = model['feasibility']
    else:
        assert result['status'].startswith('ERROR') and result.get('error')
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status=status,
        job=args.job, ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        result_sha256=sha(result_path), output_hashes=len(manifest['outputs']),
        result_file_hashes=len(result['files']), registry_rows=1, model_result=model,
        worker_wall_s=result['wall_s'], worker_dual_t4_gpu_h=result['gpu_h'],
        resource_scope='Worker wall x2; excludes Kaggle platform startup and queue time.',
        archive_checkpoint_audio_validation='Worker hash receipts verified; binary bytes remain on Kaggle.',
        scientific_compute_local=False, quality_measured=False,
        separate_quality_prereg_required=(status == 'PASS_LOCKED_COST_GATE'))
    output = Path('outputs/v29/provenance') / (args.job + '_verified.json')
    assert not output.exists(), 'Keep the existing independent receipt'
    output.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(output), status=status, output_hashes=receipt['output_hashes'])))


if __name__ == '__main__':
    main()
