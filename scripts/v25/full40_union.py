"""Verify a full source-disjoint continuation union before numerical validation."""
import ast
import copy
import json
from full40_checkpoint import digest, inspect, json_lines, key, FROZEN_WORKER
from ear_full40_resume import merge_records


def frozen_validation_block(source):
    assert digest(source.encode()) == FROZEN_WORKER
    function = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    first = next(i for i, n in enumerate(function.body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'ears' for t in n.targets))
    # The assignment and loop are the original full-cohort validation, unchanged.
    nodes = function.body[first:first+2]
    assert isinstance(nodes[1], ast.For)
    assert 'validate_ear' in ast.unparse(nodes[1]) and "phase='validation'" in ast.unparse(nodes[1])
    return ast.fix_missing_locations(ast.Module(body=nodes, type_ignores=[]))


def union_full40(resume, parts, assignments):
    origin = resume['origin']
    for name, body in resume['files'].items():
        assert digest(body.encode()) == resume['file_hashes'][name]
    old, _, completed, _ = inspect(origin, resume['files'])
    assert len(parts) == len(assignments) and len({p['job'] for p in parts}) == len(parts)
    all_rows = []; groups = []; worlds = {}; missing = {}
    def metadata(files):
        for name, target in [('world.jsonl', worlds), ('missing.jsonl', missing)]:
            for row in json_lines(files.get(name, '')):
                identity = (row['source_id'], row['substrate'])
                assert identity[0] in origin['source_ids']
                if identity in target:
                    assert target[identity] == row, 'Changed original WORLD/missing evidence'
                target[identity] = row
    metadata(resume['files'])
    for part, assigned in zip(parts, assignments):
        assert part['job'] == assigned['job'] and part['source_ids'] == assigned['source_ids']
        assert part['contract_sha256'] == resume['contract_sha256']
        assert part['frozen_worker_sha256'] == FROZEN_WORKER and part['origin_job'] == origin['job']
        assert part['official_split'] == 'train' and part['status'] == 'COMPLETE_EAR_PAIR_CONTINUATION_PART'
        files = part['files']
        for name, body in files.items():
            assert digest(body.encode()) == part['file_hashes'][name]
        rows = json_lines(files['records.jsonl'])
        cp = json.loads(files['checkpoint.json'])
        assert cp['code'] == origin['code'] and cp['completed_sources'] == assigned['source_ids']
        assert cp['n_records'] == part['n_pairs'] == len(rows)
        retained = [r for r in old if r['source_id'] in assigned['source_ids']]
        assert part['retained_pairs'] == len(retained) and part['new_pairs'] == len(rows)-len(retained)
        lines = resume['files']['records.jsonl'].splitlines(keepends=True)
        expected_bytes = ''.join(line for line, row in zip(lines, old) if row['source_id'] in assigned['source_ids'])
        assert files['retained-records.jsonl'] == expected_bytes, 'Retained raw bytes changed'
        metadata(files)
        all_rows.append(rows); groups.append(assigned['source_ids'])
    rows = merge_records(resume, all_rows, groups)
    assert {r['source_id'] for r in rows} == set(origin['source_ids'])
    # Reuse the checkpoint validator on the complete union; no fabricated measurements.
    files = dict(resume['files'])
    files['records.jsonl'] = ''.join(json.dumps(r, allow_nan=False)+'\n' for r in rows)
    files['world.jsonl'] = ''.join(json.dumps(r, allow_nan=False)+'\n' for r in worlds.values())
    files['missing.jsonl'] = ''.join(json.dumps(r, allow_nan=False)+'\n' for r in missing.values())
    files['checkpoint.json'] = json.dumps(dict(code=origin['code'], completed_sources=origin['source_ids'], n_records=len(rows)))
    inspect(origin, files)
    assert len(rows) == len({key(r) for r in rows})
    return rows, dict(n_sources=40, n_pairs=len(rows), retained_pairs=len(old), new_pairs=len(rows)-len(old),
        source_ids=origin['source_ids'], original_completed_sources=sorted(completed),
        contract_sha256=resume['contract_sha256'], frozen_worker_sha256=FROZEN_WORKER,
        original_status=origin['status'], resume_origin=origin['job'], complete_identity_coverage=True,
        raw_origin_sha256=resume['file_hashes'], part_jobs=[p['job'] for p in parts])
