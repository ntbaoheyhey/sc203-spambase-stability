"""Read-only R2 evidence audit; never fill missing results or rewrite the registry."""
import argparse
import math
from pathlib import Path

from sonic_refine.common import now, read_json, read_jsonl, sha, write_json

OUT = Path('outputs/v8_20261107T051659Z')
ROLES = ('baseline', 'input', 'target')


def safe_path(path, root):
    path = Path(path)
    if path.is_absolute() or '..' in path.parts or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError('Evidence path escapes the v8 output directory')
    return path


def check_keys(rows, manifest):
    expected = {('R2', role, row['id']) for row in manifest for role in ROLES}
    keys = [tuple(row['key']) for row in rows]
    assert len(keys) == len(set(keys)), 'Duplicate registry keys'
    assert set(keys) == expected, 'Missing or unexpected registry keys'


def audit(out=OUT):
    assert not Path('STOP').exists(), 'STOP requested'
    manifest = read_jsonl(out / 'r2-manifest.jsonl')
    assert len(manifest) == len({r['id'] for r in manifest}) == len({r['source_id'] for r in manifest}) == 474
    registry = out / 'registry.jsonl'
    rows = read_jsonl(registry)
    check_keys(rows, manifest)
    by_key = {tuple(row['key']): row for row in rows}
    checked = {}

    def check(path, expected=None):
        path = safe_path(path, out)
        if str(path) not in checked:
            checked[str(path)] = sha(path)
        if expected is not None:
            assert checked[str(path)] == expected, 'Hash mismatch: ' + str(path)
        return checked[str(path)]

    locks = {}
    for name in ('r1-lock.json', 'audio-adapter-lock.json', 'r2-analysis-code-lock.json'):
        lock = out / name
        for path, expected in read_json(lock)['files'].items():
            assert sha(path) == expected, 'Sealed source changed: ' + path
        locks[str(lock)] = check(lock)
    selection = read_json(out / 'r2-replay-selection.json')
    assert len(selection['ids']) == len(set(selection['ids'])) == math.ceil(.05 * len(manifest))
    assert set(selection['ids']) <= {r['id'] for r in manifest}
    replay_total = 0
    shard_counts = {}
    for index in (1, 2):
        parent = out / f'r2-s{index}'
        verification = read_json(parent / 'verification.json')
        assert verification['status'] == 'verified'
        check(parent / 'verification.json')
        collection = read_json(parent / 'collection.json')
        evidence = safe_path(collection['evidence'], out)
        check(evidence / 'session.json', collection['session_sha256'])
        check(evidence / 'artifact-manifest.json', collection['artifact_manifest_sha256'])
        assert not (evidence / 'failure.json').exists(), 'GPU failure preserved; stage not recognized'
        artifacts = read_json(evidence / 'artifact-manifest.json')['files']
        for name, item in artifacts.items():
            path = safe_path(evidence / name, evidence)
            check(path, item['sha256'])
            assert path.stat().st_size == item['bytes']
        spec = read_json(evidence / 'spec.json')
        check(evidence / 'spec.json', verification['spec_sha256'])
        assert spec['rows'] == manifest[(index - 1) * 237:index * 237]
        assert read_json(evidence / 'completion.json')['n'] == 237
        cpu = read_json(parent / 'cpu-replay/collection.json')
        replay_path = safe_path(Path(cpu['evidence']) / 'replay.json', out)
        check(replay_path, verification['cpu_replay_sha256'])
        replay = read_json(replay_path)
        assert replay['status'] == 'verified' and not replay['failures']
        assert replay['spec_sha256'] == check(evidence / 'spec.json')
        assert replay['selection_sha256'] == check(out / 'r2-replay-selection.json')
        selected = set(selection['ids']) & {r['id'] for r in spec['rows']}
        assert {r['id'] for r in replay['checks']} == selected
        assert replay['n_sources'] == verification['cpu_sources'] == len(selected)
        assert all(r['ok'] and r['abs_error'] is not None and math.isfinite(r['abs_error'])
                   and 0 <= r['abs_error'] <= r['tolerance'] for r in replay['checks'])
        replay_total += len(selected)
        fad_path = parent / 'fad-independent.json'
        check(fad_path, verification['fad_independent_sha256'])
        fad = read_json(fad_path)
        assert fad['status'] == 'verified' and len(fad['checks']) == 6
        assert all(c['ok'] and abs(c['primary'] - c['independent']) <= 1e-7 for c in fad['checks'])
        for row in spec['rows']:
            inference = evidence / 'baseline' / row['id'] / 'receipt.json'
            for role in ROLES:
                record = by_key['R2', role, row['id']]
                metric = evidence / 'metrics' / role / (row['id'] + '.json')
                assert record['row'] == row and record['config'] == spec['config']
                assert record['generation_seed'] == 0 and record['status'] == 'verified'
                assert record['metric_receipt'] == str(metric) and record['inference_receipt'] == str(inference)
                check(metric, record['metric_receipt_sha256'])
                check(inference, record['inference_receipt_sha256'])
                assert record['spec_sha256'] == check(evidence / 'spec.json')
                assert record['cpu_replay_sha256'] == check(replay_path)
                receipt = read_json(metric)
                assert receipt['id'] == row['id'] and receipt['role'] == role
                assert receipt['identity_sha256'] == spec['identity_sha256']
                assert set(receipt['metrics']['attributes']) == set(row['specifics'])
        shard_counts[str(index)] = {'sources': 237, 'registry_rows': 711, 'cpu_sources': len(selected)}
    assert replay_total == len(selection['ids'])
    ledger = read_json(out / 'budget-ledger.json')
    charged = ledger['opening_charged_t4_hours'] + sum(x['charged_t4_hours'] for x in ledger['attempts'].values())
    assert math.isclose(ledger['charged_t4_hours'], charged, abs_tol=1e-12, rel_tol=0)
    assert ledger['phase_cap_t4_hours'] == 60 and ledger['gpu_submission_limit_t4_hours'] == 58
    assert ledger['verification_reserve_t4_hours'] == 2 and charged <= 60
    assert all(f'r2-s{i}' in ledger['attempts'] for i in (1, 2))
    assert sum(v['charged_t4_hours'] for k, v in ledger['attempts'].items() if k.startswith('r2-')) <= 7
    return {'status': 'clean', 'scope': 'Complete R2 registry, original artifacts, CPU replay and sealed sources',
            'registry_sha256': sha(registry), 'manifest_sha256': sha(out / 'r2-manifest.jsonl'),
            'registry_rows': len(rows), 'sources': len(manifest), 'shards': shard_counts,
            'cpu_sources': replay_total, 'checked_files': len(checked), 'locks': locks,
            'ledger_sha256': sha(out / 'budget-ledger.json'), 'gpu_charged_t4_hours': charged}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-receipt', action='store_true')
    args = parser.parse_args()
    result = audit()
    if args.write_receipt:
        path = OUT / 'registry-check.json'
        if path.exists():
            old = read_json(path)
            assert {k: v for k, v in old.items() if k != 'utc'} == result
        else:
            write_json(path, {'utc': now(), **result})
    print(result)


if __name__ == '__main__':
    main()
