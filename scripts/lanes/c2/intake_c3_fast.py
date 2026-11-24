"""Verify immutable C3 fast scores without local metric or statistical computation."""
import argparse
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

from account_pool_c2 import c2_guard, metadata
from kaggle_access import authenticate, output_pages

ROOT = Path(__file__).resolve().parents[3]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    assert re.fullmatch(r'[0-9a-f]{40}', pin)
    assert not Path(path).is_absolute() and '..' not in Path(path).parts
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def remote_result(api, ref, path, expected):
    import requests
    matches = []
    for page in output_pages(api, ref):
        for entry in page.files:
            if entry.file_name != path:
                continue
            with requests.get(entry.url, stream=True, timeout=60) as response:
                response.raise_for_status()
                raw = bytearray()
                for chunk in response.iter_content(65536):
                    raw.extend(chunk)
                    assert len(raw) < 5_000_000, 'Only bounded score metadata may be read'
            matches.append(bytes(raw))
    assert len(matches) == 1 and sha(matches[0]) == expected
    return matches[0]


def verify(pin, job, request_pin, request_path):
    leases = c2_guard()
    assert re.fullmatch(r'c3-v33-[a-z0-9-]+', job)
    assert request_path.startswith(('outputs/lanes/c2/', 'outputs/lanes/c4/'))
    folder = 'outputs/lanes/c3/jobs/' + job
    manifest = json.loads(read(pin, folder + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1
    assert manifest['private_verified'] and manifest['account'] in leases['leases']['C3']
    assert manifest['kernel_ref'] == manifest['account'] + '/sc203-' + job
    assert sha(read(pin, folder + '/run.py')) == manifest['script_sha256']
    result_path = folder + '/collected/' + manifest['result_path']
    raw = read(pin, result_path)
    outputs = {entry['path']: entry['sha256'] for entry in manifest['outputs']}
    assert len(raw) < 5_000_000 and outputs[result_path] == sha(raw)
    request_raw = read(request_pin, request_path)
    request = json.loads(request_raw)
    result = json.loads(raw)
    assert request['profile'] == result['profile'] == 'fast'
    assert request['split'] == 'DEV_FIT' and request['gate_eligible'] is False
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['request_sha256'] == sha(request_raw)
    assert result['split_lock_sha256'] == request['split_lock_sha256']
    assert result['candidate_arms'] == request['candidate_arms']
    items = {item['row_id']: item for item in request['items']}
    assert len(items) == len(request['items']) == result['n_pairs_requested']
    expected = {(row_id, arm) for row_id in items for arm in request['candidate_arms']}
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == len(expected)
    serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows'])
    assert sha(serialized.encode()) == result['rows_sha256']
    seen = set()
    source_bindings = {}
    for row in result['rows']:
        identity = (row['row_id'], row['arm'])
        assert identity in expected and identity not in seen
        seen.add(identity)
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for key in ['source_id', 'split', 'types', 'groups', 'vocal_label']:
            assert row[key] == item[key]
        assert row['profile'] == 'fast' and row['gate_eligible'] is False
        assert row['request_sha256'] == sha(request_raw)
        assert row['split_lock_sha256'] == request['split_lock_sha256']
        assert row['sample_rate'] == 44100 and row['score_support'] == [0, 1320960]
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert all(row[key] is None for key in ['audiobox', 'visqol', 'clap_embedding'])
        assert row['vocal']['status'] == 'NOT_REQUESTED_FAST' and row['coverage_status'] == 'FAST'
        for path, digest in row['source_hashes'].items():
            assert digest == manifest['source_hashes'][path] == sha(read(pin, path))
            assert read(pin, path) == read(request['requested_harness_commit'], path)
            source_bindings[path] = digest
    assert seen == expected
    sources = sorted({item['source_id'] for item in request['items']})
    assert result['n_sources'] == len(sources) and result['gate_eligible'] is False
    # Authenticate in this process only. This performs reads; no IAM or submission.
    api = authenticate(manifest['account'])
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == manifest['version']
    assert observed['source_sha256'] == manifest['script_sha256']
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_C3_FAST_SCORE_INTAKE', utc=datetime.now(timezone.utc).isoformat(),
                 c3_pin=pin, job=job, private_source=observed, result_path=result_path,
                 result_sha256=sha(raw), result_bytes=len(raw), request_pin=request_pin,
                 request_path=request_path, request_sha256=sha(request_raw),
                 source_hashes=source_bindings, requested_harness_commit=request['requested_harness_commit'],
                 n_sources=len(sources), n_pairs=len(items), n_score_rows=len(expected),
                 source_ids=sources, candidate_arms=request['candidate_arms'],
                 original_request_and_per_arm_bindings_preserved=True,
                 local_audio_reads=0, local_numerical_computation=False,
                 confidence_intervals_available=False, gate_eligible=False, pareto_claim=False,
                 missing_endpoints=['Audiobox PQ', 'ViSQOL', 'vocal', 'FAD-CLAP'],
                 scope='Verified raw fast scores only; C3 source-level summaries remain separate')
    return raw, proof


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-pin', required=True)
    parser.add_argument('--job', required=True)
    parser.add_argument('--request-pin', required=True)
    parser.add_argument('--request', required=True)
    parser.add_argument('--destination', required=True)
    args = parser.parse_args()
    destination = (ROOT / args.destination).resolve()
    assert destination.is_relative_to(ROOT / 'outputs/lanes/c2/scores')
    assert not destination.exists(), 'Preserve prior intake evidence'
    raw, proof = verify(args.c3_pin, args.job, args.request_pin, args.request)
    destination.mkdir(parents=True)
    (destination / 'result.json').write_bytes(raw)
    (destination / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({key: value for key, value in proof.items() if key != 'source_hashes'}, indent=2))


if __name__ == '__main__':
    main()
