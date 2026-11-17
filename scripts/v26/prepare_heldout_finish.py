"""Package verified scalar evidence and all10000 FAD draws; no local CI."""
import argparse,hashlib,json,sys
from pathlib import Path
sys.path[:0]=['scripts/v25','scripts/v26']
from prepare_scale_analysis import package,unpack,verified
from prepare_scale_finish import collected_file
from heldout_plan import scale_plan


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('item',choices=['k2','k3','k5','k6']);args=parser.parse_args();item=args.item
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp=Path('outputs/v26/cohorts')/(item+'_train64.json');cohort=json.loads(cp.read_text())
    phase='deployable-pilot' if item=='k6' else 'pilot';root='boundary-aggregate' if item in ['k2','k3'] else 'pilot-aggregate'
    gp,_,gr=verified(f'v26-{item}-aggregate-{phase}-r1',root+'/result.json');assert gr['cohort_sha256']==sha(cp)
    plan=scale_plan(cohort,gr,0);ids=plan['confirmation_source_ids']
    proof,fm,fr=verified('v26-heldout-stat-tests-r1','heldout-stat-tests/result.json');assert fr['all_pass'] and fr['tests']==20
    for n,path in [('heldout_scale_contract.py','scripts/v26/heldout_scale_contract.py'),('heldout_plan.py','scripts/v26/heldout_plan.py'),
        ('test_heldout_scale_contract.py','tests/v26/test_heldout_scale_contract.py')]:assert sha(path)==fm['source_hashes'][n]
    dp,dm,desc=verified(f'v26-{item}-heldout-scalars-r1','heldout-scalars/result.json')
    assert desc['status']=='COMPLETE_HELDOUT_SCALAR_EVIDENCE' and desc['source_ids']==ids and desc['n_sources']==56
    assert desc['all_source_ids']==cohort['source_ids'] and desc['cohort_sha256']==sha(cp)
    assert desc['pilot_gate_sha256']==sha(gp) and desc['chosen']==plan['chosen'] and desc['baseline']==plan['baseline']
    assert desc['bootstrap_draws']==10000 and desc['seed']==20261117
    inputs=[cp,gp,proof,dp,Path('docs/v26/prereg')/(item.upper()+'.md'),Path('docs/v26/prereg/HELDOUT_SCALE_IMPLEMENTATION.md')]
    files={'scalar-result.json':dp.read_text()}
    for name in ['primary-scalars.json','inference-runtime.json']:
        p=collected_file(dp,dm,name);assert any(r['path']==name and r['sha256']==sha(p) for r in desc['files'])
        inputs.append(p);files[name]=p.read_text()
    expected=None;provenance=[]
    for part in range(10):
        p,m,r=verified(f'v26-{item}-heldout-fad-p{part}-r1','heldout-fad/result.json')
        assert r['status']=='COMPLETE_HELDOUT_SCALE_FAD_SHARD' and r['part']==part and r['item']==item
        assert r['source_ids']==ids and r['n_sources']==56 and r['cohort_sha256']==sha(cp)
        assert r['selection_source_ids']==plan['selection_source_ids'] and r['pilot_gate_sha256']==sha(gp)
        assert r['chosen']==plan['chosen'] and r['baseline']==plan['baseline']
        assert r['evaluator_binding']==desc['evaluator_binding'] and r['contract_sha256']==sha('scripts/v26/heldout_scale_contract.py')
        assert r['pinned_fad_sha256']==fm['source_hashes']['pinned_fad.py']
        keys=['item','source_ids','selection_source_ids','chosen','baseline','pilot_gate_sha256','cohort_sha256',
              'evaluator_binding','embeddings_sha256','pinned_fad_sha256','contract_sha256']
        binding={k:r[k] for k in keys}
        if expected is None:expected=binding
        assert binding==expected
        table=collected_file(p,m,'draws.jsonl');assert sha(table)==r['draw_table_sha256']
        inputs.extend([p,table]);files[f'fad-{part}-result.json']=p.read_text();files[f'fad-{part}-draws.jsonl']=table.read_text()
        provenance.append(dict(kernel_ref=m['kernel_ref'],result_sha256=sha(p),draws_sha256=sha(table)))
    payload_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()}
    old=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    files.update({n:old['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']})
    for n in ['heldout_scale_contract.py','heldout_plan.py','heldout_finish_worker.py']:files[n]=Path('scripts/v26',n).read_text()
    spec=dict(item=item,expected=expected,source_ids=ids,payload_hashes=payload_hashes,
        provenance=dict(scalar_ref=dm['kernel_ref'],scalar_sha256=sha(dp),fad_shards=provenance,fixtures_sha256=sha(proof),pilot_gate_sha256=sha(gp)))
    result=package(f'v26-{item}-heldout-finish-r1','sirvesta128',files,spec,inputs,'heldout-finish')
    folder=Path('outputs/v25/jobs')/result['job'];folder.mkdir(exist_ok=False);(folder/'run.py').write_text(result['code'])
    for n,key in [('manifest.json','manifest'),('kernel-metadata.json','metadata')]:(folder/n).write_text(json.dumps(result[key],indent=2)+'\n')
    print(json.dumps(dict(job=result['job'],confirmation_sources=56,shards=10,submitted=False)))


if __name__=='__main__':main()
