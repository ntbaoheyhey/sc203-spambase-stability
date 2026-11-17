"""One raw verdict after all56 scalar and pinned-FAD evidence are bound."""
from pathlib import Path
import hashlib,json,time


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    from heldout_scale_contract import merge_heldout_fad_shards,heldout_decision,finite_interval
    started=time.perf_counter();out=Path('heldout-finish');out.mkdir()
    expected=spec['expected'];ids=expected['source_ids']
    assert sha('heldout_scale_contract.py')==expected['contract_sha256']
    for name,digest in spec['payload_hashes'].items():assert sha(name)==digest
    desc=json.loads(Path('scalar-result.json').read_text())
    assert desc['status']=='COMPLETE_HELDOUT_SCALAR_EVIDENCE' and desc['n_sources']==56 and desc['source_ids']==ids
    for key in ['item','cohort_sha256','pilot_gate_sha256','chosen','baseline','selection_source_ids','evaluator_binding']:
        assert desc[key]==expected[key]
    assert desc['bootstrap_draws']==10000 and desc['seed']==20261117 and desc['official_split']=='train'
    assert desc['fresh_test_accessed'] is False
    shards=[]
    for part in range(10):
        row=json.loads(Path(f'fad-{part}-result.json').read_text());path=Path(f'fad-{part}-draws.jsonl')
        assert sha(path)==row['draw_table_sha256'] and row['official_split']=='train' and row['fresh_test_accessed'] is False
        row['records']=[json.loads(line) for line in path.read_text().splitlines()];shards.append(row)
    fad=merge_heldout_fad_shards(shards,expected)
    scalar=json.loads(Path('primary-scalars.json').read_text());runtime=json.loads(Path('inference-runtime.json').read_text())
    assert runtime['source_ids']==ids and runtime['selection8_excluded']
    complete=all(finite_interval(runtime['per_arm'].get(a,{}),56) for a in [expected['chosen'],expected['baseline']])
    complete=complete and all(finite_interval(runtime['contrast'].get(k,{}),56) for k in ['seconds','relative_delta'])
    runtime_evidence=dict(complete=complete,n_sources=56)
    decisions={}
    for alignment in ['raw','aligned']:
        rows=scalar[alignment]
        for region in set([desc['target'],'whole']):
            for metric,row in rows[region].items():
                assert row['region']==region and row['metric']==metric and row['support_id']==desc['decision_support']
                assert row['contrast']==expected['chosen']+'-'+expected['baseline'] and row['aligned']==(alignment=='aligned')
                assert row['bootstrap_draws']==10000 and row['unit']=='source' and row['source_ids']==ids
        decisions[alignment]=heldout_decision(rows[desc['target']],rows['whole'],fad[alignment],runtime_evidence,
            item=expected['item'],chosen=expected['chosen'])
        if alignment=='aligned':decisions[alignment].update(raw=False,sensitivity_only=True)
    result=dict(status='COMPLETE_HELDOUT_SCALE_VERDICT',item=expected['item'],verdict=decisions['raw']['verdict'],
        decision=decisions['raw'],aligned_sensitivity=decisions['aligned'],raw_decides=True,n_sources=56,source_ids=ids,
        all_source_ids=desc['all_source_ids'],selection_source_ids=expected['selection_source_ids'],
        chosen=expected['chosen'],baseline=expected['baseline'],cohort_sha256=expected['cohort_sha256'],
        evaluator_binding=expected['evaluator_binding'],pilot_gate_sha256=expected['pilot_gate_sha256'],
        fad=fad,primary_scalars=scalar,runtime=runtime,provenance=spec['provenance'],bootstrap_draws=10000,seed=20261117,
        aligned_limitation='Intersection across every pilot arm versus only frozen scale pair; sensitivity, never WIN gate',
        official_split='train',fresh_test_accessed=False,wall_s=time.perf_counter()-started,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
