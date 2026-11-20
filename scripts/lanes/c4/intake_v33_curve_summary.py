"""Verify C3's private source-bootstrap delivery; copy statistics without recomputing."""
import csv
from datetime import datetime,timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT,check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

PIN='71551e21e2c2bda6c34bf3c35198a647b239cd80'
FOLDER='outputs/lanes/c3/jobs/c3-v33-blend-m1-summary-fast-r1/'
RESULT_SHA='0fb737f4430b3fa8012cc01b62a22f204bdc6e02682181ea9b82bf89b712e4b4'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(path):
    return subprocess.check_output(['git','show',PIN+':'+path])


def main():
    check_local(ROOT)
    dest=Path('outputs/lanes/c4/scores/v33_blend_m1_summary_fast')
    assert not dest.exists(),'Retain prior intake'
    manifest=json.loads(read(FOLDER+'manifest.json'))
    raw=read(FOLDER+'collected/'+manifest['result_path'])
    assert sha(raw)==RESULT_SHA and len(raw)<5_000_000
    assert manifest['status']=='COMPLETE' and manifest['version']==1 and manifest['private_verified']
    api=authenticate('vanthinhh');source=metadata(api,'kernel',manifest['kernel_ref'])
    assert source['private'] and source['version']==1 and source['source_sha256']==manifest['script_sha256']
    assert remote_small(api,source['ref'],manifest['result_path'],RESULT_SHA)==raw
    result=json.loads(raw)
    assert result['status']=='COMPLETE' and result['profile']=='fast'
    assert all(result[k] is False for k in ['selection_performed','pareto_claim','gate_eligible','protected_data_used'])
    assert result['seed']==20261120 and result['bootstrap_draws']==10000
    assert all(result['controls'].values()) and len(result['tables'])==1920 and len(result['source_rows'])==3624
    prior=json.loads(Path('outputs/lanes/c4/scores/v33_blend_m1_fast_p001/intake.json').read_text())
    assert result['score_result']['sha256']==prior['result_sha256']
    assert result['input_rows_sha256']==prior['rows_sha256']
    assert result['requested_harness_commit']=='aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
    for name,expected in result['source_hashes'].items():
        assert manifest['source_hashes'][name]==expected==sha(read(name))
    request_path=Path(prior['request_path']);request=json.loads(request_path.read_text())
    assert sha(request_path.read_bytes())==prior['request_sha256']
    identities={r['row_id']:r['source_id'] for r in request['items']}
    sources=set(identities.values())
    arms={'S':0.0,**{f'BLEND_{i:02}':i/10 for i in range(1,10)},'X':1.0,'M1':None}
    assert result['arms']==arms
    keys=set()
    for row in result['tables']:
        key=tuple(row[k] for k in ['arm','metric','stratum_kind','stratum'])
        assert key not in keys;keys.add(key)
        assert row['arm'] in arms and row['alpha']==arms[row['arm']]
        assert set(row['source_ids'])<=sources and row['n_sources']==len(row['source_ids'])
        if row['undefined_bootstrap_draws'] is None:
            assert row['n_sources']<2 and row['mean_ci95'] is None and row['paired_delta_ci95'] is None
            assert row['status'] in {'NO_VALID_SOURCE_PAIRS','POINT_ONLY_ONE_SOURCE'}
        else:
            assert 0<=row['undefined_bootstrap_draws']<=10000
    for row in result['source_rows']:
        assert row['arm'] in arms and row['source_id'] in sources
        assert row['variant_ids'] and all(identities[p]==row['source_id'] for p in row['variant_ids'])
    overall=[r for r in result['tables'] if r['stratum_kind']=='all' and r['stratum']=='all'
             and r['metric'] in ['mel_ssim','mmsnr','lsd','kl']]
    assert len(overall)==48
    assert all(r['n_sources']==4 and r['n_variants']==28 and not r['missing']
               and r['undefined_bootstrap_draws']==0 for r in overall)
    dest.mkdir(parents=True)
    for name,rows in [('tables.csv',result['tables']),('source_rows.csv',result['source_rows'])]:
        with (dest/name).open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (dest/'overall.json').write_text(json.dumps(overall,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    proof=dict(utc=datetime.now(timezone.utc).isoformat(),c3_commit=PIN,private_source=source,
        result_path=FOLDER+'collected/'+manifest['result_path'],result_sha256=RESULT_SHA,result_bytes=len(raw),
        score_result=result['score_result'],input_rows_sha256=result['input_rows_sha256'],
        source_hashes=result['source_hashes'],arms=arms,n_sources=4,n_pairs=28,tables=1920,source_rows=3624,
        seed=20261120,bootstrap_draws=10000,controls=result['controls'],
        missing_full_endpoints=result['missing_full_endpoints'],
        files={p.name:sha(p.read_bytes()) for p in dest.iterdir()},
        numerical_aggregation_performed=False,local_audio_reads=0,gate_eligible=False,pareto_claim=False,
        interval_scope='C3 paired source percentile CI by endpoint/stratum; no simultaneous Pareto band',
        scope='Statistics copied from independently verified C3 output; n4 exploratory')
    (dest/'intake.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:proof[k] for k in ['c3_commit','result_sha256','n_sources','n_pairs','tables']}))


if __name__=='__main__':
    main()
