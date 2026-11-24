"""Seal and safely import exact JSON/text metadata; no audio or metric calls."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

SUFFIXES = {'.json','.jsonl','.txt','.log'}


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): h.update(block)
    return h.hexdigest()


def relative(value):
    path = PurePosixPath(value)
    if not value or path.is_absolute() or '..' in path.parts or '\\' in value or str(path) != value or path.suffix not in SUFFIXES:
        raise ValueError('Unsafe metadata path')
    return path


def owner_name(name):
    if not re.fullmatch(r'extension-score-[1-6]-[12]',name):
        raise ValueError('Unknown original extension score owner')
    return name


def export_metadata(name, root=Path('.')):
    owner_name(name)
    root = Path(root)
    result = root/'ablation-scored/result.json'
    if json.loads(result.read_text())['status'] != 'COMPLETE':
        raise ValueError('Only complete original scoring metadata may be archived')
    files = []
    paths = sorted(p for p in root.rglob('*') if p.is_file() and p.suffix in SUFFIXES)
    if any(p.name == 'sealed-metadata.json' for p in paths):
        raise ValueError('Preserve original archive manifest')
    archive = root/'sealed-metadata.tar.gz'
    with archive.open('xb') as handle, tarfile.open(fileobj=handle,mode='w:gz') as stream:
        for source in paths:
            value = source.relative_to(root).as_posix()
            relative(value)
            source.resolve().relative_to(root.resolve())
            if source.is_symlink(): raise ValueError('Symlink metadata forbidden')
            digest,size = sha(source),source.stat().st_size
            info = tarfile.TarInfo(name+'/'+value)
            info.size,info.mode,info.mtime = size,0o644,0
            with source.open('rb') as reader: stream.addfile(info,reader)
            if sha(source) != digest: raise ValueError('Original metadata changed while archiving')
            files.append(dict(path=value,sha256=digest,bytes=size))
    record = dict(schema='SC203_EXACT_EXTENSION_METADATA_V1',name=name,status='COMPLETE_ORIGINAL_METADATA_ARCHIVE',
        original_result_sha256=sha(result),files=files,
        archive=dict(path=archive.name,sha256=sha(archive),bytes=archive.stat().st_size),
        metric_calls=0,audio_files_copied=0)
    with (root/'sealed-metadata.json').open('x') as stream:
        json.dump(record,stream,indent=2);stream.write('\n')
    return record


def verify_archive(archive, record):
    name = owner_name(record['name'])
    if record['status'] != 'COMPLETE_ORIGINAL_METADATA_ARCHIVE': raise ValueError('Incomplete archive')
    archive = Path(archive)
    if archive.stat().st_size != record['archive']['bytes'] or sha(archive) != record['archive']['sha256']:
        raise ValueError('Archive hash/size mismatch')
    expected = {}
    for row in record['files']:
        key = name+'/'+str(relative(row['path']))
        if key in expected or row['bytes'] < 0: raise ValueError('Duplicate or invalid inventory')
        expected[key] = row
    if name+'/ablation-scored/result.json' not in expected: raise ValueError('Missing original result')
    with tarfile.open(archive,'r:gz') as stream:
        members = stream.getmembers()
        if len(members) != len(expected) or {m.name for m in members} != set(expected):
            raise ValueError('Archive inventory mismatch')
        for member in members:
            row = expected[member.name]
            if not member.isfile() or member.issym() or member.islnk() or member.size != row['bytes']:
                raise ValueError('Unsafe or mismatched member')
            if hashlib.sha256(stream.extractfile(member).read()).hexdigest() != row['sha256']:
                raise ValueError('Member hash mismatch')
            if row['path'] == 'ablation-scored/result.json' and row['sha256'] != record['original_result_sha256']:
                raise ValueError('Original summary mismatch')
    return expected


def import_verified(archive, record, output):
    expected = verify_archive(archive,record)
    output = Path(output)
    for row in expected.values():
        target = output/row['path']
        target.resolve().relative_to(output.resolve())
        if target.is_symlink() or (target.exists() and (not target.is_file() or sha(target) != row['sha256'])):
            raise ValueError('Existing original evidence differs; nothing overwritten')
    output.mkdir(parents=True,exist_ok=True)
    with tarfile.open(archive,'r:gz') as stream:
        for member in stream.getmembers():
            row = expected[member.name]
            target = output/row['path']
            if target.exists(): continue
            data = stream.extractfile(member).read()
            if hashlib.sha256(data).hexdigest() != row['sha256']: raise ValueError('Archive changed during import')
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as handle: handle.write(data)
    return sorted([dict(path=str(output/r['path']),sha256=r['sha256'],bytes=r['bytes']) for r in expected.values()],key=lambda r:r['path'])
