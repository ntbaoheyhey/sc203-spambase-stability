"""Verify H3 summary metadata and provenance without recomputing decisions."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    job = 'v30-h3-summary-r1'; folder = Path('outputs/v25/jobs')/job
    manifest = json.loads((folder/'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert manifest['account'] == 'hoangan269' and manifest['phase'] == 'summary'
    assert sha(folder/'run.py') == manifest['script_sha256']
    bundle = unpack(folder/'run.py'); spec = bundle['spec']
    for name, source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest() == spec['source_hashes'][name]
    for pin in manifest['outputs']: assert sha(pin['path']) == pin['sha256']
    path = folder/'collected'/manifest['result_path']; result = json.loads(path.read_text())
    assert any(p['path'] == str(path) and p['sha256'] == sha(path) for p in manifest['outputs'])
    for key in ['source_ids','cohort_sha256','prereg_sha256','source_pin_sha256','source_hashes']:
        assert result[key] == spec[key]
    assert result['status'] == 'COMPLETE_H3_SUMMARY' and result['n_sources'] == 16
    assert result['verdict'] in ['REPLICATED_PAIRED_BENEFIT','POLICY_CLASS_OBSERVED_QUALITY_MIXED','INCOMPLETE_GENERALITY']
    assert result['model_calls'] == result['metric_calls'] == result['bootstrap_calls'] == 0
    assert result['test_accessed'] is False and result['audio_accessed'] is False
    for model, pin in spec['models'].items():
        assert result['model_result_hashes'][model] == pin['sha256']
        assert result['models'][model] == json.loads(pin['result_json'])
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(),job=job,
        status='VERIFIED_H3_SUMMARY_METADATA',kernel_ref=manifest['kernel_ref'],
        result_path=str(path),result_sha256=sha(path),submission_commit=manifest['submission_commit'],
        output_hashes_checked=len(manifest['outputs']),model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target = Path('outputs/v30/provenance')/(job+'_verified.json')
    assert not target.exists(); target.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__ == '__main__': main()
