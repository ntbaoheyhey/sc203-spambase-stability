"""Import hash-verified per-job run rows without duplicates or silent conflicts."""
import argparse
import csv
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path

try:
    from runlog import FIELDS
except ImportError:
    from src.v25.engine.runlog import FIELDS


def read_rows(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != FIELDS:
        raise ValueError('RUN_REGISTRY schema mismatch')
    rows = list(reader)
    for row in rows:
        if set(row) != set(FIELDS) or any(v is None for v in row.values()):
            raise ValueError('Malformed registry row')
        if not row['run_id']:
            raise ValueError('Missing run_id')
        for field in ['wall_s', 's_per_item', 'gpu_h']:
            if row[field] and (not math.isfinite(float(row[field])) or float(row[field]) < 0):
                raise ValueError('Invalid resource value: '+field)
        if row['other_params_json']:
            json.loads(row['other_params_json'])
    return rows


def import_manifest(manifest_path, target, root='.'):
    manifest_path, target, root = Path(manifest_path), Path(target), Path(root)
    manifest = json.loads(manifest_path.read_text())
    if manifest['status'] != 'COMPLETE':
        raise ValueError('Import only COMPLETE jobs; retain failures in manifest')
    entries = [e for e in manifest['outputs'] if Path(e['path']).name == 'RUN_REGISTRY.csv']
    if not entries:
        raise ValueError('No verified per-run CSV in manifest')
    incoming = {}
    for entry in entries:
        path = root / entry['path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
            raise ValueError('Registry input hash mismatch')
        with path.open(newline='') as stream:
            for row in read_rows(stream):
                if row['account'] != manifest['account'] or row['code_commit'] != manifest['code_commit']:
                    raise ValueError('Run provenance differs from manifest')
                previous = incoming.get(row['run_id'])
                if previous is not None and previous != row:
                    raise ValueError('Conflicting run_id in job output')
                incoming[row['run_id']] = row
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        existing = read_rows(stream) if target.stat().st_size else []
        index = {r['run_id']: r for r in existing}
        if len(index) != len(existing):
            raise ValueError('Existing registry already contains duplicate run_id')
        for key, row in incoming.items():
            if key in index and index[key] != row:
                raise ValueError('Conflicting existing run_id: '+key)
        new = [row for key, row in incoming.items() if key not in index]
        stream.seek(0, os.SEEK_END)
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if stream.tell() == 0:
            writer.writeheader()
        writer.writerows(new)
        stream.flush()
        os.fsync(stream.fileno())
    return dict(imported=len(new), already_present=len(incoming)-len(new),
                total=len(existing)+len(new), manifest=str(manifest_path))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest', nargs='+')
    parser.add_argument('--registry', default='outputs/v25/RUN_REGISTRY.csv')
    parser.add_argument('--root', default='.')
    args = parser.parse_args()
    for path in args.manifest:
        print(json.dumps(import_manifest(path, args.registry, args.root)))


if __name__ == '__main__':
    main()
