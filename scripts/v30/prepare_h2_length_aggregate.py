"""Bind all24 verified H2-Q shards and runtime metadata; no local statistics."""
import json
from pathlib import Path
import sys
sys.path[:0] = ['scripts/v30', 'scripts/v25']
from package_h2 import package, sha
from prepare_ear_pair import verified
from prepare_t0 import unpack
from prepare_h2_length_score import LENGTHS


def proof_for(job, path):
    proof = Path('outputs/v30/provenance') / (job + '_verified.json')
    assert json.loads(proof.read_text())['result_sha256'] == sha(path)
    return proof


def main():
    cp = Path('outputs/v26/cohorts/k1plus_train64.json'); cohort = json.loads(cp.read_text()); ids = cohort['source_ids'][:16]
    inputs = [cp]; parts = []; bindings = set(); sources = None
    for label in LENGTHS:
        for part in range(4):
            job = f'v30-h2-length-score-l{label.replace(".", "p")}-p{part}-r1'
            path, manifest, result = verified(job, 'h2-length-score/result.json')
            inputs += [path, proof_for(job, path)]
            assert result['source_ids'] == ids[4*part:4*(part+1)] and manifest['account'] == 'aajayagh'
            assert result['length_label'] == label and result['cohort_sha256'] == sha(cp)
            if sources is None: sources = result['source_hashes']
            assert sources == result['source_hashes']; bindings.add(result['evaluator_binding'])
            parts.append(dict(length_label=label, kernel_ref=manifest['kernel_ref'], sha256=sha(path), source_ids=result['source_ids']))
    assert len(bindings) == 1
    bp, bm, baseline = verified('v26-k1plus-inference-pilot-r1', 'k1plus-inference/result.json'); inputs.append(bp)
    old = {row['source_id']: row for row in baseline['rows']}
    rows = {}; hardware = {bm['kernel_ref']: dict(status='NOT_RECORDED_IN_INFERENCE_RESULT', runtime_claim_allowed=False)}
    for part in range(2):
        job = f'v30-h2-length-infer-p{part}-r1'
        path, manifest, result = verified(job, 'h2-length-inference/result.json')
        inputs += [path, proof_for(job, path)]
        assert result['reused_inference']['result_sha256'] == sha(bp)
        assert result['source_ids'] == ids[8*part:8*(part+1)]
        hardware[manifest['kernel_ref']] = result['gpu_names']
        for row in result['rows']:
            sid = row['source_id']; assert sid not in rows; rows[sid] = row
            for label in ['10', '20']:
                length = row['lengths'][label]; assert length['control_alias']
                assert length['arms']['S_off']['sha256'] == length['arms']['S_on']['sha256']
    runtime = {}
    for label in LENGTHS:
        runtime[label] = []
        for sid in ids:
            pins = old[sid]['arms'] if label == '30' else rows[sid]['lengths'][label]['arms']
            runtime[label].append(dict(source_id=sid,
                arms={arm: pins[arm]['record']['pipeline_s_including_export'] for arm in ['S_off', 'S_on']}))
    template_path = Path('outputs/v25/jobs/v26-k1plus-owner-aggregate-r1/run.py'); template = unpack(template_path)
    files = {name: template['files'][name] for name in ['offline_bootstrap_worker.py', 'kaggle_runtime.py', 'wheels-expected.json', 'pinned_fad.py']}
    paths = [Path('scripts/v30/h2_length_aggregate_worker.py'), Path('scripts/v30/package_h2.py')]
    for path in paths: files[path.name] = path.read_text()
    bootstrap_path = Path('outputs/v25/jobs/v26-k1plus-score-scale-p0-p2-r1/run.py'); metric = unpack(bootstrap_path)
    spec = dict(source_ids=ids, parts=parts, scorer_source_hashes=sources, evaluator_binding=next(iter(bindings)),
        runtime=runtime, runtime_hardware=hardware, control_alias_verified_source_ids=ids,
        offline_bootstrap=metric['spec']['offline_bootstrap'])
    package('v30-h2-length-aggregate-r1', 'aggregate', files, spec,
        [*inputs, *paths, template_path, bootstrap_path, Path('scripts/v30/prepare_h2_length_aggregate.py'),
         Path('scripts/v30/prepare_h2_length_score.py')],
        [part['kernel_ref'] for part in parts], 'h2-length-aggregate', 'h2_length_aggregate_worker')


if __name__ == '__main__': main()
