"""Validate all archive members before importing byte-identical metadata."""
import hashlib
from pathlib import Path
import tarfile
from ablation_metadata_worker import safe_relative, sha, SUFFIXES


def verified_members(archive, record):
    archive=Path(archive)
    pin=record['archive']
    if archive.stat().st_size!=pin['bytes'] or sha(archive)!=pin['sha256']:
        raise ValueError('Archive bytes or SHA256 mismatch')
    owner=record['name']
    if '/' in owner or '\\' in owner or owner not in {'ablation-score-1-'+str(i) for i in range(1, 5)}:
        raise ValueError('Invalid original owner')
    expected={}
    for row in record['files']:
        relative=safe_relative(row['path'])
        if relative.suffix not in SUFFIXES or row['bytes']<0:
            raise ValueError('Non-metadata or invalid member size')
        key=owner+'/'+str(relative)
        if key in expected:
            raise ValueError('Duplicate expected member')
        expected[key]=row
    if owner+'/ablation-scored/result.json' not in expected:
        raise ValueError('Missing original summary')
    with tarfile.open(archive,'r:gz') as stream:
        members=stream.getmembers()
        if len(members)!=len(expected) or {m.name for m in members}!=set(expected):
            raise ValueError('Archive inventory mismatch')
        for member in members:
            row=expected[member.name]
            if not member.isfile() or member.issym() or member.islnk() or member.size!=row['bytes']:
                raise ValueError('Unsafe member type or size mismatch')
            data=stream.extractfile(member).read()
            if hashlib.sha256(data).hexdigest()!=row['sha256']:
                raise ValueError('Original member SHA256 mismatch')
            if row['path']=='ablation-scored/result.json' and row['sha256']!=record['original_result_sha256']:
                raise ValueError('Original summary identity mismatch')
    return expected


def import_verified(archive, record, output):
    expected=verified_members(archive,record)
    output=Path(output)
    # Refuse any conflicting existing byte before writing one new file.
    for row in expected.values():
        target=output/row['path']
        target.resolve().relative_to(output.resolve())
        if target.is_symlink() or (target.exists() and (not target.is_file() or sha(target)!=row['sha256'] or target.stat().st_size!=row['bytes'])):
            raise ValueError('Existing original metadata differs; preserved unchanged')
    output.mkdir(parents=True,exist_ok=True)
    with tarfile.open(archive,'r:gz') as stream:
        for member in stream.getmembers():
            row=expected[member.name]
            target=output/row['path']
            if target.exists():
                continue
            data=stream.extractfile(member).read()
            if hashlib.sha256(data).hexdigest()!=row['sha256']:
                raise ValueError('Archive changed during import')
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as handle:
                handle.write(data)
    files=[]
    for row in expected.values():
        path=output/row['path']
        if sha(path)!=row['sha256'] or path.stat().st_size!=row['bytes']:
            raise ValueError('Imported metadata SHA256/size mismatch')
        files.append(dict(path=str(path),sha256=row['sha256'],bytes=row['bytes']))
    return sorted(files,key=lambda row:row['path'])
