"""Bind C3 whole-functional reference FAD without local numerical execution."""
import argparse
import ast
import base64
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess
import zlib

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from dispatch_io import read_status
from intake_v33_dft0_renderer import remote_small

JOB = 'c3-v33-fad-functional-r1'
ARMS = ['X', 'S', 'Cv_FLOAT']
DESIGNS = {'paired_variants', 'deduplicated_clean', 'source_mean'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def validate(spec, result, clean, reference):
    for key in ['clean_result', 'score_result', 'source_hashes', 'source_ids',
                'split_lock_sha256', 'request_sha256', 'seed', 'bootstrap_draws',
                'design_definitions']:
        assert result[key] == spec[key], key
    assert spec['arms'] == ARMS and set(spec['design_definitions']) == DESIGNS
    assert result['status'] == 'COMPLETE' and result['primary_design'] == 'paired_variants'
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    assert result['n_sources'] == 4 and result['n_pairs'] == 28
    assert result['source_membership'] == spec['row_ids_by_source']
    assert not any(result[key] for key in ['null_calibrated', 'gate_eligible', 'pareto_claim',
        'selection_performed', 'protected_data_used', 'finite_sample_bias_removed'])
    assert result['audio_reads'] == result['model_calls'] == result['gpu_calls'] == 0
    assert set(result['controls']) == {'self_distance', 'translation'}
    assert all(row['passed'] is True for row in result['controls'].values())
    assert clean['status'] == reference['status'] == 'COMPLETE'
    assert clean['reference_result']['sha256'] == spec['score_result']['sha256']
    assert clean['split_lock_sha256'] == reference['split_lock_sha256'] == result['split_lock_sha256']
    assert reference['request_sha256'] == result['request_sha256']
    assert result['numerical_source_hashes'] == clean['numerical_source_hashes']
    assert result['scorer_binding'] == clean['scorer_binding']
    assert result['clap_recipe'] == clean['rows'][0]['clap_recipe']
    sources = spec['source_ids']
    assert len(sources) == len(set(sources)) == 4
    assert set(sources) == set(spec['row_ids_by_source'])
    rows = {(r['row_id'], r['arm']): r for r in reference['rows']}
    bindings = {(r['row_id'], r['arm']): r for r in result['original_row_bindings']}
    assert len(rows) == len(reference['rows']) == len(bindings) == len(result['original_row_bindings']) == 84
    expected = set()
    for source, ids in spec['row_ids_by_source'].items():
        assert len(ids) == len(set(ids)) == 7
        for row_id, arm in itertools.product(ids, ARMS):
            key = (row_id, arm)
            expected.add(key)
            assert rows[key]['source_id'] == source == bindings[key]['source_id']
            assert bindings[key]['row_sha256'] == sha(json.dumps(rows[key], sort_keys=True).encode())
    assert expected == rows.keys() == bindings.keys()
    tables = {(r['design'], r['arm']): r for r in result['tables']}
    assert len(tables) == len(result['tables']) == 9
    assert tables.keys() == set(itertools.product(DESIGNS, ARMS))
    for (design, arm), row in tables.items():
        assert row['reference_arm'] == 'S' and row['n_sources'] == 4 and row['n_variant_pairs'] == 28
        assert row['bootstrap_draws'] == 10000 and row['undefined_draws'] == 0
        assert row['clean_vectors'] == (28 if design == 'paired_variants' else 4)
        assert row['candidate_vectors'] == (4 if design == 'source_mean' else 28)
        assert row['status'] == 'EXPLORATORY_POINTWISE_SOURCE_BOOTSTRAP'
        for key in ['ci95', 'delta_ci95']:
            assert len(row[key]) == 2 and row[key][0] <= row[key][1]
        if arm == 'S':
            assert row['delta_vs_S'] == 0 and row['delta_ci95'] == [0, 0]
    expected_subsets = {(n, tuple(ids)) for n in [2, 3, 4] for ids in itertools.combinations(sources, n)}
    subsets = {(r['n_sources'], tuple(r['source_ids'])) for r in result['finite_pool_sensitivity']}
    assert subsets == expected_subsets and len(subsets) == len(result['finite_pool_sensitivity']) == 11
    assert len(result['cutoff_sensitivity']) == 3
    assert {r['arm'] for r in result['cutoff_sensitivity']} == set(ARMS)
    assert all(r['changes_primary_estimator'] is False for r in result['cutoff_sensitivity'])
    anchors = {r['source_id']: r for r in clean['rows']}
    assert len(anchors) == len(clean['rows']) == 4 and set(anchors) == set(sources)
    repeat = result['anchor_repeat_sensitivity']
    assert repeat['n_sources'] == repeat['n_pairs'] == 4
    assert repeat['embedding_maximum_absolute_deltas'] == [
        anchors[s]['anchor']['maximum_absolute_delta'] for s in sources]
    assert len(repeat['functional_delta_ci95']) == 2
    assert repeat['functional_delta_ci95'][0] <= repeat['functional_delta_ci95'][1]
    assert result['bootstrap_artifact']['kept_on_kaggle'] is True
    for digest in [result['bootstrap_artifact']['sha256'], result['source_draw_indices_i64_sha256']]:
        assert re.fullmatch(r'[0-9a-f]{64}', digest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pin', required=True)
    parser.add_argument('--result-sha256', required=True)
    args = parser.parse_args()
    check_local(ROOT)
    assert re.fullmatch(r'[0-9a-f]{40}', args.pin)
    assert re.fullmatch(r'[0-9a-f]{64}', args.result_sha256)
    dest = Path('outputs/lanes/c4/scores/v33_reference_fad_functional')
    assert not dest.exists(), 'Preserve prior intake'
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', args.pin, remote], check=True)
    folder = 'outputs/lanes/c3/jobs/' + JOB + '/'
    manifest = json.loads(read(args.pin, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    source = read(manifest['submission_commit'], folder + 'run.py')
    assert sha(source) == manifest['script_sha256']
    tree = ast.parse(source)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec = payload['spec']
    for name, body in payload['files'].items():
        assert sha(body.encode()) == spec['source_hashes'][name] == manifest['source_hashes'][name]
        assert body.encode() == read(spec['code_commit'], name)
    result_path = folder + 'collected/' + manifest['result_path']
    raw = read(args.pin, result_path)
    output = next(p for p in manifest['outputs'] if p['path'] == result_path)
    assert sha(raw) == output['sha256'] == args.result_sha256 and len(raw) == output['bytes'] < 5_000_000
    result = json.loads(raw)
    inputs = {}
    for label, path in [('clean', 'outputs/lanes/c4/provenance/clean_clap_intake_v33.json'),
                        ('score', 'outputs/lanes/c4/scores/v33_reference_full_p001/intake.json')]:
        prior = json.loads(Path(path).read_text())
        original = read(prior['c3_commit'], prior['result_path'])
        assert sha(original) == prior['result_sha256'] == spec[label + '_result']['sha256']
        assert spec[label + '_result']['kernel_ref'] == prior['private_source']['ref']
        assert spec[label + '_result']['version'] == prior['private_source']['version'] == 1
        inputs[label] = json.loads(original)
    validate(spec, result, inputs['clean'], inputs['score'])
    proof_path = 'outputs/lanes/c3/provenance/' + JOB + '_verified.json'
    proof_raw = read(args.pin, proof_path)
    proof = json.loads(proof_raw)
    assert proof['status'] == 'VERIFIED_BOUND_FAD_FUNCTIONAL' and proof['result_sha256'] == args.result_sha256
    for key, expected in [('n_sources', 4), ('n_pairs', 28), ('bound_score_rows', 84),
                          ('tables', 9), ('finite_pool_subsets', 11), ('bootstrap_draws', 10000), ('seed', 20261120)]:
        assert proof[key] == expected
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == 1 and observed['source_sha256'] == manifest['script_sha256']
    assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
    assert remote_small(api, manifest['kernel_ref'], manifest['result_path'], args.result_sha256) == raw
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=args.pin,
        result_path=result_path, result_sha256=args.result_sha256, result_bytes=len(raw), private_source=observed,
        source_hashes=spec['source_hashes'], proof_path=proof_path, proof_sha256=sha(proof_raw),
        n_sources=4, n_pairs=28, bound_score_rows=84, tables=9, finite_pool_subsets=11,
        clean_result=spec['clean_result'], score_result=spec['score_result'],
        primary_design='paired_variants', local_statistical_execution=False, local_audio_reads=0,
        local_model_calls=0, embedding_values_retained_locally=False, bootstrap_npz_collected=False,
        gate_eligible=False, scope='Bound C3 reference FAD and sensitivity; no IAD FAD, calibration or selection')
    dest.mkdir(parents=True)
    (dest / 'summary.json').write_bytes(raw)
    (dest / 'intake.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: receipt[k] for k in ['c3_commit', 'result_sha256', 'tables', 'bound_score_rows']}))


if __name__ == '__main__':
    main()
