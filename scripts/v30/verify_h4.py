"""Verify H4 production hashes and identities without executing numerical work."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25','scripts/v30']
from prepare_t0 import unpack
from package_h4 import sha


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('job'); args = parser.parse_args()
    assert args.job.startswith('v30-h4-')
    folder = Path('outputs/v25/jobs')/args.job; manifest = json.loads((folder/'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert manifest['study'] == 'H4' and manifest['account'] == 'hoangan269'
    assert manifest['new_test_compute'] is False and sha(folder/'run.py') == manifest['script_sha256']
    bundle = unpack(folder/'run.py'); spec = bundle['spec']
    for name,source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
    for pin in manifest['outputs']: assert sha(pin['path']) == pin['sha256']
    path = folder/'collected'/manifest['result_path']; result = json.loads(path.read_text())
    assert any(p['path'] == str(path) and p['sha256'] == sha(path) for p in manifest['outputs'])
    for key in ['source_ids','source_hashes','cohort_sha256','prereg_sha256','source_pin_sha256']:
        assert result[key] == spec[key]
    assert result['n_sources'] == len(manifest['source_ids'])
    assert result.get('test_accessed',result.get('fresh_test_accessed')) is False
    if manifest['phase'] == 'inference':
        assert result['status'] == 'COMPLETE_H4_INFERENCE' and result['n_sources'] == 16
        assert result['model_calls'] == 48
        assert result['new_first_chunk_calls'] == result['baseline_model_calls'] == result['metric_calls'] == result['bootstrap_calls'] == 0
        assert [r['source_id'] for r in result['rows']] == spec['source_ids']
        for row in result['rows']:
            assert set(row['arms']) == {'Z0','R1','R0'} and row['new_model_calls'] == 3
            assert len(row['baseline']['sha256']) == len(row['reused_first_chunk']['sha256']) == 64
            for arm,pin in row['arms'].items():
                rec = pin['record']; assert pin['frames'] == rec['output_frames'] == 1323000
                assert rec['common_frames'] == 1320960 and rec['starts'] == [0,882000]
                assert rec['model_calls'] == 1 and rec['new_first_chunk_calls'] == 0
                assert rec['carry_enabled'] == arm.endswith('1')
                assert rec['reused_first_chunk_sha256'] == row['reused_first_chunk']['sha256']
    elif manifest['phase'] == 'scoring':
        assert result['status'] == 'COMPLETE_H4_SCORE' and result['n_sources'] == 4
        assert result['arms'] == ['C','X','Z1','Z0','R1','R0']
        assert result['support_frames'] == 1320960 and result['scoring_profile'] == 'decision'
        assert result['new_inference_calls'] == 0
    else:
        assert manifest['phase'] == 'aggregate' and result['status'] == 'COMPLETE_H4_AGGREGATE'
        assert result['n_sources'] == 16 and result['seed'] == 20261119 and result['bootstrap_draws'] == 10000
        assert result['primary_family_size'] == 6 and set(result['decisions']) == {'P','C','I'}
        assert result['verdict'] in ['INCOMPLETE_MECHANISM','MECHANISM_SENSITIVITY_DETECTED','NO_RESOLVED_MECHANISM']
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_H4_METADATA',job=args.job,
        kernel_ref=manifest['kernel_ref'],result_path=str(path),result_sha256=sha(path),
        output_hashes_checked=len(manifest['outputs']),submission_commit=manifest['submission_commit'],
        model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target = Path('outputs/v30/provenance')/(args.job+'_verified.json')
    assert not target.exists(); target.write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt))


if __name__ == '__main__': main()
