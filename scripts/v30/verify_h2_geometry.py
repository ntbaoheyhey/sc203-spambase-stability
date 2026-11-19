"""Verify collected H2-G provenance only; never rerun the numerical census."""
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
    job = 'v30-h2-geometry-r1'
    folder = Path('outputs/v25/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    assert manifest['private_verified'] and manifest['account'] == 'hoangan269'
    assert manifest['study'] == 'H2' and manifest['phase'] == 'geometry'
    assert manifest['new_test_compute'] is False
    assert sha(folder / 'run.py') == manifest['script_sha256']
    payload = unpack(folder / 'run.py'); spec = payload['spec']
    for name, source in payload['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'], pin['path']
    result_path = folder / 'collected' / manifest['result_path']
    result = json.loads(result_path.read_text())
    assert any(p['path'] == str(result_path) and p['sha256'] == sha(result_path)
               for p in manifest['outputs'])
    assert result['status'] == 'COMPLETE_H2_GEOMETRY'
    for key in ['source_hashes', 'prereg_sha256', 'metadata_url', 'metadata_sha1', 'clocks']:
        assert result[key] == spec[key], key
    assert result['catalog_n'] == 106574
    assert result['valid_n'] + len(result['invalid']) == result['catalog_n']
    assert result['source_ids'] == [] and result['n_sources'] == 0
    for key in ['model_calls', 'metric_calls', 'bootstrap_calls']:
        assert result[key] == 0
    assert result['audio_accessed'] is False and result['official_test_accessed'] is False
    assert result['overall_h2_verdict'] == 'INCOMPLETE_H2_Q_NOT_RUN'
    # The dispatcher streams hashes but keeps metadata >=5 MB on Kaggle.
    # Verify that collection receipt instead of downloading or recomputing it.
    remote = [p for p in manifest.get('remote_only_outputs', [])
              if p['path'] == 'h2-geometry/duration-census.csv']
    assert len(remote) == 1
    assert remote[0]['sha256'] == result['source_rows_sha256']
    assert remote[0]['kernel_ref'] == manifest['kernel_ref']
    assert remote[0]['reason'] == 'metadata_at_or_above_5MB_kept_on_Kaggle'
    expected = {(s, c, b) for s in [-44100, 0, 44100] for c in spec['clocks']
                for b in ['ALL', '(0,30]', '(30,60]', '(60,180]', '(180,300]', '(300,inf)']}
    actual = [(r['shift_frames'], r['clock'], r['bucket']) for r in result['tables']]
    assert len(actual) == len(expected) and set(actual) == expected
    assert all(r['n'] == result['valid_n'] for r in result['tables'] if r['bucket'] == 'ALL')
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_H2_GEOMETRY_METADATA',
        job=job, kernel_ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        result_path=str(result_path), result_sha256=sha(result_path),
        output_hashes_checked=len(manifest['outputs']), remote_hash_receipts_checked=1,
        verifier_sha256=sha(__file__),
        local_model_calls=0, local_metric_calls=0, local_bootstrap_calls=0,
        census_recomputed_locally=False)
    target = Path('outputs/v30/provenance') / (job + '_verified.json')
    assert not target.exists(), 'Do not repeat a completed verification'
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
