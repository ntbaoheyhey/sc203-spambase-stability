"""Import hash-verified per-job run rows without duplicates or silent conflicts."""
import argparse
import csv
import fcntl
import hashlib
import io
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


def registry_paths(target):
    target = Path(target)
    return ([target] if target.exists() else []) + sorted(target.with_suffix('.parts').glob('part-*.csv'))


def read_registry(target):
    rows = []
    for path in registry_paths(target):
        if path.stat().st_size:
            with path.open(newline='', encoding='utf-8') as stream:
                rows.extend(read_rows(stream))
    return rows


def encode_rows(rows, header=False):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=FIELDS)
    if header:
        writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def import_manifest(manifest_path, target, root='.', max_bytes=4_900_000, allow_asr_checkpoint=False, allow_e2m_checkpoint=False, allow_full40_checkpoint=False):
    manifest_path, target, root = Path(manifest_path), Path(target), Path(root)
    manifest = json.loads(manifest_path.read_text())
    checkpoint_items=None
    e2m_partial = manifest['status'] != 'COMPLETE' and allow_e2m_checkpoint
    full40_partial = manifest['status'] != 'COMPLETE' and allow_full40_checkpoint
    if sum([allow_asr_checkpoint, allow_e2m_checkpoint, allow_full40_checkpoint]) > 1:
        raise ValueError('Select one checkpoint type')
    if allow_full40_checkpoint and not full40_partial:
        raise ValueError('Full40 checkpoint import requires a terminal partial origin')
    if manifest['status'] != 'COMPLETE' and not e2m_partial and not full40_partial:
        if not allow_asr_checkpoint:
            raise ValueError('Import only COMPLETE jobs; retain failures in manifest')
        if (manifest['status']!='CANCEL_ACKNOWLEDGED' or manifest.get('code')!='EINT'
                or manifest.get('failure_class')!='runtime_forecast'):
            raise ValueError('ASR checkpoint requires an acknowledged runtime cap')
        evidence=[e for e in manifest['outputs'] if e['path'].endswith('/intelligibility/records.jsonl')]
        if len(evidence)!=1:raise ValueError('ASR checkpoint records missing')
        path=root/evidence[0]['path']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=evidence[0]['sha256']:
            raise ValueError('ASR checkpoint hash mismatch')
        records=[json.loads(line) for line in path.read_text().splitlines()]
        checkpoint_items=set()
        for row in records:
            if row['source_id'] not in manifest['source_ids'] or row['substrate'] not in ['C','Cv'] or row['view']!='whole':
                raise ValueError('ASR checkpoint identity mismatch')
            identity=f"{row['source_id']}:{row['substrate']}:{row['case']}:{row['injection_code']}:{row['level']}:{int(row['swapped'])}"
            if identity in checkpoint_items:raise ValueError('Duplicate ASR checkpoint measurement')
            checkpoint_items.add(identity)
        if not checkpoint_items:raise ValueError('Empty ASR checkpoint')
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
    if e2m_partial:
        try:
            from e2m_checkpoint import normalize_checkpoint
        except ImportError:
            from src.v25.toolkit.e2m_checkpoint import normalize_checkpoint
        incoming = normalize_checkpoint(manifest, incoming, root)
    if full40_partial:
        try:
            from full40_checkpoint import normalize_manifest
        except ImportError:
            from src.v25.toolkit.full40_checkpoint import normalize_manifest
        incoming = normalize_manifest(manifest, incoming, root, manifest_path)
    if checkpoint_items is not None:
        actual=[json.loads(row['other_params_json'])['item_id'] for row in incoming.values()]
        if len(actual)!=len(set(actual)) or set(actual)!=checkpoint_items:
            raise ValueError('ASR checkpoint registry coverage mismatch')
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        existing = read_registry(target)
        index = {r['run_id']: r for r in existing}
        if len(index) != len(existing):
            raise ValueError('Existing registry already contains duplicate run_id')
        for key, row in incoming.items():
            if key in index and index[key] != row:
                raise ValueError('Conflicting existing run_id: '+key)
        new = [row for key, row in incoming.items() if key not in index]
        header = encode_rows([], header=True)
        encoded = [encode_rows([row]) for row in new]
        if any(len(header)+len(row)>max_bytes for row in encoded):
            raise ValueError('A single registry row exceeds the file budget')
        paths = registry_paths(target)
        destination = paths[-1]
        part = len(paths)-1
        # The base remains the shared lock anchor even when the next row spills.
        for row in encoded:
            size = destination.stat().st_size if destination.exists() else 0
            if size + (0 if size else len(header)) + len(row) > max_bytes:
                part += 1
                destination = target.with_suffix('.parts')/f'part-{part:05d}.csv'
                destination.parent.mkdir(parents=True, exist_ok=True)
                assert not destination.exists(), 'Unexpected registry part collision'
                size = 0
            with destination.open('ab') as output:
                if not size:
                    output.write(header)
                output.write(row)
                output.flush()
                os.fsync(output.fileno())
        receipts = []
        for path in registry_paths(target):
            with path.open(newline='', encoding='utf-8') as source:
                count = len(read_rows(source)) if path.stat().st_size else 0
            receipts.append(dict(path=str(path),rows=count,bytes=path.stat().st_size,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        receipt = target.with_suffix('.index.json')
        temporary = receipt.with_suffix('.tmp')
        temporary.write_text(json.dumps(dict(schema=FIELDS,files=receipts,
            total_rows=len(existing)+len(new),max_file_bytes=max_bytes),indent=2)+'\n')
        os.replace(temporary,receipt)
    return dict(imported=len(new), already_present=len(incoming)-len(new),
                total=len(existing)+len(new), manifest=str(manifest_path),
                partial_checkpoint=checkpoint_items is not None or e2m_partial or full40_partial,job_status=manifest['status'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('manifest', nargs='+')
    parser.add_argument('--registry', default='outputs/v25/RUN_REGISTRY.csv')
    parser.add_argument('--root', default='.')
    parser.add_argument('--allow-asr-checkpoint',action='store_true')
    parser.add_argument('--allow-e2m-checkpoint',action='store_true')
    parser.add_argument('--allow-full40-checkpoint',action='store_true')
    args = parser.parse_args()
    for path in args.manifest:
        print(json.dumps(import_manifest(path, args.registry, args.root,allow_asr_checkpoint=args.allow_asr_checkpoint,
            allow_e2m_checkpoint=args.allow_e2m_checkpoint,allow_full40_checkpoint=args.allow_full40_checkpoint)))


if __name__ == '__main__':
    main()
