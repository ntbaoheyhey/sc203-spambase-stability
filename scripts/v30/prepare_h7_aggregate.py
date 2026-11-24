"""Package all four verified H7 shards and the complete H1 reference receipt."""
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h7 import package, sha
from prepare_ear_pair import verified
from prepare_t0 import unpack


def proof_for(job, path):
    proof = Path('outputs/v30/provenance') / (job+'_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(path)
    return proof


def main():
    cp = Path('outputs/v26/cohorts/k1plus_train64.json')
    ids = json.loads(cp.read_text())['source_ids']
    parts = []; inputs = [cp]; sources = None; environment = None
    for part in range(4):
        job = f'v30-h7-score-p{part}-r1'
        path, manifest, result = verified(job, 'h7-score/result.json')
        assert manifest['account'] == 'hoangan269'
        assert result['source_ids'] == ids[16*part:16*(part+1)]
        if sources is None:
            sources = result['source_hashes']; environment = result['environment']
        assert sources == result['source_hashes'] and environment == result['environment']
        parts.append(dict(kernel_ref=manifest['kernel_ref'], sha256=sha(path), source_ids=result['source_ids']))
        inputs += [path, proof_for(job, path)]
    hp, hm, h1 = verified('v30-h1-aggregate-r1', 'h1-aggregate/result.json')
    assert h1['status'] == 'COMPLETE_H1_AGGREGATE' and h1['source_ids'] == ids
    assert {'S_on_minus_S_off', 'P5_minus_S_off', 'S_on_minus_P5'} <= set(h1['contrasts']['raw'])
    inputs += [hp, proof_for('v30-h1-aggregate-r1', hp)]
    # Only the already-collected scalar summary is embedded. No new waveform/embedding transport.
    h1_keys = ['status', 'source_ids', 'cohort_sha256', 'seed', 'bootstrap_draws', 'indices_sha256', 'contrasts']
    template_path = Path('outputs/v25/jobs/v30-h5-holm-r1/run.py')
    template = unpack(template_path); inputs.append(template_path)
    files = {n: template['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    worker = Path('scripts/v30/h7_aggregate_worker.py'); files[worker.name] = worker.read_text()
    spec = dict(source_ids=ids, parts=parts, scorer_source_hashes=sources, environment=environment,
        h1_aggregate=dict(kernel_ref=hm['kernel_ref'],sha256=sha(hp)),
        h1_aggregate_result={k:h1[k] for k in h1_keys}, offline_bootstrap=template['spec']['offline_bootstrap'])
    package('v30-h7-aggregate-r1', 'aggregate', files, spec,
        [*inputs, worker, Path('scripts/v30/prepare_h7_aggregate.py')],
        [p['kernel_ref'] for p in parts], 'h7-aggregate', 'h7_aggregate_worker',
        dict(status='EXISTING_SAME_OWNER_INPUTS',owner='hoangan269',new_grants=0))


if __name__ == '__main__':
    main()
