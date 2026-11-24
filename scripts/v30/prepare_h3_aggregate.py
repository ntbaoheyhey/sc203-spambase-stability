"""Bind four verified score shards and paired runtime for one fixed H3 model."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h3 import package, sha, OWNERS
from prepare_ear_pair import verified
from prepare_t0 import unpack


def proof_for(job, path):
    proof = Path('outputs/v30/provenance') / (job + '_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(path)
    return proof


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('model', choices=OWNERS)
    args = parser.parse_args(); model = args.model
    cp = Path('outputs/v30/cohorts/h3_train16.json'); ids = json.loads(cp.read_text())['source_ids']
    inputs = [cp]; parts = []; bindings = set(); sources = None
    for part in range(4):
        job = f'v30-h3-{model}-score-p{part}-r1'
        path, manifest, result = verified(job, 'h3-score/result.json')
        inputs += [path, proof_for(job, path)]
        assert result['source_ids'] == ids[4 * part:4 * (part + 1)]
        assert manifest['account'] == OWNERS[model] and result['model'] == model
        assert result['cohort_sha256'] == sha(cp)
        if sources is None: sources = result['source_hashes']
        assert sources == result['source_hashes']; bindings.add(result['evaluator_binding'])
        parts.append(dict(model=model, kernel_ref=manifest['kernel_ref'],
            sha256=sha(path), source_ids=result['source_ids']))
    assert len(bindings) == 1
    job = f'v30-h3-{model}-infer-r1'
    path, manifest, result = verified(job, 'h3-inference/result.json')
    inputs += [path, proof_for(job, path)]
    assert result['source_ids'] == ids and result['n_sources'] == 16
    runtime = []; alias_ids = []
    for row in result['rows']:
        runtime.append(dict(source_id=row['source_id'], arms={arm:
            row['arms'][arm]['record']['pipeline_s_including_export'] for arm in ['S_off', 'S_on']}))
        if model == 'apollo':
            assert row['arms']['S_on']['alias_of'] == 'S_off'
            assert row['arms']['S_on']['sha256'] == row['arms']['S_off']['sha256']
            alias_ids.append(row['source_id'])
    template_path = Path('outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/run.py')
    template = unpack(template_path)
    files = {name: template['files'][name] for name in
        ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json', 'pinned_fad.py']}
    paths = [Path('scripts/v30/h3_aggregate_worker.py'), Path('scripts/v30/package_h3.py')]
    files.update({p.name: p.read_text() for p in paths})
    bootstrap_path = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    metric = unpack(bootstrap_path)
    spec = dict(source_ids=ids, parts=parts, scorer_source_hashes=sources,
        evaluator_binding=next(iter(bindings)), runtime={model: runtime},
        runtime_hardware=result['hardware'], control_alias_verified_source_ids=alias_ids,
        model_load_s=result['model_load_s'], offline_bootstrap=metric['spec']['offline_bootstrap'])
    package(f'v30-h3-{model}-aggregate-r1', 'aggregate', model, files, spec,
        [*inputs, *paths, template_path, bootstrap_path, Path('scripts/v30/prepare_h3_aggregate.py')],
        [part['kernel_ref'] for part in parts], 'h3-aggregate', 'h3_aggregate_worker',
        datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__': main()
