"""Verify one collected BLEND/M1 shard using receipts only, never local audio."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import ROOT, check_local
from package_c4 import unpack
from verify_job import verify
from v33_c3_delivery import validate_c3_delivery
from src.lanes.c4.baselines.v33_contract import canonical_hash, validate_fit


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--shard', type=int, required=True)
    args = parser.parse_args()
    assert 2 <= args.shard <= 8
    check_local(ROOT)
    folder = Path(f'outputs/lanes/c4/jobs/c4-v33-blend_m1-p{args.shard:03}-r1')
    target = Path(f'outputs/lanes/c4/provenance/blend_m1_p{args.shard:03}_coverage_v33.json')
    assert not target.exists(), 'Preserve previous coverage verification'
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest.get('end_utc')
    proof = verify(folder)
    payload = unpack(folder / 'run.py')
    fit = validate_fit(payload['spec']['input_manifest'])
    cohort = validate_c3_delivery(fit, 'BLEND_M1', args.shard)
    result_path = folder / 'collected' / manifest['result_path']
    result = json.loads(result_path.read_text())
    assert result['all_pass'] and result['status'] == 'COMPLETE_C4_V33_FIT'
    assert result['split'] == 'DEV_FIT' and result['n_sources'] == 4 and result['n_pairs'] == 28
    assert result['clean_waveform_reads'] == result['metric_calls'] == result['gpu_h'] == 0
    assert result['input_manifest_sha256'] == canonical_hash(fit)
    original = json.loads(Path('outputs/lanes/c4/jobs/c4-v33-blend_m1-p001-r1/manifest.json').read_text())
    assert result['source_hashes'] == manifest['source_hashes'] == original['source_hashes']
    assert [r['pair_id'] for r in result['rows']] == [r['pair_id'] for r in fit['rows']]
    labels = {*(f'BLEND_{a:02}' for a in range(11)), 'M1'}
    bindings = []
    for row, item in zip(result['rows'], fit['rows']):
        for key in ['pair_id', 'source_id', 'degradations', 'prompt', 'seed']:
            assert row[key] == item[key]
        assert row['inputs'] == item['inputs'] and row['scoring_support'] == [0, 1320960]
        assert set(row['outputs']) == labels
        assert row['m1']['fixed_config'] == dict(steps=40, loudness_weight=0.1, envelope_weight=0.1, learning_rate=0.05)
        for label, output in row['outputs'].items():
            assert output['frames'] == 1320960 and output['channels'] == 2 and output['sample_rate'] == 44100
            assert output['subtype'] == 'FLOAT' and output['scoring_support'] == [0, 1320960]
            assert output['path'] == 'c4-v33-fit/' + row['pair_id'] + '/' + label + '.wav'
            assert len(output['sha256']) == len(output['pcm_float32_sha256']) == 64
        for label in ['BLEND_00', 'BLEND_10']:
            assert row['outputs'][label]['pcm_float32_sha256'] == row['endpoint_prefix_pcm_sha256'][label]
        bindings.append(dict(pair_id=row['pair_id'], source_id=row['source_id'],
            endpoint_prefix_pcm_sha256=row['endpoint_prefix_pcm_sha256'],
            row_sha256=hashlib.sha256(json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()))
    coverage = dict(utc=datetime.now(timezone.utc).isoformat(), kernel_ref=proof['kernel_ref'],
        version=proof['version'], private_verified=True, submission_commit=proof['submission_commit'],
        script_sha256=proof['script_sha256'], result_sha256=sha(result_path), cohort=cohort,
        n_pairs=28, n_sources=4, n_outputs=336, endpoint_prefix_bindings=56,
        row_bindings=bindings, unchanged_scientific_sources_from_shard1=True,
        source_hashes=result['source_hashes'], m1_steps=40, m1_learning_rate=0.05,
        alpha_tenths=list(range(11)), metric_calls=0, clean_waveform_reads=0,
        local_audio_reads=0, local_numerical_execution=False, gate_eligible=False)
    target.write_text(json.dumps(coverage, indent=2) + '\n')
    print(json.dumps({k: coverage[k] for k in ['kernel_ref', 'n_pairs', 'n_sources', 'n_outputs', 'result_sha256']}))


if __name__ == '__main__':
    main()
