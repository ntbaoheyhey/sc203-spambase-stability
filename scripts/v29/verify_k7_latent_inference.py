"""Verify collected K7b pilot metadata; no waveform, metric or model execution."""
import argparse
import csv
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v28', '.']
from prepare_t0 import unpack
from src.v25.toolkit.registry import import_manifest


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale-part', type=int, choices=range(3))
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    phase = 'pilot' if args.scale_part is None else f'scale-p{args.scale_part}'
    folder = Path('outputs/v25/jobs') / ('v26-k7-latent-inference-' + phase + '-r1')
    manifest_path = folder / 'manifest.json'
    manifest = read(manifest_path)
    result_path = folder / 'collected/latent-inference/result.json'
    result = read(result_path)
    bundle = unpack(folder / 'run.py')
    spec = bundle['spec']
    cohort_path = Path('outputs/v26/cohorts/k7_train64.json')
    cohort = read(cohort_path)
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert manifest['script_sha256'] == sha(folder / 'run.py')
    committed = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(committed).hexdigest() == manifest['script_sha256']
    assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in bundle['files'].items()} == manifest['source_hashes']
    assert result['source_hashes'] == spec['source_hashes'] == manifest['source_hashes']
    for pin in manifest['inputs']:
        assert sha(pin['ref']) == pin['sha256'], pin['ref']
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
        assert Path(pin['path']).stat().st_size == pin['bytes']
    fixture = read('outputs/v25/jobs/v26-k7-latent-tests-r1/manifest.json')
    assert manifest['source_hashes']['k7_latent_adapter.py'] == fixture['source_hashes']['k7_latent_adapter.py']
    waveform = read('outputs/v25/jobs/v26-k7-inference-pilot-r1/manifest.json')
    for name in ['core.py', 'model.py', 'utils.py', 'configs/tangoflux_config.yaml']:
        assert manifest['source_hashes'][name] == waveform['source_hashes'][name]
    expected_ids = cohort['pilot_source_ids']
    status = 'COMPLETE_K7_LATENT_PILOT_INFERENCE'
    stage_job = 'v26-k7-stage-long-proxy-r2'
    if args.scale_part is not None:
        from k7_scale_plan import scale_plan
        gp = Path('outputs/v25/jobs/v26-k7-latent-aggregate-pilot-r1/collected/latent-aggregate/result.json')
        plan = scale_plan(cohort, read(gp), args.scale_part)
        expected_ids = plan['source_ids']; status = 'COMPLETE_K7_LATENT_SCALE_PART_INFERENCE'
        stage_job = f'v26-k7-stage-scale-p{args.scale_part}-r1'
        assert result['plan'] == spec['plan'] == plan and result['pilot_gate_sha256'] == sha(gp)
        assert result['scale_part'] == args.scale_part
        prior = read('outputs/v25/jobs/v26-k7-latent-inference-pilot-r1/manifest.json')
        assert {k: v for k, v in manifest['source_hashes'].items() if k != 'k7_scale_plan.py'} == prior['source_hashes']
    assert result['status'] == status and result['item'] == 'k7b'
    assert result['n_sources'] == 16 and result['phase'] == ('pilot' if args.scale_part is None else 'scale')
    assert result['source_ids'] == manifest['source_ids'] == spec['source_ids'] == expected_ids
    assert result['cohort_sha256'] == spec['cohort_sha256'] == sha(cohort_path)
    assert result['stage_sha256'] == spec['stage_sha256'] == sha(Path('outputs/v25/jobs') / stage_job / 'collected/fresh-stage/result.json')
    assert result['official_split'] == 'train' and result['training_steps'] == 0
    assert result['natural_contiguous_90s'] is False and result['quality_verdict'] == 'NOT_SCORED'
    proofs = result['identity_checks']
    assert len(proofs) == 2 and {p['worker'] for p in proofs} == {0, 1}
    for proof in proofs:
        assert proof['all_pass'] and proof['per_window_equal'] == [True] * 4
        assert proof['max_abs_differences'] == [0.0] * 4
        assert proof['direct']['nfe'] == proof['adapted']['nfe'] == 40
        assert proof['adapter_source_sha256'] == manifest['source_hashes']['k7_latent_adapter.py']
    rows = {r['source_id']: r for r in result['rows']}
    assert len(rows) == len(result['rows']) == 16 and set(rows) == set(result['source_ids'])
    expected_runs = {p['run_id'] for p in proofs}
    audio_pins = 0
    for sid, row in rows.items():
        assert row['common_frames'] == 3966960 and row['original_frames'] == 3969000
        assert row['natural_contiguous_90s'] is False and set(row['arms']) == {'W_grid', 'L_grid'}
        assert row['item_ids'] == [p['id'] for p in cohort['long_proxy_rows'] if p['source_id'] == sid]
        pins = {p['path']: p for p in row['files']}
        assert len(pins) == len(row['files']) == 4
        assert set(pins) == {f'audio/{sid}/{a}.wav' for a in ['C', 'X', 'W_grid', 'L_grid']}
        assert all(len(p['sha256']) == 64 for p in pins.values())
        audio_pins += len(pins)
        for arm, value in row['arms'].items():
            record = value['record']
            assert value['sha256'] == pins[value['file']]['sha256']
            assert record['arm'] == arm and record['initial_hashes'] == row['initialization']['initial_hashes']
            assert record['valid_support'] == [0, 3969000] and record['common_scoring_support'] == [0, 3966960]
            assert record['output_stats']['dtype'] == 'torch.float32' and record['output_stats']['nonfinite'] == 0
            assert record['audio_reference'] == 'zero at all windows' and record['duration_token'] == 30
            assert record['flow']['nfe'] == 40 and record['flow']['counter_restored']
            expected_runs.add(record['run_id'])
        assert row['arms']['W_grid']['record']['flow'] == row['arms']['L_grid']['record']['flow']
    registry = result_path.parent / 'RUN_REGISTRY.csv'
    assert sha(registry) == result['registry_sha256']
    with registry.open() as stream:
        incoming_rows = list(csv.DictReader(stream))
    incoming = {r['run_id']: r for r in incoming_rows}
    assert len(incoming) == len(incoming_rows) == 34 and set(incoming) == expected_runs
    import_manifest(manifest_path, Path('outputs/v25/RUN_REGISTRY.csv'))
    found = {}
    with Path('outputs/v25/RUN_REGISTRY.csv').open() as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        for pin in read('outputs/v25/RUN_REGISTRY.index.json')['files']:
            with Path(pin['path']).open() as stream:
                matches = [r for r in csv.DictReader(stream) if r['job'] == folder.name]
            if matches:
                assert sha(pin['path']) == pin['sha256']
                for row in matches:
                    assert row['run_id'] not in found
                    found[row['run_id']] = row
    assert found == incoming
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), ref=manifest['kernel_ref'],
        manifest_sha256=sha(manifest_path), result_sha256=sha(result_path),
        source_hashes=manifest['source_hashes'], cohort_sha256=sha(cohort_path),
        submission_commit=manifest['submission_commit'], output_hashes=len(manifest['outputs']),
        remote_audio_metadata_pins=audio_pins, audio_downloaded=False, n_sources=16,
        arms=['W_grid', 'L_grid'], exact_gpu_identities=2, registry_rows=len(found),
        registry_import_verified=True, wall_s=result['wall_s'], scientific_compute_local=False,
        quality_verdict='NOT_SCORED', row_order='keyed bijection; frozen declared source_ids order')
    name = 'k7_latent_inference_verified.json' if args.scale_part is None else f'k7_latent_scale_p{args.scale_part}_inference_verified.json'
    target = Path('outputs/v29/provenance') / name
    assert not target.exists(), 'Preserve the prior verification receipt'
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
