"""Verify collected H7 metadata and hash receipts; no numerical calls."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v30','scripts/v25']
from package_h7 import sha
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser();parser.add_argument('job');args=parser.parse_args()
    assert args.job.startswith('v30-h7-')
    folder=Path('outputs/v25/jobs')/args.job;m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['end_utc'] and m['outputs'] and m['private_verified']
    assert m['account']=='hoangan269' and m['study']=='H7' and m['new_test_compute'] is False
    assert sha(folder/'run.py')==m['script_sha256']
    b=unpack(folder/'run.py');spec=b['spec']
    for n,s in b['files'].items():assert hashlib.sha256(s.encode()).hexdigest()==spec['source_hashes'][n]
    for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
    rp=folder/'collected'/m['result_path'];result=json.loads(rp.read_text())
    assert any(o['path']==str(rp) and o['sha256']==sha(rp) for o in m['outputs'])
    for k in ['source_ids','source_hashes','prereg_sha256','source_pin_sha256']:assert result[k]==spec[k]
    assert result['n_sources']==len(m['source_ids']) and result['test_accessed'] is False
    assert result['model_calls']==0
    if m['phase']=='environment':
        assert result['status']=='COMPLETE_H7_ENVIRONMENT'
        assert result['audio_accessed'] is False and result['metric_calls']==result['bootstrap_calls']==0
        assert result['source_commit']==spec['source_pin']['commit']
        assert result['packages']==spec['packages']
        assert len(result['wheel']['sha256'])==64
    else:
        assert result['cohort_sha256']==spec['cohort_sha256'] and result['official_split']=='train'
        if m['phase']=='scoring':
            assert result['status']=='COMPLETE_H7_SCORE' and result['n_sources']==16
            assert [r['source_id'] for r in result['rows']]==spec['source_ids']
            assert result['new_inference_calls']==0 and result['predicted_mos'] is False
            for row in result['rows']:
                assert set(row['input_pins'])=={'C','S_off','S_on','P5'}
                assert set(row['scores'])=={'whole','tail'}
        elif m['phase']=='aggregate':
            assert result['status']=='COMPLETE_H7_AGGREGATE' and result['n_sources']==64
            assert result['seed']==20261119 and result['bootstrap_draws']==10000
        else:raise AssertionError(m['phase'])
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_H7_METADATA',job=args.job,
        kernel_ref=m['kernel_ref'],result_path=str(rp),result_sha256=sha(rp),
        output_hashes_checked=len(m['outputs']),submission_commit=m['submission_commit'],
        model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target=Path('outputs/v30/provenance')/(args.job+'_verified.json')
    assert not target.exists(),'Do not rerun completed verifier'
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


if __name__=='__main__':main()
