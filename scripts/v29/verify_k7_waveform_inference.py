"""Verify K7a scale metadata and registry; no audio or numerical recomputation."""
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
from k7_scale_plan import scale_plan
from src.v25.toolkit.registry import import_manifest


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--scale-part', type=int, choices=range(3), required=True)
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    target = Path('outputs/v29/provenance') / f'k7_waveform_scale_p{args.scale_part}_inference_verified.json'
    assert not target.exists(), 'Preserve the existing independent receipt'
    folder = Path('outputs/v25/jobs') / f'v26-k7-inference-scale-p{args.scale_part}-r1'
    manifest_path = folder / 'manifest.json'
    manifest = read(manifest_path)
    result_path = folder / 'collected/stitch-inference/result.json'
    result = read(result_path)
    bundle = unpack(folder / 'run.py')
    spec = bundle['spec']
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert sha(folder / 'run.py') == manifest['script_sha256']
    committed = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(committed).hexdigest() == manifest['script_sha256']
    assert {n: hashlib.sha256(v.encode()).hexdigest() for n, v in bundle['files'].items()} == manifest['source_hashes']
    pilot_folder = Path('outputs/v25/jobs/v26-k7-inference-pilot-r1')
    pilot_manifest = read(pilot_folder / 'manifest.json')
    pilot_path = pilot_folder / 'collected/stitch-inference/result.json'
    pilot = read(pilot_path)
    pilot_proof = read('outputs/v29/provenance/k7_waveform_inference_verified.json')
    assert sha(pilot_path) == pilot_proof['result_sha256']
    assert {k: v for k, v in manifest['source_hashes'].items() if k != 'k7_scale_plan.py'} == pilot_manifest['source_hashes']
    for pin in manifest['inputs']:
        path = Path(pin['ref'])
        assert sha(path) == pin['sha256'], str(path)
    for pin in manifest['outputs']:
        path = Path(pin['path'])
        assert sha(path) == pin['sha256'] and path.stat().st_size == pin['bytes'], str(path)
    cp = Path('outputs/v26/cohorts/k7_train64.json')
    cohort = read(cp)
    gp = Path('outputs/v25/jobs/v26-k7-aggregate-pilot-r1/collected/stitch-aggregate/result.json')
    gate = read(gp)
    gate_proof = read('outputs/v29/provenance/k7_pilot_aggregate_verified.json')
    assert gate_proof['result_sha256'] == sha(gp) and gate_proof['decision'] == gate['decision']
    plan = scale_plan(cohort, gate, args.scale_part)
    assert result['plan'] == spec['plan'] == plan
    assert result['pilot_gate_sha256'] == spec['pilot_gate_sha256'] == sha(gp)
    assert result['status'] == 'COMPLETE_K7_WAVEFORM_SCALE_PART_INFERENCE'
    assert result['item'] == 'k7' and result['phase'] == 'scale' and result['scale_part'] == args.scale_part
    assert result['source_ids'] == spec['source_ids'] == manifest['source_ids'] == plan['source_ids']
    assert result['n_sources'] == len(plan['source_ids']) == 16
    assert result['cohort_sha256'] == spec['cohort_sha256'] == sha(cp)
    stage = Path(f'outputs/v25/jobs/v26-k7-stage-scale-p{args.scale_part}-r1/collected/fresh-stage/result.json')
    assert result['stage_sha256'] == spec['stage_sha256'] == sha(stage)
    assert result['prerequisite_results'] == spec['prerequisite_results']
    assert result['official_split'] == 'train' and result['training_steps'] == 0
    assert result['natural_contiguous_90s'] is False and result['quality_verdict'] == 'NOT_SCORED'
    runtime = read(folder / 'collected/runtime-lock.json')
    assert runtime['metric_calls'] == 0 and runtime['setup_verified']
    identities = result['identity_checks']
    assert len(identities) == 2 and {p['worker'] for p in identities} == {0, 1}
    expected_runs = set()
    for proof in identities:
        assert proof['all_pass'] and proof['max_abs_difference'] == 0.0
        assert proof['source_id'] == plan['source_ids'][proof['worker']]
        assert len(proof['run_ids']) == 2
        assert read(result_path.parent / f'identity-worker{proof["worker"]}.json') == proof
        expected_runs.update(proof['run_ids'])
    rows = {r['source_id']: r for r in result['rows']}
    assert len(rows) == len(result['rows']) == 16 and set(rows) == set(plan['source_ids'])
    assert plan['arms'] == ['L10', 'N10'], 'Use the frozen K7a pilot choice'
    audio_pins = 0
    for sid, row in rows.items():
        assert read(result_path.parent / 'records' / (sid + '.json')) == row
        assert row['common_frames'] == 3966960 and row['original_frames'] == 3969000
        assert row['natural_contiguous_90s'] is False and row['artificial_splices_s'] == [30, 60]
        assert row['excluded_splice_intervals_s'] == [[29, 31], [59, 61]]
        assert row['item_ids'] == [p['id'] for p in cohort['long_proxy_rows'] if p['source_id'] == sid]
        assert set(row['arms']) == set(plan['arms'])
        pins = {p['path']: p for p in row['files']}
        wanted = {f'audio/{sid}/{a}.wav' for a in ['C', 'X', 'L10', 'N10']}
        wanted.update(f'audio/{sid}/L10-chunks/chunk_{i}.wav' for i in range(4))
        assert set(pins) == wanted and len(pins) == len(row['files']) == 8
        assert all(len(p['sha256']) == 64 and p['bytes'] > 0 for p in pins.values())
        audio_pins += len(pins)
        for arm, value in row['arms'].items():
            record = value['record']
            assert value['sha256'] == pins[value['file']]['sha256']
            assert record['config'] == pilot['rows'][0]['arms'][arm]['record']['config']
            assert record['arm'] == record['variant'] == arm and record['source_id'] == sid
            assert record['starts'] == [0, 882000, 1764000, 2646000]
            assert record['n_chunks'] == 4 and record['decoded_frames'] == [1320960] * 4
            assert record['valid_support'] == [0, 3966960]
            assert record['input_frames'] == record['output_frames'] == 3969000
            assert record['output_stats']['dtype'] == 'torch.float32' and record['output_stats']['nonfinite'] == 0
            assert record['method_restored'] and record['geometry_restored']
            assert record['overlap_s'] == 10 and record['carry_encode_frames'] == 441000
            assert record['carry_enabled'] == (arm == 'L10')
            assert record['carry_encode_overhead_retained_when_off'] == (arm == 'N10')
            expected_runs.add(record['run_id'])
    registry = result_path.parent / 'RUN_REGISTRY.csv'
    assert sha(registry) == result['registry_sha256']
    with registry.open() as stream:
        incoming_rows = list(csv.DictReader(stream))
    incoming = {r['run_id']: r for r in incoming_rows}
    assert len(incoming) == len(incoming_rows) == len(expected_runs) == 36
    assert set(incoming) == expected_runs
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
        manifest_sha256=sha(manifest_path), result_sha256=sha(result_path), source_hashes=manifest['source_hashes'],
        cohort_sha256=sha(cp), submission_commit=manifest['submission_commit'], output_hashes=len(manifest['outputs']),
        remote_audio_metadata_pins=audio_pins, audio_downloaded=False, n_sources=16, arms=plan['arms'],
        exact_gpu_identities=2, registry_rows=len(found), registry_import_verified=True, wall_s=result['wall_s'],
        scientific_compute_local=False, quality_verdict='NOT_SCORED',
        row_order='keyed bijection; frozen declared source_ids order')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(target), output_hashes=len(manifest['outputs']), registry_rows=len(found))))


if __name__ == '__main__':
    main()
