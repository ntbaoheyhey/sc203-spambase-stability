"""Verify collected metadata/hashes only; never execute audio or statistics."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v25']
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('job');args=p.parse_args()
    folder=Path('outputs/v25/jobs')/args.job
    m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['end_utc'] and m['private_verified']
    assert sha(folder/'run.py')==m['script_sha256']
    bundle=unpack(folder/'run.py');spec=bundle['spec']
    assert all(hashlib.sha256(s.encode()).hexdigest()==spec['source_hashes'][n] for n,s in bundle['files'].items())
    for pin in m['outputs']:assert sha(pin['path'])==pin['sha256'],pin['path']
    rp=folder/'collected'/m['result_path'];r=json.loads(rp.read_text())
    assert any(o['path']==str(rp) and o['sha256']==sha(rp) for o in m['outputs'])
    assert r['source_hashes']==spec['source_hashes']
    if m.get('new_test_compute'):
        for k in ['cohort_sha256','selection_sha256','prereg_sha256']:assert r[k]==spec[k]
        assert r['source_ids']==m['source_ids'] and r['n_sources']==len(m['source_ids'])
        assert not r['test_outside_subset_accessed']
    if m['phase'] in ['test_staging','test_separation']:
        assert [x['source_id'] for x in r['rows']]==m['source_ids']
        assert len(m['source_ids'])==60
        for row in r['rows']:
            if m['phase']=='test_staging':assert set(row['arms'])=={'C','X','Cv','V','S'}
            else:
                assert set(row['outputs'])=={'C','X','Cv','V','S'}
                assert all(set(pins)=={'vocal','accompaniment'} for pins in row['outputs'].values())
                assert all(p['frames']==1320960 and len(p['sha256'])==64 for pins in row['outputs'].values() for p in pins.values())
                assert row['residual_mode'] and row['native_resum_status']=='NOT_APPLICABLE_IDENTITY'
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_V29B_JOB_METADATA',
        job=args.job,kernel_ref=m['kernel_ref'],result_path=str(rp),result_sha256=sha(rp),
        output_hashes_checked=len(m['outputs']),submission_commit=m['submission_commit'],
        model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target=Path('outputs/v29/provenance')/(args.job+'_verified.json')
    assert not target.exists(),'Completed verifier is not rerun'
    target.write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt))


if __name__=='__main__':main()
