"""Verify collected H1 metadata and hashes without local model/metric calls."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v30','scripts/v25']
from package_h1 import sha
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('job'); args=parser.parse_args()
    assert args.job.startswith('v30-h1-')
    folder=Path('outputs/v25/jobs')/args.job; m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['end_utc'] and m['private_verified']
    assert m['study']=='H1' and m['new_test_compute'] is False and m['account']=='aajayagh'
    assert sha(folder/'run.py')==m['script_sha256']
    payload=unpack(folder/'run.py'); spec=payload['spec']
    import hashlib
    assert all(hashlib.sha256(s.encode()).hexdigest()==spec['source_hashes'][n] for n,s in payload['files'].items())
    for pin in m['outputs']: assert sha(pin['path'])==pin['sha256'],pin['path']
    rp=folder/'collected'/m['result_path']; result=json.loads(rp.read_text())
    assert any(p['path']==str(rp) and p['sha256']==sha(rp) for p in m['outputs'])
    for key in ['source_ids','source_hashes','cohort_sha256','prereg_sha256']:
        assert result[key]==spec[key]
    assert result['official_split']=='train'
    assert result.get('test_accessed', result.get('fresh_test_accessed')) is False
    assert result['n_sources']==len(m['source_ids'])
    if m['phase']=='inference':
        assert result['status']=='COMPLETE_H1_PR5_INFERENCE' and len(m['source_ids'])==16
        assert result['aliases']=={'P5K1':'P5'} and result['new_execution_arms']==['P5']
        assert result['baseline_inference_calls']==0 and result['training_steps']==0
        assert [r['source_id'] for r in result['rows']]==m['source_ids']
        for row in result['rows']:
            arm=row['arms']['P5']; alias=row['arms']['P5K1']; record=arm['record']
            assert alias['alias_of']=='P5' and {k:alias[k] for k in arm}==arm
            assert record['starts']==record['strict_coverage_starts']==[0,880640]
            assert record['input_frames']==record['output_frames']==arm['frames']==1323000
            assert record['common_frames']==1320960 and record['n_chunks']==2
            assert record['final_unused_carry_preserved'] and len(arm['sha256'])==64
    elif m['phase']=='scoring':
        assert result['status']=='COMPLETE_H1_SCORE' and len(m['source_ids'])==4
        assert result['scoring_profile']=='decision' and result['support_frames']==1320960
        assert result['arms']==['C','X','S_off','S_on','P5'] and result['new_inference_calls']==0
    elif m['phase']=='aggregate':
        assert result['status']=='COMPLETE_H1_AGGREGATE' and len(m['source_ids'])==64
        assert result['seed']==20261119 and result['bootstrap_draws']==10000
        assert result['incremental']['verdict']=='NULL_STRUCTURAL_IDENTICAL_PLAN'
    else: raise AssertionError(m['phase'])
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_H1_JOB_METADATA',
        job=args.job,kernel_ref=m['kernel_ref'],result_path=str(rp),result_sha256=sha(rp),
        output_hashes_checked=len(m['outputs']),submission_commit=m['submission_commit'],
        model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target=Path('outputs/v30/provenance')/(args.job+'_verified.json')
    assert not target.exists(),'Do not rerun completed verifier'
    target.write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt))


if __name__=='__main__': main()
