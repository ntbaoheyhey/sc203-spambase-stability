"""Bind all four verified H4 score shards without running statistics locally."""
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v25','scripts/v30']
from prepare_t0 import unpack
from prepare_ear_pair import verified
from package_h4 import package, sha


def main():
    cp = Path('outputs/v30/cohorts/h4_train16.json'); ids = json.loads(cp.read_text())['source_ids']
    inputs = [cp]; parts = []; bindings = set(); sources = None
    for part in range(4):
        job = f'v30-h4-score-p{part}-r1'; path,manifest,result = verified(job,'h4-score/result.json')
        proof = Path('outputs/v30/provenance')/(job+'_verified.json')
        assert json.loads(proof.read_text())['result_sha256'] == sha(path)
        assert result['source_ids'] == ids[4*part:4*(part+1)] and manifest['account'] == 'hoangan269'
        if sources is None: sources = result['source_hashes']
        assert result['source_hashes'] == sources; bindings.add(result['evaluator_binding'])
        inputs += [path,proof]
        parts.append(dict(kernel_ref=manifest['kernel_ref'],sha256=sha(path),source_ids=result['source_ids']))
    assert len(bindings) == 1
    ip,im,inference = verified('v30-h4-infer-r2','h4-inference/result.json')
    proof = Path('outputs/v30/provenance/v30-h4-infer-r2_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(ip) and inference['source_ids'] == ids
    inputs += [ip,proof]
    tp = Path('outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/run.py'); template = unpack(tp)
    files = {n:template['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json','pinned_fad.py']}
    paths = [Path('scripts/v30/h4_aggregate_worker.py'),Path('scripts/v30/package_h4.py')]
    files.update({p.name:p.read_text() for p in paths})
    bp = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py'); metric = unpack(bp)
    spec = dict(source_ids=ids,parts=parts,scorer_source_hashes=sources,evaluator_binding=next(iter(bindings)),
        runtime_records=[dict(source_id=r['source_id'],arms={a:p['record'] for a,p in r['arms'].items()}) for r in inference['rows']],
        offline_bootstrap=metric['spec']['offline_bootstrap'])
    package('v30-h4-aggregate-r1','aggregate','sonicmaster',files,spec,
        [*inputs,*paths,tp,bp,Path('scripts/v30/prepare_h4_aggregate.py')],
        [p['kernel_ref'] for p in parts],'h4-aggregate','h4_aggregate_worker',
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__': main()
