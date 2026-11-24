"""Admit all sixteen verified H1 score shards without cross-account transport."""
import json
from pathlib import Path
import sys
sys.path[:0]=['scripts/v30','scripts/v25']
from package_h1 import package,sha
from prepare_ear_pair import verified
from prepare_t0 import unpack


def proof_for(job,path):
    proof=Path('outputs/v30/provenance')/(job+'_verified.json')
    assert json.loads(proof.read_text())['result_sha256']==sha(path)
    return proof


def main():
    cp=Path('outputs/v26/cohorts/k1plus_train64.json');cohort=json.loads(cp.read_text());ids=cohort['source_ids']
    inputs=[cp];parts=[];bindings=set();sources=None
    for part in range(16):
        job=f'v30-h1-score-p{part:02d}-r1';p,m,r=verified(job,'h1-score/result.json')
        proof=proof_for(job,p);inputs += [p,proof]
        assert r['source_ids']==ids[4*part:4*(part+1)] and m['account']=='aajayagh'
        assert r['cohort_sha256']==sha(cp)
        if sources is None:sources=r['source_hashes']
        assert sources==r['source_hashes'];bindings.add(r['evaluator_binding'])
        parts.append(dict(kernel_ref=m['kernel_ref'],sha256=sha(p),source_ids=r['source_ids']))
    assert len(bindings)==1
    rows={};loads={};hardware={};alias_ids=[]
    for part in range(4):
        job=f'v30-h1-infer-p{part}-r1';p,m,r=verified(job,'h1-inference/result.json')
        proof=proof_for(job,p);inputs += [p,proof]
        phase='pilot' if part==0 else f'scale-p{part-1}'
        bp,bm,base=verified(f'v26-k1plus-inference-{phase}-r1','k1plus-inference/result.json');inputs.append(bp)
        assert r['reused_inference']['result_sha256']==sha(bp)
        old={v['source_id']:v for v in base['rows']}
        loads[job]=r['model_load_s_by_worker'];loads[bm['kernel_ref']]=base['model_load_s_by_worker']
        hardware[job]=r['gpu_names'];hardware[bm['kernel_ref']]=dict(status='NOT_RECORDED_IN_INFERENCE_RESULT',runtime_claim_allowed=False)
        assert r['source_ids']==ids[16*part:16*(part+1)]
        alias_ids.extend(r['source_ids'])
        for row in r['rows']:
            sid=row['source_id'];assert sid not in rows
            rows[sid]=dict(source_id=sid,arms={a:old[sid]['arms'][a]['record']['pipeline_s_including_export'] for a in ['S_off','S_on']})
            rows[sid]['arms']['P5']=row['arms']['P5']['record']['pipeline_s_including_export']
    template_path=Path('outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/run.py');template=unpack(template_path)
    files={n:template['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json','pinned_fad.py']}
    paths=[Path('scripts/v30/h1_aggregate_worker.py'),Path('scripts/v30/package_h1.py')]
    for path in paths:files[path.name]=path.read_text()
    # Reuse the exact offline bootstrap specification from a completed metric package.
    bootstrap_path=Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py');metric=unpack(bootstrap_path)
    spec=dict(source_ids=ids,parts=parts,scorer_source_hashes=sources,evaluator_binding=next(iter(bindings)),
        items={r['source_id']:r for r in cohort['rows']},alias_verified_source_ids=alias_ids,
        runtime=dict(rows=[rows[sid] for sid in ids],hardware=hardware,model_load_s_by_job=loads),
        offline_bootstrap=metric['spec']['offline_bootstrap'])
    package('v30-h1-aggregate-r1','aggregate',files,spec,
        [*inputs,*paths,template_path,bootstrap_path,Path('scripts/v30/prepare_h1_aggregate.py')],
        [p['kernel_ref'] for p in parts],'h1-aggregate','h1_aggregate_worker')


if __name__=='__main__':main()
