"""Strict metadata validation for immutable CPU full40 ear checkpoints."""
import hashlib
import json
import math
from pathlib import Path

FIELDS = ('source_id', 'substrate', 'case', 'injection_code', 'level', 'view', 'swapped')
FROZEN_WORKER = '2ef722a03a7da794daff6ea7c2921086dc3da4b9ce841a97a6f397d5e1945fa1'
CONTROLS = ('identical', 'gain_plus0.5', 'gain_minus0.5', 'shift_plus1', 'shift_minus1', 'PCM16')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def key(row):
    return tuple(row[k] for k in FIELDS)


def item_id(row):
    return f"{row['source_id']}:{row['substrate']}:{row['case']}:{row['injection_code']}:{row['level']}:{int(row['swapped'])}"


def json_lines(body):
    assert not body or body.endswith('\n'), 'Truncated JSONL must be retained and investigated'
    return [json.loads(line) for line in body.splitlines()]


def expected_keys(sid, code, world):
    expected = set()
    for substrate in ['C', 'Cv']:
        cases = [(case, None, None) for case in CONTROLS]
        if substrate == 'Cv':
            cases.append(('baseline', None, None))
        if code == 'E1':
            assert (sid, substrate) in world, 'Completed E1 source lacks WORLD evidence'
            cases.append(('sham', code, None))
        if code != 'E1' or world[sid, substrate]['available']:
            cases += [('injected', code, level) for level in range(3)]
        cases += [('cross_artifact', other, 1) for other in [f'E{i}' for i in range(2, 10)] if other != code]
        expected.update((sid, substrate, case, injection, level, 'whole', swapped)
                        for case, injection, level in cases for swapped in [False, True])
    return expected


def inspect(origin, files):
    assert origin['status'] in ['ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'] and origin['end_utc']
    assert origin['code'] in [f'E{i}' for i in range(1, 10)] and origin['phase'] == 'validation'
    assert origin['source_hashes']['ear_pair_worker.py'] == FROZEN_WORKER
    assert len(origin['source_ids']) == len(set(origin['source_ids'])) == 40
    rows = json_lines(files['records.jsonl'])
    index = {key(row): row for row in rows}
    assert len(index) == len(rows) and rows, 'Empty or duplicate retained records'
    code = origin['code']
    for row in rows:
        sid, substrate, case, injection, level, view, swapped = key(row)
        assert sid in origin['source_ids'] and substrate in ['C', 'Cv'] and view == 'whole'
        assert type(swapped) is bool
        valid = ((case in CONTROLS and injection is None and level is None)
            or (case == 'baseline' and substrate == 'Cv' and injection is None and level is None)
            or (case == 'sham' and code == 'E1' and injection == code and level is None)
            or (case == 'injected' and injection == code and type(level) is int and level in range(3))
            or (case == 'cross_artifact' and injection in [f'E{i}' for i in range(2, 10)] and injection != code and type(level) is int and level == 1))
        assert valid, 'Unexpected retained identity'
        blind_key = f'{sid}:{substrate}:{case}:{injection}:{level}'
        reverse = int(digest(('20261115:pair-v2:'+blind_key).encode()), 16) % 2
        assert row['candidate_slot'] == ('B' if bool(reverse) != swapped else 'A')
        assert row['common_frames'] == (1320959 if case == 'shift_minus1' else 1320960)
        assert math.isfinite(row['wall_s']) and row['wall_s'] >= 0
        assert set(row['scores']) == {'dsp', 'quality'}
    worlds = json_lines(files.get('world.jsonl', ''))
    world = {(r['source_id'], r['substrate']): r for r in worlds}
    assert len(world) == len(worlds), 'Duplicate WORLD checkpoint rows'
    missing = json_lines(files.get('missing.jsonl', ''))
    for row in missing:
        assert code == 'E1' and row['reason'] == 'WORLD_voicing_coverage'
        assert world[row['source_id'], row['substrate']]['available'] is False
    cp = json.loads(files['checkpoint.json'])
    completed = cp['completed_sources']
    assert cp['code'] == code and completed == origin['source_ids'][:len(completed)]
    assert cp['n_records'] == sum(r['source_id'] in completed for r in rows)
    for sid in completed:
        assert {k for k in index if k[0] == sid} == expected_keys(sid, code, world), 'Completed source has missing measurements'
        for substrate in ['C', 'Cv']:
            if code == 'E1' and world[sid, substrate]['available'] is False:
                assert any(r['source_id'] == sid and r['substrate'] == substrate for r in missing)
    remainder = {r['source_id'] for r in rows} - set(completed)
    assert not remainder or remainder == {origin['source_ids'][len(completed)]}, 'Non-prefix partial source'
    fixture = json.loads(files['transport-fixtures.json'])
    assert fixture['status'] == 'PASS' and fixture['tests'] == 4
    return rows, index, set(completed), world


