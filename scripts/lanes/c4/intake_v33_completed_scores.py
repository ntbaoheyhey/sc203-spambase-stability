"""Bind completed C3 score deliveries to C4 requests without numerical work."""
import argparse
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


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin + ':' + name])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pin', required=True)
    parser.add_argument('--delivery', choices=['blend-full-s0', 'post-2', 'post-3', 'post-4'], required=True)
    args = parser.parse_args()
    check_local(ROOT)
    assert len(args.pin) == 40
    if args.delivery == 'blend-full-s0':
        job = 'c3-v33-blend-m1-full-s0-r1'
        request_name = 'v33_blend_m1_full_s0_r1.json'
        original_name = 'v33_blend_m1_p001_full.json'
        destination = 'v33_blend_m1_full_s0'
        profile, expected_rows = 'full', 84
    else:
        shard = int(args.delivery[-1])
        job = f'c3-v33-post-p{shard:03}-fast-r1'
        request_name = original_name = f'v33_post_p{shard:03}_fast.json'
        destination = f'v33_post_fast_p{shard:03}'
        profile, expected_rows = 'fast', 14
    dest = Path('outputs/lanes/c4/scores') / destination
    assert not dest.exists(), 'Preserve the existing intake'
    folder = 'outputs/lanes/c3/jobs/' + job + '/'
    manifest = json.loads(read(args.pin, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1
    result_path = folder + 'collected/' + manifest['result_path']
    raw = read(args.pin, result_path)
    assert len(raw) < 5_000_000
    output = next(p for p in manifest['outputs'] if p['path'] == result_path)
    assert sha(raw) == output['sha256'] and len(raw) == output['bytes']
    api = authenticate(manifest['account'])
    assert api.kernels_status(manifest['kernel_ref']).status.name == 'COMPLETE'
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1
    assert source['source_sha256'] == manifest['script_sha256']
    assert sha(read(manifest['submission_commit'], folder + 'run.py')) == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], sha(raw)) == raw
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == profile and not result['failures']
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == expected_rows
    assert result['n_sources'] == 1 and result['n_pairs_requested'] == 7 and not result['gate_eligible']
    request_path = 'outputs/lanes/c3/requests/' + request_name
    request_raw = read(args.pin, request_path)
    assert sha(request_raw) == result['request_sha256']
    assert read(manifest['submission_commit'], request_path) == request_raw
    request = json.loads(request_raw)
    original_path = Path('outputs/lanes/c4/requests') / original_name
    original_raw = original_path.read_bytes()
    original = json.loads(original_raw)
    original_items = {i['row_id']: i for i in original['items']}
    items = {i['row_id']: i for i in request['items']}
    assert len(items) == len(request['items']) == 7
    assert all(item == original_items[key] for key, item in items.items())
    assert request['candidate_arms'] == result['candidate_arms'] == original['candidate_arms']
    assert request['split_lock_sha256'] == result['split_lock_sha256'] == original['split_lock_sha256']
    for name, digest in manifest['source_hashes'].items():
        assert sha(read(manifest['submission_commit'], name)) == digest
    serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows'])
    assert sha(serialized.encode()) == result['rows_sha256']
    bindings, pairs, sources = [], set(), set()
    for row in result['rows']:
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        assert all(row[k] == item[k] for k in ['source_id', 'types', 'groups', 'vocal_label', 'split'])
        assert row['split'] == 'DEV_FIT' and row['profile'] == profile and not row['gate_eligible']
        assert row['request_sha256'] == result['request_sha256']
        assert row['split_lock_sha256'] == result['split_lock_sha256']
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        for name, digest in row['source_hashes'].items():
            assert manifest['source_hashes'][name] == digest
        if profile == 'full':
            assert set(row['audiobox']) == {'PQ', 'CE', 'CU', 'PC'}
            assert row['visqol'] is not None and row['clap_embedding'] is not None
            assert row['coverage_status'] == 'FULL_INCOMPLETE'
            assert row['vocal']['status'] == 'MISSING_PINNED_SEPARATOR'
        pair = (row['row_id'], row['arm'])
        assert pair not in pairs
        pairs.add(pair)
        sources.add(row['source_id'])
        bindings.append(dict(row_id=pair[0], arm=pair[1], row_sha256=sha(
            json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())))
    assert pairs == {(row_id, arm) for row_id in items for arm in request['candidate_arms']}
    assert len(sources) == 1
    excluded = {'clap_embedding', 'audio_pins', 'reference_record', 'source_hashes'}
    reduced = ''.join(json.dumps({k: v for k, v in row.items() if k not in excluded},
                                allow_nan=False) + '\n' for row in result['rows'])
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=args.pin,
        private_source=source, submission_commit=manifest['submission_commit'],
        result_path=result_path, result_sha256=sha(raw), result_bytes=len(raw),
        request_path=request_path, request_sha256=sha(request_raw),
        c4_request_path=str(original_path), c4_request_sha256=sha(original_raw),
        all_items_identical_to_c4_request=True, rows_sha256=result['rows_sha256'],
        portable_rows_sha256=sha(reduced.encode()), row_bindings=bindings,
        source_hashes=manifest['source_hashes'], n_sources=1, n_pairs=7,
        n_score_rows=expected_rows, source_ids=sorted(sources), arms=request['candidate_arms'],
        profile=profile, coverage_status=sorted({r['coverage_status'] for r in result['rows']}),
        embedding_values_retained_locally=False, numerical_aggregation_performed=False,
        local_audio_reads=0, gate_eligible=False, confidence_interval=None,
        scope='Raw immutable exploratory endpoint delivery; no local metrics, statistics, selection or Pareto verdict')
    dest.mkdir(parents=True)
    (dest / 'rows.jsonl').write_text(reduced)
    (dest / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'n_pairs', 'n_score_rows', 'profile']}))


if __name__ == '__main__':
    main()
