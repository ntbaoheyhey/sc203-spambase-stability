"""Metadata-only preparation: six same-owner bundles, then one full-cohort job."""
import argparse
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v29', 'scripts/v25']
from package_localisation import package, sha
from prepare_ear_pair import verified
from prepare_t0 import unpack
from localisation_routing import PLAN, ATTEMPTS, owner_for, aggregate_owner, score_job

BUNDLE_ATTEMPTS = Path('outputs/v29/provenance/bundle_attempts.json')


def bundle_attempt(kind, block):
    record = json.loads(BUNDLE_ATTEMPTS.read_text())['bundles'][kind][block]
    assert record['owner'] == owner_for(kind, 15 * block)
    assert record['job'] == f'v29-test-bundle-{kind}-b{block}-r{record["attempt"]}'
    return record


def score_pins(kind, indices):
    parts, inputs = [], []
    for part in indices:
        job = score_job(kind,part)
        p, m, r = verified(job, 'v29-localisation-' + kind + '/result.json')
        proof = Path('outputs/v29/provenance') / (job + '_verified.json')
        assert json.loads(proof.read_text())['result_sha256'] == sha(p)
        assert m['account'] == owner_for(kind, part)
        parts.append(dict(kind=kind, kernel_ref=m['kernel_ref'], sha256=sha(p), source_ids=r['source_ids']))
        inputs += [p, proof]
    return parts, inputs


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['bundle', 'aggregate'])
    p.add_argument('--kind', choices=['core', 'supplement']); p.add_argument('--block', type=int)
    args = p.parse_args()
    cohort_path = Path('outputs/v29/cohorts/test60.json'); cohort = json.loads(cohort_path.read_text())
    helper = Path('scripts/v29/localisation_metric_helpers.py')
    contract = Path('docs/v29/LOCALISATION_IMPLEMENTATION.md')
    if args.mode == 'bundle':
        assert args.kind is not None and args.block is not None
        assert 0 <= args.block < (2 if args.kind == 'core' else 4)
        parts, inputs = score_pins(args.kind, range(15 * args.block, 15 * (args.block + 1)))
        worker = Path('scripts/v29/localisation_bundle_worker.py')
        ids = [sid for part in parts for sid in part['source_ids']]
        assert len(ids) == len(set(ids))
        attempt = bundle_attempt(args.kind, args.block)
        if attempt['attempt'] > 1:
            prior = Path('outputs/v25/jobs') / attempt['previous_failed_ref'].split('/sc203-')[1] / 'manifest.json'
            failed = json.loads(prior.read_text())
            assert failed['status'] == 'ERROR' and failed['end_utc']
            assert failed['kernel_ref'] == attempt['previous_failed_ref']
            inputs.append(prior)
        spec = dict(entrypoint=worker.stem, parts=parts, source_ids=ids, account=attempt['owner'])
        package(attempt['job'], 'test_aggregate',
            {x.name: x.read_text() for x in [worker, helper]}, spec,
            [*inputs, worker, helper, contract, PLAN, ATTEMPTS, BUNDLE_ATTEMPTS, Path('scripts/v29/localisation_routing.py'), Path('scripts/v29/prepare_localisation_aggregate.py')], [p['kernel_ref'] for p in parts],
            result_root='v29-localisation-bundle', source_ids=ids, owner=attempt['owner'],
            attempt=attempt['attempt'], previous_failed_ref=attempt['previous_failed_ref'])
        return
    assert args.kind is None and args.block is None
    parts, inputs, bundles = [], [], []
    bindings = set(); source_maps = {}
    for kind, count in [('core', 30), ('supplement', 60)]:
        pins, paths = score_pins(kind, range(count)); parts += pins; inputs += paths
        assert [sid for pin in pins for sid in pin['source_ids']] == cohort['source_ids']
        for pin in pins:
            job = pin['kernel_ref'].split('/sc203-')[1]
            _, _, result = verified(job, 'v29-localisation-' + kind + '/result.json')
            bindings.add(result['evaluator_binding'])
            source_maps.setdefault(kind, result['source_hashes'])
            assert source_maps[kind] == result['source_hashes']
        for block in range(count // 15):
            attempt = bundle_attempt(kind, block)
            job = attempt['job']
            path, manifest, result = verified(job, 'v29-localisation-bundle/result.json')
            proof = Path('outputs/v29/provenance') / (job + '_verified.json')
            assert json.loads(proof.read_text())['result_sha256'] == sha(path)
            assert manifest['account'] == attempt['owner']
            assert manifest['attempt'] == attempt['attempt']
            assert manifest['previous_failed_ref'] == attempt['previous_failed_ref']
            expected = pins[15 * block:15 * (block + 1)]
            assert [{k: v[k] for k in expected[0]} for v in result['parts']] == expected
            bundles.append(dict(kernel_ref=manifest['kernel_ref'], sha256=sha(path)))
            inputs += [path, proof]
    assert len(bindings) == 1
    template_path = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py')
    template = unpack(template_path); files = template['files'].copy()
    worker = Path('scripts/v29/localisation_aggregate_worker.py')
    for path in [worker, helper]: files[path.name] = path.read_text()
    selection = json.loads(Path('outputs/v29/provenance/train_selection_residual_v29b.json').read_text())
    spec = dict(entrypoint=worker.stem, parts=parts, bundles=bundles, cohort=cohort,
        source_ids=cohort['source_ids'], models=selection['selected_models'],
        evaluator_binding=next(iter(bindings)), scorer_source_hashes=source_maps,
        offline_bootstrap=template['spec']['offline_bootstrap'])
    package('v29-test-aggregate-r1', 'test_aggregate', files, spec,
        [*inputs, cohort_path, template_path, worker, helper, contract, PLAN, ATTEMPTS, BUNDLE_ATTEMPTS, Path('scripts/v29/localisation_routing.py'), Path('scripts/v29/prepare_localisation_aggregate.py')],
        [b['kernel_ref'] for b in bundles], ['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        result_root='v29-localisation-aggregate', timeout=43200, owner=aggregate_owner())


if __name__ == '__main__':
    main()
