"""Verify C3 paired POST statistics and original bindings; never recompute them."""
import argparse
import csv
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

JOB = 'c3-v33-post-summary-fast-r1'
FOLDER = 'outputs/lanes/c3/jobs/' + JOB + '/'
SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def main(args):
    check_local(ROOT)
    pin, result_sha = args.c3_commit, args.expected_result_sha256
    assert len(pin) == 40 and len(result_sha) == 64
    c4_request_pin = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    dest = Path('outputs/lanes/c4/scores/v33_post_summary_fast')
    assert not dest.exists(), 'Preserve the prior intake'
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
        'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', pin, remote], check=True)
    manifest = json.loads(read(pin, FOLDER + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1 and manifest['private_verified']
    assert sha(read(manifest['submission_commit'], FOLDER + 'run.py')) == manifest['script_sha256']
    path = FOLDER + 'collected/' + manifest['result_path']
    raw = read(pin, path)
    output = next(row for row in manifest['outputs'] if row['path'] == path)
    assert sha(raw) == output['sha256'] == result_sha and len(raw) == output['bytes'] < 5_000_000
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast'
    assert all(result[k] is False for k in ['selection_performed', 'pareto_claim', 'gate_eligible', 'protected_data_used'])
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    assert result['summary_kind'] == 'POST' and all(result['controls'].values())
    cohort = result['cohort_manifest']
    request_sha = sha(json.dumps(cohort, sort_keys=True).encode())
    assert result['canonical_request_sha256'] == request_sha
    assert len(result['tables']) == 320 and len(result['source_rows']) == 604
    c3_proof_path = 'outputs/lanes/c3/provenance/' + JOB + '_verified.json'
    c3_proof_raw = read(pin, c3_proof_path)
    c3_proof = json.loads(c3_proof_raw)
    assert c3_proof['status'] == 'VERIFIED_BOUND_PAIRED_POST_SUMMARIES'
    assert c3_proof['result_sha256'] == result_sha and c3_proof['bound_score_rows'] == 56
    for name, digest in result['source_hashes'].items():
        assert manifest['source_hashes'][name] == digest == sha(read(manifest['submission_commit'], name))
    for name, digest in result['numerical_source_hashes'].items():
        assert sha(read(SCORER, name)) == digest
    indexed = {}
    assert len(result['score_results']) == 4
    original_items = {}
    for shard, score_pin in enumerate(result['score_results'], 1):
        prior = json.loads(Path('outputs/lanes/c4/scores/v33_post_fast_p%03d/intake.json' % shard).read_text())
        assert score_pin['job'] == 'c3-v33-post-p%03d-fast-r1' % shard
        assert score_pin['candidate_arms'] == ['S', 'POST']
        if prior['request_path'].startswith('outputs/lanes/c4/requests/'):
            original_raw = read(c4_request_pin, prior['request_path'])
        else:
            assert prior['request_path'].startswith('outputs/lanes/c3/requests/')
            original_raw = read(prior['c3_commit'], prior['request_path'])
        assert sha(original_raw) == prior['request_sha256']
        original_request = json.loads(original_raw)
        for item in original_request['items']:
            assert item['row_id'] not in original_items
            original_items[item['row_id']] = item
        assert score_pin['sha256'] == prior['result_sha256']
        assert score_pin['rows_sha256'] == prior['rows_sha256']
        assert score_pin['request_sha256'] == prior['request_sha256']
        score_raw = read(prior['c3_commit'], prior['result_path'])
        assert sha(score_raw) == prior['result_sha256']
        scores = json.loads(score_raw)
        assert score_pin['expected_rows'] == len(scores['rows'])
        for row in scores['rows']:
            key = row['row_id'], row['arm']
            assert key not in indexed
            assert row['audio_pins'] == score_pin['audio_pins_by_row'][row['row_id']]
            assert row['source_hashes'] == result['numerical_source_hashes']
            assert row['split_lock_sha256'] == result['split_lock_sha256']
            indexed[key] = row
    assert cohort['score_requests'] == [dict(job=p['job'], request_sha256=p['request_sha256'])
                                         for p in result['score_results']]
    assert {r['row_id']: r for r in cohort['items']} == original_items
    assert len(original_items) == 28
    seen = set()
    for entry in result['original_row_provenance']:
        key = entry['row_id'], entry['arm']
        assert key not in seen
        seen.add(key)
        row = indexed[key]
        assert entry['source_id'] == row['source_id']
        assert entry['original_request_sha256'] == row['request_sha256']
        assert entry['original_source_hashes'] == row['source_hashes']
        assert entry['candidate_audio_pin'] == row['audio_pins'][row['arm']]
        assert entry['original_scorer_binding'] == row['scorer_binding']
        assert entry['scorer_binding_sha256'] == sha(json.dumps(row['scorer_binding'], sort_keys=True).encode())
        assert result['scorer_bindings'][entry['scorer_binding_sha256']] == row['scorer_binding']
        score_pin = next(p for p in result['score_results'] if p['job'] == entry['input_job'])
        assert entry['input_result_sha256'] == score_pin['sha256']
    assert seen == indexed.keys() and len(seen) == 56
    baseline = json.loads(Path('outputs/lanes/c4/scores/v33_blend_m1_fast_p001/intake.json').read_text())
    assert result['cohort_baseline']['sha256'] == baseline['result_sha256']
    assert result['cohort_baseline']['rows_sha256'] == baseline['rows_sha256']
    assert result['cohort_baseline']['expected_rows'] == 336
    request = json.loads(Path(baseline['request_path']).read_text())
    identities = {r['row_id']: r['source_id'] for r in request['items']}
    sources = set(identities.values())
    assert len(result['cohort_pin_comparison']) == 56
    for entry in result['cohort_pin_comparison']:
        assert entry['file_sha256_and_pcm_identical'] and entry['provenance_rewritten'] is False
        assert entry['row_id'] in identities and entry['arm'] in ['C', 'X']
        for field in ['sha256', 'pcm_float32_sha256']:
            assert entry['observed_pin'][field] == entry['canonical_pin'][field]
    arms = ['S', 'POST']
    assert result['arms'] == arms
    contrasts = {('S', 'S'), ('POST', 'S')}
    assert {(r['candidate'], r['reference']) for r in result['contrasts']} == contrasts
    keys = set()
    for row in result['tables']:
        key = tuple(row[k] for k in ['candidate', 'reference', 'metric', 'stratum_kind', 'stratum'])
        assert key not in keys and key[:2] in contrasts
        keys.add(key)
        assert set(row['source_ids']) <= sources and row['n_sources'] == len(row['source_ids'])
        assert row['n_variants'] == row['n_pairs']
        if row['n_sources'] < 2:
            assert row['mean_ci95'] is None and row['reference_mean_ci95'] is None and row['paired_delta_ci95'] is None
        else:
            assert row['undefined_bootstrap_draws'] == 0
        if row['candidate'] == row['reference'] and row['n_sources']:
            assert row['paired_delta'] == 0 and row['paired_delta_ci95'] in (None, [0., 0.])
    for row in result['source_rows']:
        assert (row['candidate'], row['reference']) in contrasts and row['source_id'] in sources
        assert row['variant_ids'] and all(identities[p] == row['source_id'] for p in row['variant_ids'])
    overall = [r for r in result['tables'] if r['stratum_kind'] == r['stratum'] == 'all'
               and r['metric'] in ['mel_ssim', 'mmsnr', 'lsd', 'kl']]
    assert len(overall) == 8
    assert all(r['n_sources'] == 4 and r['n_pairs'] == 28 and not r['missing'] for r in overall)
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], result_sha) == raw
    dest.mkdir(parents=True)
    for name, rows in [('tables.csv', result['tables']), ('source_rows.csv', result['source_rows'])]:
        with (dest / name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    (dest / 'overall.json').write_text(json.dumps(overall, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=pin, private_source=source,
        result_path=path, result_sha256=result_sha, result_bytes=len(raw),
        score_result_hashes=[p['sha256'] for p in result['score_results']],
        original_row_provenance_sha256=sha(json.dumps(result['original_row_provenance'], sort_keys=True).encode()),
        original_row_bindings_verified=56, same_baseline_cohort_rows=336,
        canonical_request_sha256=request_sha, numerical_scorer_commit=SCORER,
        source_hashes=result['source_hashes'], arms=arms, contrasts=result['contrasts'],
        n_sources=4, n_pairs=28, tables=320, source_rows=604, bootstrap_draws=10000, seed=20261120,
        controls=result['controls'], missing_full_endpoints=result['missing_full_endpoints'],
        c3_proof_path=c3_proof_path, c3_proof_sha256=sha(c3_proof_raw), summary_kind='POST',
        c4_original_request_commit=c4_request_pin,
        files={p.name: sha(p.read_bytes()) for p in dest.iterdir()},
        numerical_aggregation_performed=False, local_audio_reads=0, gate_eligible=False, pareto_claim=False,
        interval_scope='Exploratory n4 source bootstrap, pointwise; not a simultaneous Pareto band')
    (dest / 'intake.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'n_pairs', 'tables']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-commit', required=True)
    parser.add_argument('--expected-result-sha256', required=True)
    main(parser.parse_args())
