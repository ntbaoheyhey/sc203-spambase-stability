"""Retain source-disjoint checkpoint bytes and skip only verified measurements."""
import json
from pathlib import Path
from full40_checkpoint import digest, inspect, key

CONTRACT_KEYS = ('code', 'cohort_sha256', 'assets_sha256', 'protocol_sha256', 'cohort_kind', 'visqol')


def validate_contract(spec):
    resume = spec['resume']; origin = resume['origin']
    for name in CONTRACT_KEYS:
        assert spec.get(name, 'vocal' if name == 'cohort_kind' else None) == origin.get(name, 'vocal' if name == 'cohort_kind' else None), 'Changed measurement contract'
    contract = {name: origin.get(name, 'vocal' if name == 'cohort_kind' else None) for name in CONTRACT_KEYS}
    contract['source_hashes'] = {name: value for name, value in origin['source_hashes'].items() if name != 'ear_pair_worker.py'}
    assert digest(json.dumps(contract, sort_keys=True).encode()) == resume['contract_sha256']
    for name, value in contract['source_hashes'].items():
        assert spec['source_hashes'][name] == value, 'Changed measurement/helper code'
    for name, text in resume['files'].items():
        assert digest(text.encode()) == resume['file_hashes'][name], 'Retained byte hash mismatch'
    return origin, resume


def load_resume(spec, out):
    origin, resume = validate_contract(spec)
    all_rows, _, completed, _ = inspect(origin, resume['files'])
    selected = set(spec['source_ids'])
    assert len(selected) == len(spec['source_ids']) and selected and selected <= set(origin['source_ids'])
    records = [r for r in all_rows if r['source_id'] in selected]
    index = {key(row): row for row in records}
    completed &= selected
    lines = resume['files']['records.jsonl'].splitlines(keepends=True)
    retained = ''.join(line for line, row in zip(lines, all_rows) if row['source_id'] in selected)
    (out/'records.jsonl').write_bytes(retained.encode())
    (out/'retained-records.jsonl').write_bytes(retained.encode())
    for name in ['world.jsonl', 'missing.jsonl']:
        if name in resume['files']:
            (out/('origin-'+name)).write_bytes(resume['files'][name].encode())
    (out/'resume-audit.json').write_text(json.dumps(dict(origin_job=origin['job'],
        origin_kernel_ref=origin['kernel_ref'], origin_status=origin['status'],
        origin_script_sha256=origin['script_sha256'], contract_sha256=resume['contract_sha256'],
        raw_sha256=resume['file_hashes'], assigned_source_ids=spec['source_ids'],
        retained_pairs=len(records), retained_subset_sha256=digest(retained.encode()),
        skipped_completed_sources=sorted(completed)), indent=2)+'\n')
    timings = [dict(source_id=sid, wall_s=None, timing_scope='retained complete source; original checkpoint retained')
               for sid in spec['source_ids'] if sid in completed]
    return records, index, completed, timings


def retained_matches(row, slot, frames, transport):
    assert row['candidate_slot'] == slot and row['common_frames'] == frames and row['transport'] == transport
    return True


def verify_retained(records, reused):
    current = {key(row): row for row in records}
    assert len(current) == len(records)
    assert all(current[k] == row for k, row in reused.items()), 'Retained value changed'


def merge_records(origin, parts, assigned_sources):
    """Metadata union only; numerical validation runs once on Kaggle afterward."""
    old, old_index, completed, _ = inspect(origin['origin'], origin['files'])
    expected = set(origin['origin']['source_ids']) - completed
    flat = [sid for group in assigned_sources for sid in group]
    assert len(flat) == len(set(flat)) and set(flat) == expected, 'Missing or overlapping continuation source shards'
    union = dict(old_index)
    for rows, group in zip(parts, assigned_sources):
        seen = set()
        assert {r['source_id'] for r in rows} == set(group)
        for row in rows:
            identity = key(row)
            assert identity not in seen; seen.add(identity)
            if identity in union:
                assert identity in old_index and union[identity] == row, 'Changed retained measurement'
            else:
                union[identity] = row
    assert len(parts) == len(assigned_sources)
    return list(union.values())
