"""Audit collected K7 score metadata without computing audio metrics locally."""
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pins(root, records):
    for pin in records:
        path = root / pin['path']
        assert sha(path) == pin['sha256'], str(path)
        if 'bytes' in pin:
            assert path.stat().st_size == pin['bytes'], str(path)


def verify(path):
    folder = path.parent
    manifest = read(path)
    bundle = unpack(folder / 'run.py')
    spec = bundle['spec']
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    assert manifest['private_verified'] and spec['item'] == 'k7'
    assert spec['scoring_profile'] == manifest['scoring_profile'] == 'decision'
    assert sha(folder / 'run.py') == manifest['script_sha256']
    committed = subprocess.check_output([
        'git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(committed).hexdigest() == manifest['script_sha256']
    assert spec['source_hashes'] == manifest['source_hashes']
    assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in bundle['files'].items()} == spec['source_hashes']
    authority = read('outputs/v29/provenance/k7_decision_source_bindings.json')
    for name in ['stitch_score_worker.py', 'stitch_contract.py', 'pilot_contract.py', 'k4_contract.py']:
        assert spec['source_hashes'][name] == authority['current'][name]
    for pin in manifest['inputs']:
        p = Path(pin['ref'])
        if p.exists() and sha(p) == pin['sha256']:
            continue
        old = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(p)])
        assert hashlib.sha256(old).hexdigest() == pin['sha256'], str(p)
    pins(Path('.'), manifest['outputs'])
    cohort_path = Path('outputs/v26/cohorts/k7_train64.json')
    cohort = read(cohort_path)
    assert spec['cohort_sha256'] == sha(cohort_path)
    assert len(spec['source_ids']) == 1
    sid = spec['source_ids'][0]
    assert sid in cohort['source_ids']
    assert manifest['source_ids'] == [sid] == [e['source_id'] for e in spec['entries']]
    if spec['phase'] == 'pilot':
        assert cohort['pilot_source_ids'][spec['part']] == sid
    else:
        assert sid in cohort['source_ids'][16:]
    result_path = folder / 'collected' / manifest['result_path']
    root = result_path.parent
    result = read(result_path)
    pins(root, result['files'])
    assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
    assert result['source_ids'] == [sid] and result['n_sources'] == 1
    assert result['arms'] == spec['arms'] and result['cohort_sha256'] == sha(cohort_path)
    assert result['scoring_profile'] == 'decision'
    assert result['exploratory_position_status'] == 'NOT_RUN_DECISION_PROFILE'
    assert result['support_id'] == 'proxy_common' and result['support_frames'] == 3966960
    assert result['official_split'] == 'train' and result['fresh_test_accessed'] is False
    assert result['new_inference_calls'] == 0 and result['natural_contiguous_90s'] is False
    runtime = read(root / 'runtime.json')
    assert runtime['source_hashes'] == spec['source_hashes']
    assert runtime['binding'] == result['evaluator_binding']
    assert runtime['device'] == 'cpu' and runtime['dtype'] == 'float32'
    assert runtime['pq_source_sha256'] == sha(root / 'audiobox-infer-source.txt')
    regions = read(root / 'windows.json')
    expected_regions = {'whole'} | {f'blend_{i:02d}' for i in range(9)}
    assert len(regions) == 10 and {r['region'] for r in regions} == expected_regions
    assert all(r['kind'] == ('whole' if r['region'] == 'whole' else 'target') for r in regions)
    assert all(r['mechanism_eligible'] for r in regions if r['kind'] == 'target')
    regions = {r['region']: r for r in regions}
    expected = {(sid, a, z, g) for a in spec['arms'] for z in [False, True] for g in regions}
    missing = set()
    if (root / 'missing.jsonl').exists():
        for line in (root / 'missing.jsonl').read_text().splitlines():
            row = json.loads(line)
            assert row['source_id'] == sid and row['arm'] in spec['arms']
            if 'region' in row:
                missing.add((sid, row['arm'], row['aligned'], row['region']))
            else:
                assert row['aligned'] and row['reason'] == 'one_or_more_undefined_global_lags'
                missing.update((sid, row['arm'], True, g) for g in regions)
    seen, valid_na = set(), []
    for p in sorted((root / 'rows').glob('*.jsonl')):
        for line in p.read_text().splitlines():
            row = json.loads(line)
            key = (row['source_id'], row['arm'], row['aligned'], row['region'])
            assert key in expected and key not in seen and key not in missing
            seen.add(key)
            assert all(row[k] == value for k, value in regions[row['region']].items())
            assert row['support_id'] == 'proxy_common'
            assert all(row.get(k) is not None for k in ['pq', 'mel_ssim', 'kl', 'stereo_abs_error'])
            if row.get('visqol') is None:
                assert row['kind'] == 'target' and 0 < row['support']['frames'] < 132300
                assert row['metric_status']['visqol'] == 'NA_below_3s'
                valid_na.append(dict(arm=row['arm'], aligned=row['aligned'], region=row['region']))
    assert seen | missing == expected and not seen.intersection(missing)
    embeddings = set()
    for p in sorted((root / 'embeddings').glob('*.jsonl')):
        for line in p.read_text().splitlines():
            row = json.loads(line)
            key = (row['source_id'], row['arm'], row['aligned'], row['region'])
            assert row['region'] == 'whole' and key in seen and key not in embeddings
            assert row['support_id'] == 'proxy_common'
            assert len(row['embedding']) == 512 and None not in row['embedding']
            assert row['metric_status'] == 'pinned_mean_of_3x30s_segment_vectors'
            embeddings.add(key)
    assert embeddings == {k for k in seen if k[-1] == 'whole'}
    assert not list((root / 'phase').glob('*.jsonl'))
    with (root / 'RUN_REGISTRY.csv').open() as stream:
        incoming = {r['run_id']: r for r in csv.DictReader(stream)}
    assert len(incoming) == len(spec['arms'])
    for row in incoming.values():
        params = json.loads(row['other_params_json'])
        assert row['account'] == manifest['account'] and row['code_commit'] == manifest['code_commit']
        assert row['split'] == 'train' and params['source_id'] == sid
        assert params['cohort_sha256'] == sha(cohort_path) and params['evaluator_binding'] == runtime['binding']
    found = {}
    for pin in read('outputs/v25/RUN_REGISTRY.index.json')['files']:
        with Path(pin['path']).open() as stream:
            matches = [r for r in csv.DictReader(stream) if r['job'] == folder.name]
        if matches:
            assert sha(pin['path']) == pin['sha256']
            for row in matches:
                assert row['run_id'] not in found
                found[row['run_id']] = row
    assert found == incoming
    return dict(utc=datetime.now(timezone.utc).isoformat(), job=folder.name,
                ref=manifest['kernel_ref'], manifest_sha256=sha(path), result_sha256=sha(result_path),
                source_ids=[sid], source_hashes=spec['source_hashes'], output_hashes=len(manifest['outputs']),
                cells=len(seen), missing_cells=sorted(missing), contract_valid_na=valid_na,
                whole_embeddings=len(embeddings), registry_rows=len(found), worker_wall_s=result['wall_s'],
                scientific_compute_local=False, quality_verdict='NO_PARTIAL_COHORT_VERDICT')


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    verified = []
    for path in sorted(Path('outputs/v25/jobs').glob('v26-k7*-score-*/manifest.json')):
        manifest = read(path)
        if manifest.get('scoring_profile') != 'decision' or manifest['status'] != 'COMPLETE' or not manifest.get('end_utc'):
            continue
        receipt = Path('outputs/v29/provenance/k7_collections') / (path.parent.name + '.json')
        if receipt.exists():
            continue
        record = verify(path)
        receipt.parent.mkdir(exist_ok=True)
        receipt.write_text(json.dumps(record, indent=2) + '\n')
        verified.append(record['job'])
    print(json.dumps(dict(newly_verified=verified, scientific_compute_local=False)))


if __name__ == '__main__':
    main()
