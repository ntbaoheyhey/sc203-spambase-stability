"""Verify H2-Q identities and collected hashes; no local numerical execution."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('job'); args = parser.parse_args()
    assert args.job.startswith('v30-h2-length-')
    folder = Path('outputs/v25/jobs') / args.job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert manifest['study'] == 'H2' and manifest['new_test_compute'] is False
    assert manifest['account'] == 'aajayagh'
    assert sha(folder / 'run.py') == manifest['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert all(hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
               for name, source in bundle['files'].items())
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
    path = folder / 'collected' / manifest['result_path']; result = json.loads(path.read_text())
    assert any(pin['path'] == str(path) and pin['sha256'] == sha(path) for pin in manifest['outputs'])
    for key in ['source_ids', 'source_hashes', 'cohort_sha256', 'prereg_sha256']:
        assert result[key] == spec[key]
    assert result['official_split'] == 'train'
    assert result.get('test_accessed', result.get('fresh_test_accessed')) is False
    assert result['n_sources'] == len(manifest['source_ids'])
    if manifest['phase'] == 'inference':
        assert result['status'] == 'COMPLETE_H2_LENGTH_INFERENCE'
        assert result['length_frames'] == spec['length_frames']
        assert result['reused_inference'] == spec['reused_inference']
        assert result['repeated_30s_calls'] == 0 and result['new_executions_per_source'] == 8
        assert result['training_steps'] == 0 and result['alias_lengths'] == ['10', '20']
        assert [row['source_id'] for row in result['rows']] == spec['source_ids']
        for row in result['rows']:
            assert set(row['lengths']) == set(spec['length_frames'])
            for label, frames in spec['length_frames'].items():
                length = row['lengths'][label]
                assert length['input_frames'] == frames
                assert length['common_frames'] == min(frames, 1320960)
                assert set(length['arms']) == {'S_off', 'S_on'}
                assert length['control_alias'] == (label in ['10', '20'])
                assert length['reused_30s'] == (label == '30')
                for arm, pin in length['arms'].items():
                    assert pin['frames'] == frames and len(pin['sha256']) == 64
                    assert pin['reused'] == (label == '30')
                    if label == '30':
                        assert pin['source_ref'] == spec['reused_inference']['kernel_ref']
                    else:
                        assert pin['source_ref'] == manifest['kernel_ref']
                        assert pin['record']['starts'] == length['plans'][arm]
                        assert pin['record']['output_frames'] == frames
                if label in ['10', '20']:
                    off, on = length['arms']['S_off'], length['arms']['S_on']
                    assert off['alias_of'] == 'S_on' and {k: off[k] for k in on} == on
                    assert length['plans'] == {'S_off': [0], 'S_on': [0]}
                else:
                    assert length['plans'] == {'S_off': [0, 882000], 'S_on': [0]}
    elif manifest['phase'] == 'scoring':
        assert result['status'] == 'COMPLETE_H2_LENGTH_SCORE'
        assert result['scoring_profile'] == 'decision' and result['new_inference_calls'] == 0
        for key in ['length_label', 'support_frames', 'support_id', 'arms']:
            assert result[key] == spec[key]
        assert len(manifest['source_ids']) == 4
    elif manifest['phase'] == 'aggregate':
        assert result['status'] == 'COMPLETE_H2_LENGTH_AGGREGATE'
        assert result['seed'] == 20261119 and result['bootstrap_draws'] == 10000
        assert len(manifest['source_ids']) == 16
    else:
        raise AssertionError(manifest['phase'])
    target = Path('outputs/v30/provenance') / (args.job + '_verified.json')
    assert not target.exists(), 'Do not rerun a completed verifier'
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_H2_LENGTH_METADATA',
        job=args.job, kernel_ref=manifest['kernel_ref'], result_path=str(path), result_sha256=sha(path),
        output_hashes_checked=len(manifest['outputs']), submission_commit=manifest['submission_commit'],
        model_calls_local=0, metric_calls_local=0, bootstrap_calls_local=0)
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__': main()