def normalize_registry(origin, incoming, files, file_hashes):
    """Preserve every run_id and raw byte; normalize only canonical CPU fields."""
    for name, text in files.items():
        assert digest(text.encode()) == file_hashes[name]
    rows, _, _, _ = inspect(origin, files)
    expected = {item_id(r): r for r in rows}
    observed = set(); fixture_rows = 0; normalized = {}
    for run_id, raw in incoming.items():
        row = dict(raw); extra = json.loads(row['other_params_json']); identity = extra['item_id']
        assert row['run_id'] == run_id and row['job'] == origin['job']
        assert row['account'] == origin['account'] and row['code_commit'] == origin['code_commit']
        assert row['engine_mode'] == 'EAR_PAIR_CPU_V2' and row['flag_2gpu'] == '0'
        assert row['item_list_sha256'] == digest((identity+'\n').encode())
        assert identity not in observed; observed.add(identity)
        if identity == 'transport-fixtures':
            fixture_rows += 1
            assert row['split'] == 'synthetic' and extra['operation'] == 'transport_known_answer_fixtures' and extra['tests'] == 4
        else:
            assert identity in expected and row['split'] == 'train', 'Orphan CSV row'
            record = expected[identity]
            assert extra['operation'] == 'two_family_ear_validation' and extra['code'] == origin['code']
            for field, source in [('substrate', 'substrate'), ('case', 'case'), ('injection', 'injection_code'), ('level', 'level'), ('swapped', 'swapped')]:
                assert extra[field] == record[source]
            assert math.isclose(float(row['wall_s']), record['wall_s'], rel_tol=1e-12, abs_tol=1e-12)
        wall = float(row['wall_s'])
        assert not row['metrics_ref'] and math.isclose(float(row['gpu_h']), wall/3600, rel_tol=1e-12, abs_tol=1e-12)
        extra['checkpoint_ledger'] = dict(version=1, partial=True, raw_registry_sha256=file_hashes['RUN_REGISTRY.csv'],
            records_sha256=file_hashes['records.jsonl'], raw_gpu_h=row['gpu_h'], allocated_gpus=0,
            normalization='CPU allocation: canonical GPU-hours = 0; raw CSV and run_id preserved; no final validation')
        row['other_params_json'] = json.dumps(extra, sort_keys=True)
        row['gpu_h'] = '0'; row['metrics_ref'] = origin['kernel_ref']+'/ear-pair/records.jsonl'
        normalized[run_id] = row
    assert observed == set(expected) | {'transport-fixtures'} and fixture_rows == 1, 'Orphan JSONL row'
    return normalized


def normalize_manifest(manifest, incoming, root, manifest_path):
    """Explicit registry adapter; the origin stays terminal, never COMPLETE."""
    folder = Path(manifest_path).parent
    metadata = json.loads((Path(root)/folder/'kernel-metadata.json').read_text())
    assert metadata['enable_gpu'] is False and metadata['id'] == manifest['kernel_ref']
    files = {}; hashes = {}
    for entry in manifest['outputs']:
        path = Path(entry['path'])
        if path.parent.name != 'ear-pair':
            continue
        body = (Path(root)/path).read_bytes()
        assert len(body) == entry['bytes'] and digest(body) == entry['sha256']
        assert path.name not in files
        files[path.name] = body.decode(); hashes[path.name] = entry['sha256']
    origin = dict(manifest, job=folder.name)
    return normalize_registry(origin, incoming, files, hashes)
