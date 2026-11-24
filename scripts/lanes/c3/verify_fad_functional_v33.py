"""Check bindings and table coverage; do not recompute FAD on the Mac."""
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path

from verify_cpu_supplement_v33 import load


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(job):
    folder, manifest, spec, path, result = load(job)
    for key in ['clean_result', 'score_result', 'source_hashes', 'source_ids', 'split_lock_sha256',
                'request_sha256', 'seed', 'bootstrap_draws', 'design_definitions']:
        assert result[key] == spec[key]
    assert result['status'] == 'COMPLETE' and result['n_sources'] == 4 and result['n_pairs'] == 28
    assert result['source_membership'] == spec['row_ids_by_source']
    assert not any(result[k] for k in ['null_calibrated', 'gate_eligible', 'pareto_claim',
                                      'selection_performed', 'protected_data_used', 'finite_sample_bias_removed'])
    assert result['audio_reads'] == result['model_calls'] == result['gpu_calls'] == 0
    assert all(row['passed'] for row in result['controls'].values())
    inputs = {}
    for label in ['clean', 'score']:
        pin = spec[label + '_result']
        matches = [p for p in Path('outputs/lanes/c3/jobs').glob('*/collected/' + pin['path'])
                   if sha(p.read_bytes()) == pin['sha256']]
        assert len(matches) == 1
        inputs[label] = json.loads(matches[0].read_text())
    clean, scores = inputs['clean'], inputs['score']
    assert result['numerical_source_hashes'] == clean['numerical_source_hashes']
    assert result['scorer_binding'] == clean['scorer_binding']
    assert result['clap_recipe'] == clean['rows'][0]['clap_recipe']
    rows = {(row['row_id'], row['arm']): row for row in scores['rows']}
    bindings = {(row['row_id'], row['arm']): row for row in result['original_row_bindings']}
    assert len(bindings) == len(result['original_row_bindings']) == len(rows) == 84
    assert bindings.keys() == rows.keys()
    for key, original in rows.items():
        assert bindings[key]['source_id'] == original['source_id']
        assert bindings[key]['row_sha256'] == sha(json.dumps(original, sort_keys=True).encode())
    table_keys = {(r['design'], r['arm']) for r in result['tables']}
    assert len(table_keys) == len(result['tables']) == 9
    assert table_keys == set(itertools.product(spec['design_definitions'], spec['arms']))
    for table in result['tables']:
        assert table['n_sources'] == 4 and table['n_variant_pairs'] == 28
        assert table['bootstrap_draws'] == spec['bootstrap_draws'] == 10000 and table['undefined_draws'] == 0
        assert table['clean_vectors'] == (28 if table['design'] == 'paired_variants' else 4)
        assert table['candidate_vectors'] == (4 if table['design'] == 'source_mean' else 28)
        for key in ['ci95', 'delta_ci95']:
            assert len(table[key]) == 2 and table[key][0] <= table[key][1]
        if table['arm'] == 'S':
            assert table['delta_vs_S'] == 0 and table['delta_ci95'] == [0, 0]
    expected = {(n, tuple(ids)) for n in [2, 3, 4] for ids in itertools.combinations(spec['source_ids'], n)}
    observed = {(r['n_sources'], tuple(r['source_ids'])) for r in result['finite_pool_sensitivity']}
    assert observed == expected and len(observed) == len(result['finite_pool_sensitivity']) == 11
    assert {r['arm'] for r in result['cutoff_sensitivity']} == set(spec['arms'])
    anchors = {row['source_id']: row for row in clean['rows']}
    repeat = result['anchor_repeat_sensitivity']
    assert repeat['n_sources'] == repeat['n_pairs'] == 4
    assert repeat['embedding_maximum_absolute_deltas'] == [
        anchors[s]['anchor']['maximum_absolute_delta'] for s in spec['source_ids']]
    assert repeat['functional_delta_ci95'][0] <= repeat['functional_delta_ci95'][1]
    assert result['bootstrap_artifact']['kept_on_kaggle'] is True
    assert len(result['bootstrap_artifact']['sha256']) == len(result['source_draw_indices_i64_sha256']) == 64
    receipt = dict(status='VERIFIED_BOUND_FAD_FUNCTIONAL', verified_utc=datetime.now(timezone.utc).isoformat(),
                   kernel_ref=manifest['kernel_ref'], version=manifest['version'],
                   submission_commit=manifest['submission_commit'], result_sha256=sha(path.read_bytes()),
                   n_sources=4, n_pairs=28, bound_score_rows=84, tables=9, finite_pool_subsets=11,
                   source_hashes=spec['source_hashes'], bootstrap_draws=10000, seed=spec['seed'],
                   local_statistical_execution=False, bootstrap_npz_collected=False, gate_eligible=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('job')
    verify(parser.parse_args().job)
