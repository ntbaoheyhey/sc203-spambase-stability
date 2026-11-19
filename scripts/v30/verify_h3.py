"""Verify H3 collected identities and hashes, without scientific execution."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v25','scripts/v30']
from prepare_t0 import unpack
from package_h3 import sha,OWNERS


def main():
    parser=argparse.ArgumentParser();parser.add_argument('job');args=parser.parse_args()
    assert args.job.startswith('v30-h3-')
    folder=Path('outputs/v25/jobs')/args.job;m=json.loads((folder/'manifest.json').read_text())
    assert m['status']=='COMPLETE' and m['end_utc'] and m['outputs'] and m['private_verified']
    assert m['study']=='H3' and m['account']==OWNERS[m['model']] and m['new_test_compute'] is False
    assert sha(folder/'run.py')==m['script_sha256']
    b=unpack(folder/'run.py');spec=b['spec']
    for n,s in b['files'].items():assert hashlib.sha256(s.encode()).hexdigest()==spec['source_hashes'][n]
    for pin in m['outputs']:assert sha(pin['path'])==pin['sha256']
    rp=folder/'collected'/m['result_path'];r=json.loads(rp.read_text())
    assert any(o['path']==str(rp) and o['sha256']==sha(rp) for o in m['outputs'])
    for k in ['source_ids','source_hashes','cohort_sha256','prereg_sha256','source_pin_sha256']:
        assert r[k]==spec[k]
    assert r['n_sources']==len(m['source_ids'])
    assert r.get('test_accessed',r.get('fresh_test_accessed')) is False
    if m['phase']=='environment':
        assert r['status']=='COMPLETE_H3_ENVIRONMENT' and r['error'] is None
        assert r['audio_accessed'] is False and r['model_weights_accessed'] is False
        assert r['model_calls']==r['metric_calls']==r['bootstrap_calls']==0
        assert r['imported']['imports_pass'] and r['imported']['model_instantiated'] is False
        assert len(r['environment_archive']['sha256'])==64
    elif m['phase']=='inference':
        assert r['status']=='COMPLETE_H3_INFERENCE' and r['error'] is None and r['official_split']=='train'
        assert r['n_sources']==16 and [x['source_id'] for x in r['rows']]==spec['source_ids']
        assert r['metric_calls']==r['bootstrap_calls']==r['training_steps']==0
        for row in r['rows']:
            assert set(row['arms'])=={'S_off','S_on'} and set(row['reference_pins'])=={'C','X'}
            for arm in row['arms'].values():
                assert arm['frames']==1234800 and arm['channels']==2 and arm['sample_rate']==44100
                assert len(arm['sha256'])==64 and arm['record']['actual_device_fit']
            if m['model']=='apollo':
                assert row['plans']=={'S_off':[0,573300],'S_on':[0,573300]}
                assert row['arms']['S_on']['alias_of']=='S_off'
                assert {k:row['arms']['S_on'][k] for k in row['arms']['S_off']}==row['arms']['S_off']
            else:
                expected=[0,624000,1248000] if m['model']=='audiosr' else [0,573300,1146600]
                assert row['plans']=={'S_off':expected,'S_on':expected[:2]}
                assert row['arms']['S_off']['record']['model_calls']==3 and row['arms']['S_on']['record']['model_calls']==2
    elif m['phase']=='scoring':
        assert r['status']=='COMPLETE_H3_LENGTH_SCORE' and r['official_split']=='train'
        assert r['new_inference_calls']==0 and len(m['source_ids'])==4
        for key in ['model','support_frames','support_id','arms','scoring_profile']:
            assert r[key]==spec[key]
        assert r['support_frames']==1234800 and r['scoring_profile']=='decision'
    elif m['phase']=='aggregate':
        assert r['status']=='COMPLETE_H3_MODEL_AGGREGATE' and r['official_split']=='train'
        assert r['model']==m['model'] and r['n_sources']==16
        assert r['seed']==20261119 and r['bootstrap_draws']==10000
        assert r['verdict'] in ['WIN','NULL','INCOMPLETE','NULL_STRUCTURAL_IDENTICAL_PLAN']
    else:raise AssertionError(m['phase'])
    receipt=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_H3_METADATA',job=args.job,
        kernel_ref=m['kernel_ref'],result_path=str(rp),result_sha256=sha(rp),
        output_hashes_checked=len(m['outputs']),submission_commit=m['submission_commit'],
        model_calls_local=0,metric_calls_local=0,bootstrap_calls_local=0)
    target=Path('outputs/v30/provenance')/(args.job+'_verified.json')
    assert not target.exists(),'Do not rerun completed verifier'
    target.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))


if __name__=='__main__':main()
