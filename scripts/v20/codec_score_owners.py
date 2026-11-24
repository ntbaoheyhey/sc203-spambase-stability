"""Resolve a completed codec owner without treating failed attempts as owners."""
import hashlib
import json
from pathlib import Path
import re


def read(path):
    return json.loads(Path(path).read_text())


def replacement_owner(original, record):
    """Only an explicitly recorded, same-payload, empty-failure recovery is valid."""
    original = Path(original)
    if Path(record['original']) != original:
        raise ValueError('Recovery does not name this original owner')
    replacement = Path(record['replacement'])
    if replacement.parent != original.parent:
        raise ValueError('Recovery must remain in the same job registry')
    for failed in [original, Path(record['failed_recovery'])]:
        if read(failed/'latest-status.json')['status'] != 'ERROR':
            raise ValueError('Cannot replace a running or completed owner')
        receipt = read(failed/'metadata-collection.json')
        if receipt['status'] != 'ERROR' or receipt['files']:
            raise ValueError('Failed owner has output evidence requiring reconciliation')
    old, new = read(original/'spec.json'), read(replacement/'spec.json')
    for key in ['script_sha256', 'payload_sha256', 'kernels', 'datasets', 'gpu', 'timeout_s']:
        if old[key] != new[key]:
            raise ValueError('Recovery changed a scientific/runtime pin: '+key)
    if old['script_sha256'] != record['immutable_script_sha256'] or old['payload_sha256'] != record['immutable_payload_sha256']:
        raise ValueError('Recovery lineage digest mismatch')
    if (original/'inputs.json').read_bytes() != (replacement/'inputs.json').read_bytes():
        raise ValueError('Recovery changed the source partition')
    bootstrap = record['bootstrap']
    data = Path(bootstrap['path']).read_bytes()
    if hashlib.sha256(data).hexdigest() != bootstrap['sha256']:
        raise ValueError('Recovery bootstrap receipt changed')
    if read(replacement/'latest-status.json')['status'] != 'COMPLETE':
        raise ValueError('Replacement not COMPLETE; dependent packaging remains gated')
    receipt = read(replacement/'metadata-collection.json')
    if receipt['status'] != 'COMPLETE' or not receipt['files']:
        raise ValueError('Replacement not collected')
    return replacement


def completed_owner_folders(base, shard):
    base = Path(base)
    pattern = re.compile(r'codec-score-dev-'+str(shard)+r'(?:-4part-[1-4])?')
    originals = sorted(p.parent for p in base.glob('codec-score-dev-'+str(shard)+'*/spec.json')
                       if pattern.fullmatch(p.parent.name))
    if len(originals) not in (1, 4):
        raise ValueError('Expected one legacy owner or four canonical owners')
    if len(originals) == 1 and originals[0].name != 'codec-score-dev-'+str(shard):
        raise ValueError('Incomplete four-part layout')
    records = [read(p) for p in base.glob('codec-dev*/recovery.json')]
    owners = []
    for original in originals:
        matches = [r for r in records if Path(r['original']) == original]
        if read(original/'latest-status.json')['status'] == 'COMPLETE':
            if matches:
                raise ValueError('A completed original must not have a replacement owner')
            owners.append(original)
        else:
            if len(matches) != 1:
                raise ValueError('Unfinished original lacks one explicit recovery lineage')
            owners.append(replacement_owner(original, matches[0]))
    if len(set(owners)) != len(owners):
        raise ValueError('Duplicate codec owner')
    return owners
