"""Join disjoint verified score shards without rewriting any original row."""
import hashlib
import json
from pathlib import Path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def bind_cohort(spec, results):
    assert len(results) == len(spec['score_results']) == 7
    membership = {r['row_id']: r for r in spec['membership']}
    assert len(membership) == len(spec['membership']) == 196
    rows, origins, seen_pairs, seen_sources = [], [], set(), set()
    numerical = None
    for pin, result in zip(spec['score_results'], results):
        assert result['status'] == 'COMPLETE' and not result['failures'] and not result['gate_eligible']
        assert result['profile'] == 'fast' and result['split_lock_sha256'] == spec['split_lock_sha256']
        assert result['request_sha256'] == pin['request_sha256']
        assert set(result['candidate_arms']) == set(spec['arms'])
        raw = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode()
        assert digest(raw) == result['rows_sha256'] == pin['rows_sha256']
        indexed = {(r['row_id'], r['arm']): r for r in result['rows']}
        pairs = {r['row_id'] for r in result['rows']}
        sources = {r['source_id'] for r in result['rows']}
        assert len(indexed) == len(result['rows']) == 336 and len(pairs) == 28 and len(sources) == 4
        assert pairs == set(pin['row_ids']) and sources == set(pin['source_ids'])
        assert indexed.keys() == {(row_id, arm) for row_id in pairs for arm in spec['arms']}
        assert not seen_pairs & pairs and not seen_sources & sources, 'Cohort shards overlap'
        seen_pairs |= pairs; seen_sources |= sources
        entries = []
        for row in result['rows']:
            expected = membership[row['row_id']]
            for field in ['source_id', 'row_id', 'types', 'groups', 'vocal_label']:
                assert row[field] == expected[field], 'Noncanonical cohort membership'
            assert row['split'] == 'DEV_FIT' and row['request_sha256'] == pin['request_sha256']
            assert row['api_version'] == 'c3-v33-devfit-v1.1' and row['profile'] == 'fast'
            assert row['alignment'] == 'raw' and row['gain_fit'] is False and row['gate_eligible'] is False
            assert row['sample_rate'] == 44100 and row['score_support'] == [0, 1320960]
            assert row['split_lock_sha256'] == spec['split_lock_sha256']
            if numerical is None:
                numerical = row['source_hashes']
            assert row['source_hashes'] == numerical == spec['numerical_source_hashes']
            entries.append(dict(row_id=row['row_id'], source_id=row['source_id'], arm=row['arm'],
                                original_row_sha256=digest(json.dumps(row, sort_keys=True).encode()),
                                original_request_sha256=row['request_sha256'],
                                scorer_binding_sha256=digest(json.dumps(row['scorer_binding'], sort_keys=True).encode()),
                                candidate_audio_pin=row['audio_pins'][row['arm']]))
        rows.extend(result['rows'])
        origins.append(dict(input=pin, original_rows=entries))
    assert seen_pairs == membership.keys() and len(seen_sources) == 28
    raw = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in rows).encode()
    return dict(status='COMPLETE', profile='fast', failures=[], gate_eligible=False,
                split_lock_sha256=spec['split_lock_sha256'], candidate_arms=list(spec['arms']),
                rows=rows, rows_sha256=digest(raw)), origins


def load_cohort(spec, root):
    results = []
    for pin in spec['score_results']:
        hits = [p for p in Path(root).rglob(pin['path']) if digest(p.read_bytes()) == pin['sha256']]
        assert len(hits) == 1
        results.append(json.loads(hits[0].read_text()))
    return bind_cohort(spec, results)


def write_partitions(output, result, origins):
    tables, source_rows = result.pop('tables'), result.pop('source_rows')
    result['n_tables'], result['n_source_rows'] = len(tables), len(source_rows)
    result['partitioned_tables'], result['original_provenance'] = [], []
    def write(relative, data):
        path = output / relative; path.parent.mkdir(parents=True, exist_ok=True)
        raw = (json.dumps(data, indent=2, allow_nan=False) + '\n').encode()
        assert len(raw) < 4800000, 'Partition exceeds metadata collection allowance'
        path.write_bytes(raw)
        return dict(path=str(relative), bytes=len(raw), sha256=digest(raw))
    keys = list(dict.fromkeys((r['stratum_kind'], r['stratum']) for r in tables))
    for number, (kind, label) in enumerate(keys):
        selected = [dict(r, n_pairs=r['n_variants']) for r in tables
                    if (r['stratum_kind'], r['stratum']) == (kind, label)]
        sources = [r for r in source_rows if (r['stratum_kind'], r['stratum']) == (kind, label)]
        pin = write(Path('tables') / f'stratum_{number:03d}.json',
                    dict(stratum_kind=kind, stratum=label, tables=selected, source_rows=sources))
        result['partitioned_tables'].append(dict(pin, stratum_kind=kind, stratum=label,
                                                n_tables=len(selected), n_source_rows=len(sources)))
    for number, provenance in enumerate(origins):
        pin = write(Path('provenance') / f'shard_{number:03d}.json', provenance)
        result['original_provenance'].append(dict(pin, input=provenance['input'],
                                                 n_rows=len(provenance['original_rows'])))


def read_partitions(output, result):
    """Read only explicitly hashed metadata partitions, never audio/tensors."""
    tables, source_rows, origins, paths = [], [], [], set()
    def read(pin):
        relative = Path(pin['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        assert relative.suffix == '.json' and relative.as_posix() not in paths
        paths.add(relative.as_posix())
        raw = (Path(output) / relative).read_bytes()
        assert len(raw) == pin['bytes'] < 4800000 and digest(raw) == pin['sha256']
        return json.loads(raw)
    for pin in result['partitioned_tables']:
        part = read(pin)
        assert part['stratum_kind'] == pin['stratum_kind'] and part['stratum'] == pin['stratum']
        assert len(part['tables']) == pin['n_tables'] and len(part['source_rows']) == pin['n_source_rows']
        assert all((r['stratum_kind'], r['stratum']) == (pin['stratum_kind'], pin['stratum'])
                   for r in part['tables'] + part['source_rows'])
        tables.extend(part['tables']); source_rows.extend(part['source_rows'])
    for pin in result['original_provenance']:
        part = read(pin)
        assert part['input'] == pin['input'] and len(part['original_rows']) == pin['n_rows']
        origins.append(part)
    assert len(tables) == result['n_tables'] and len(source_rows) == result['n_source_rows']
    return tables, source_rows, origins
