"""Join complete pinned-FAD draws to raw scalar gates on Kaggle, once."""
from pathlib import Path
import hashlib
import json
import time


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item']=='k1plus'
    from scale_contract import merge_fad_shards,scale_decision,finite_interval
    started=time.perf_counter();out=Path('scale-finish');out.mkdir()
    expected=spec['expected'];ids=expected['source_ids']
    assert sha('scale_contract.py')==expected['contract_sha256']
    for name,digest in spec['payload_hashes'].items():assert sha(name)==digest
    desc=json.loads(Path('descriptive-result.json').read_text())
    assert desc['status']=='COMPLETE_FRESH_SCALE_DESCRIPTIVE'
    assert desc['source_ids']==ids and desc['n_sources']==64
    assert desc['cohort_sha256']==expected['cohort_sha256']
    assert desc['evaluator_binding']==expected['evaluator_binding']
    assert desc['bootstrap_draws']==10000 and desc['seed']==20261117
    assert desc['official_split']=='train' and desc['fresh_test_accessed'] is False
    shards=[]
    for part in range(10):
        row=json.loads(Path(f'fad-{part}-result.json').read_text())
        path=Path(f'fad-{part}-draws.jsonl')
        assert sha(path)==row['draw_table_sha256']
        assert row['official_split']=='train' and row['fresh_test_accessed'] is False
        row['records']=[json.loads(line) for line in path.read_text().splitlines()]
        shards.append(row)
    fad=merge_fad_shards(shards,expected)
    scalar=json.loads(Path('primary-scalars.json').read_text())
    runtime=json.loads(Path('inference-runtime.json').read_text())
    runtime_ok=all(finite_interval(runtime['per_arm'].get(a,{}),64) for a in ['S_on','S_off','S_fix'])
    runtime_ok=runtime_ok and all(finite_interval(runtime['contrasts']['S_on-S_off'].get(k,{}),64) for k in ['seconds','relative_delta'])
    runtime_evidence=dict(complete=runtime_ok,n_sources=64,report=runtime)
    decisions={}
    for alignment in ['raw','aligned']:
        rows=scalar[alignment]
        for region in ['tail','whole']:
            for metric,row in rows[region].items():
                assert row['region']==region and row['metric']==metric
                assert row['contrast']=='S_on-S_off' and row['aligned']==(alignment=='aligned')
                assert row['bootstrap_draws']==10000 and row['unit']=='source'
        decisions[alignment]=scale_decision(rows['tail'],rows['whole'],fad[alignment],runtime_evidence)
    result=dict(status='COMPLETE_K1PLUS_SCALE_VERDICT',item='k1plus',verdict=decisions['raw']['verdict'],
        decision=decisions['raw'],aligned_sensitivity=decisions['aligned'],raw_decides=True,
        n_sources=64,source_ids=ids,cohort_sha256=expected['cohort_sha256'],
        evaluator_binding=expected['evaluator_binding'],fad=fad,primary_scalars=scalar,
        runtime=runtime,provenance=spec['provenance'],bootstrap_draws=10000,seed=20261117,
        official_split='train',fresh_test_accessed=False,wall_s=time.perf_counter()-started,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':raise SystemExit('Use committed Kaggle package')
