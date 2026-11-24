"""Verify raw C3 waveform sidecars; no alignment, metrics or local statistics."""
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

PIN = 'f966382c65b6a6f4476d4ebd46ba9a2fd9195795'
CONFIG = {
    'iad': ('c3-v33-iad-e2-wave-diag-r1', '0626b3575744d54305f0d7d640792422b06e3a5ab2e7306ad3eac951bad2d84f', 140, 'v33_iad_e2_fast_p001'),
    'reference': ('c3-v33-reference-wave-diag-r1', '1a3d8c05c8fe76b0480f7567495c672f4c65c3dd0a1f4b0638a6885482561ad9', 84, 'v33_reference_full_p001'),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin + ':' + name], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--kind', choices=CONFIG, required=True)
    args = parser.parse_args()
    check_local(ROOT)
    job, expected_sha, n_rows, score_folder = CONFIG[args.kind]
    dest = Path('outputs/lanes/c4/scores') / ('v33_' + args.kind + '_wave_diagnostics')
    assert not dest.exists(), 'Preserve prior intake'
    folder = 'outputs/lanes/c3/jobs/' + job + '/'
    manifest = json.loads(read(PIN, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1 and manifest['private_verified']
    assert sha(read(manifest['submission_commit'], folder + 'run.py')) == manifest['script_sha256']
    result_path = folder + 'collected/' + manifest['result_path']
    raw = read(PIN, result_path)
    output = next(o for o in manifest['outputs'] if o['path'] == result_path)
    assert sha(raw) == expected_sha == output['sha256'] and len(raw) == output['bytes'] < 5_000_000
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and not result['failures'] and result['split'] == 'DEV_FIT'
    assert result['n_rows'] == result['n_requested'] == len(result['rows']) == n_rows
    assert result['controls']['status'] == 'PASS'
    assert len(result['controls']) == 10 and all(v is True for k, v in result['controls'].items() if k != 'status')
    assert result['scorer_calls'] == result['model_calls'] == 0
    assert all(result[k] is False for k in ['waveform_alignment_or_gain_applied', 'arrays_read_on_mac', 'gate_eligible'])
    prior = json.loads((Path('outputs/lanes/c4/scores') / score_folder / 'intake.json').read_text())
    request_raw = read(PIN, prior['request_path'])
    assert sha(request_raw) == prior['request_sha256'] == result['request_sha256']
    request = json.loads(request_raw)
    assert request['split_lock_sha256'] == result['split_lock_sha256']
    items = {r['row_id']: r for r in request['items']}
    assert len(items) == 28 and len({r['source_id'] for r in items.values()}) == 4
    for name, digest in result['source_hashes'].items():
        assert manifest['source_hashes'][name] == digest == sha(read(manifest['submission_commit'], name))
    seen = set()
    for row in result['rows']:
        key = row['row_id'], row['arm']
        assert key not in seen
        seen.add(key)
        item = items[row['row_id']]
        assert row['source_id'] == item['source_id']
        assert row['audio_pin'] == item['arms'][row['arm']] and row['reference_record'] == item['reference_record']
        assert row['pcm_float32_sha256'] == row['audio_pin']['pcm_float32_sha256']
        assert row['native_frames'] == 1323000 and row['sample_rate'] == 44100 and row['channels'] == 2
        assert row['support'] == [0, 1320960]
        diag = row['diagnostics']
        assert diag['gain_fit'] is False and diag['alignment_applied'] is False
        lag = diag['lag']
        assert lag['alignment_applied'] is False and lag['status'] == 'DIAGNOSTIC_ONLY'
        assert lag['native_sample_resolution'] == 8 and lag['search_seconds'] == 0.25
    assert seen == {(row_id, arm) for row_id in items for arm in request['candidate_arms']}
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], expected_sha) == raw
    dest.mkdir(parents=True)
    portable = ''.join(json.dumps({k: v for k, v in row.items() if k not in ['audio_pin', 'reference_record']},
        ensure_ascii=False, allow_nan=False) + '\n' for row in result['rows'])
    (dest / 'rows.jsonl').write_text(portable)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN, private_source=source,
        result_path=result_path, result_sha256=expected_sha, source_hashes=result['source_hashes'],
        request_sha256=result['request_sha256'], score_result_sha256=prior['result_sha256'],
        n_rows=n_rows, n_pairs=28, n_sources=4, controls_passed=9, controls=result['controls'],
        portable_rows_sha256=sha(portable.encode()), all_original_request_bindings_verified=True,
        alignment_or_gain_applied=False, local_audio_reads=0, local_statistical_execution=False,
        gate_eligible=False, scope='Raw diagnostic rows only; source summaries and scientific verdict remain separate')
    (dest / 'intake.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_rows', 'n_sources', 'controls_passed']}))


if __name__ == '__main__':
    main()
