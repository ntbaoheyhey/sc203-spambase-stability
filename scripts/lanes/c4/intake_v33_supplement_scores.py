"""Intake fixed POST/D3 fast scores from C3 without local metric execution."""
import argparse
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small

SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-commit', required=True)
    parser.add_argument('--kind', required=True, choices=['D3', 'POST'])
    parser.add_argument('--shard', required=True, type=int)
    parser.add_argument('--result-sha256', required=True)
    args = parser.parse_args()
    check_local(ROOT)
    assert re.fullmatch('[0-9a-f]{40}', args.c3_commit)
    assert re.fullmatch('[0-9a-f]{64}', args.result_sha256)
    assert args.shard in (range(1, 3) if args.kind == 'D3' else range(1, 5))
    pin = args.c3_commit
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
        'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', pin, remote], check=True)
    stem = f'{args.kind.lower()}_p{args.shard:03}'
    dest = Path('outputs/lanes/c4/scores') / f'v33_{args.kind.lower()}_fast_p{args.shard:03}'
    assert not dest.exists(), 'Preserve prior score intake'
    folder = f'outputs/lanes/c3/jobs/c3-v33-{args.kind.lower()}-p{args.shard:03}-fast-r1/'
    manifest = json.loads(read(pin, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1 and manifest['private_verified']
    assert sha(read(manifest['submission_commit'], folder + 'run.py')) == manifest['script_sha256']
    path = folder + 'collected/' + manifest['result_path']
    raw = read(pin, path)
    output = next(row for row in manifest['outputs'] if row['path'] == path)
    assert sha(raw) == output['sha256'] == args.result_sha256 and len(raw) == output['bytes'] < 5_000_000
    request_path = Path('outputs/lanes/c4/requests') / f'v33_{stem}_fast.json'
    request_raw = request_path.read_bytes()
    assert request_raw == read(pin, f'outputs/lanes/c3/requests/v33_{stem}_fast.json')
    request = json.loads(request_raw)
    arms = ['S', 'SEP_SM', 'SEP_SM_V'] if args.kind == 'D3' else ['S', 'POST']
    assert request['candidate_arms'] == arms and request['profile'] == 'fast'
    assert request['requested_harness_commit'] == SCORER
    items = {r['row_id']: r for r in request['items']}
    assert len(items) == len(request['items']) == 7
    sources = {r['source_id'] for r in items.values()}
    assert len(sources) == 1
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast' and not result['failures']
    assert result['n_score_rows'] == result['n_score_rows_requested'] == len(result['rows']) == len(items) * len(arms)
    assert result['n_sources'] == 1 and result['n_pairs_requested'] == 7 and not result['gate_eligible']
    assert result['request_sha256'] == sha(request_raw)
    assert sha(''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()) == result['rows_sha256']
    pairs, bindings = set(), []
    for row in result['rows']:
        item = items[row['row_id']]
        assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
        for field in ['source_id', 'row_id', 'types', 'groups', 'vocal_label', 'split']:
            assert row[field] == item[field]
        assert row['split'] == 'DEV_FIT' and row['profile'] == 'fast' and not row['gate_eligible']
        assert row['request_sha256'] == result['request_sha256']
        assert row['split_lock_sha256'] == result['split_lock_sha256'] == request['split_lock_sha256']
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100
        assert row['alignment'] == 'raw' and row['gain_fit'] is False
        assert row['audiobox'] is None and row['visqol'] is None and row['clap_embedding'] is None
        assert row['vocal']['status'] == 'NOT_REQUESTED_FAST'
        for name, digest in row['source_hashes'].items():
            assert manifest['source_hashes'][name] == digest == sha(read(manifest['submission_commit'], name))
            assert digest == sha(read(SCORER, name))
        key = row['row_id'], row['arm']
        assert key not in pairs
        pairs.add(key)
        bindings.append(dict(row_id=row['row_id'], arm=row['arm'],
            row_sha256=sha(json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())))
    assert pairs == {(row_id, arm) for row_id in items for arm in arms}
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], args.result_sha256) == raw
    portable = ''.join(json.dumps({k: v for k, v in row.items()
        if k not in {'audio_pins', 'reference_record', 'source_hashes'}},
        ensure_ascii=False, allow_nan=False) + '\n' for row in result['rows'])
    dest.mkdir(parents=True)
    (dest / 'rows.jsonl').write_text(portable)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=pin, private_source=source,
        result_path=path, result_sha256=args.result_sha256, result_bytes=len(raw),
        rows_sha256=result['rows_sha256'], request_path=str(request_path), request_sha256=sha(request_raw),
        source_hashes=manifest['source_hashes'], row_bindings=bindings,
        portable_rows_sha256=sha(portable.encode()), n_sources=1, n_pairs=7,
        n_score_rows=len(result['rows']), arms=arms, source_ids=sorted(sources),
        numerical_scorer_commit=SCORER, all_rows_bound_to_exact_request_items=True,
        unavailable=['Audiobox PQ', 'ViSQOL', 'vocal metrics', 'FAD-CLAP', 'source-bootstrap summary'],
        numerical_aggregation_performed=False, local_audio_reads=0, gate_eligible=False,
        scope='Raw C3 fast scores only; no source CI, alpha selection, Pareto or D3 verdict')
    (dest / 'intake.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'n_pairs', 'n_score_rows']}))


if __name__ == '__main__':
    main()
