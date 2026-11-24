"""Verify H5 collected bytes and metadata; no local statistical computation."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    job='v30-h5-holm-r1'; folder=Path('outputs/v25/jobs')/job
    manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['status']=='COMPLETE' and manifest['private_verified'] and manifest['end_utc']
    assert manifest['study']=='H5' and manifest['new_test_compute'] is False
    assert manifest['kernel_ref']=='hoangan269/sc203-'+job
    assert sha(folder/'run.py')==manifest['script_sha256']
    bundle=unpack(folder/'run.py'); spec=bundle['spec']
    for name,source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest()==spec['source_hashes'][name]
    for pin in manifest['outputs']:assert sha(pin['path'])==pin['sha256']
    path=folder/'collected'/manifest['result_path'];result=json.loads(path.read_text())
    assert any(p['path']==str(path) and p['sha256']==sha(path) for p in manifest['outputs'])
    assert result['status']=='COMPLETE_H5_TARGET_HOLM' and result['family_size']==6
    assert result['endpoints_per_claim']==2 and result['bootstrap_draws']==10000 and result['seed']==20261117
    assert result['retrospective'] and not result['original_verdicts_changed']
    assert result['composite_win_fwer']=='NOT_ESTABLISHED'
    assert result['official_split']=='train' and not result['test_accessed']
    assert result['model_calls']==result['metric_calls']==0
    for key in ['source_hashes','payload_sha256','prereg_sha256']:assert result[key]==spec[key]
    families=json.loads(bundle['files']['h5-payload.json'])['families']
    assert [r['label'] for r in result['rows']]==[f['label'] for f in families]
    for row,family in zip(result['rows'],families):
        for key in ['source_ids','chosen','baseline','target','support','original_verdict','original_target']:
            assert row[key]==family[key]
        assert row['source_result_sha256']==family['aggregate_result_sha256']
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_H5_METADATA',
        job=job,kernel_ref=manifest['kernel_ref'],result_path=str(path),result_sha256=sha(path),
        output_hashes_checked=len(manifest['outputs']),submission_commit=manifest['submission_commit'],
        metric_calls_local=0,model_calls_local=0,bootstrap_calls_local=0)
    target=Path('outputs/v30/provenance/h5_verified.json');assert not target.exists()
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


if __name__=='__main__':main()
