"""Restore only pinned metadata bytes, refusing traversal, conflicts or replay."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def target_path(root, name):
    require(isinstance(name, str) and name, 'Missing logical metadata path')
    logical = PurePosixPath(name)
    require(not logical.is_absolute() and '..' not in logical.parts and str(logical) == name
            and '\\' not in name and logical.suffix in {'.json','.jsonl','.txt','.log'},
            'Unsafe metadata member')
    target = Path(root)/name
    require(target.resolve().is_relative_to(Path(root).resolve()) and not target.is_symlink(),
            'Metadata destination escapes root')
    return target


def restore(archive, archive_pin, listing, listing_pin, output_root):
    require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
    require(Path(archive).stat().st_size == archive_pin['bytes'] and sha(archive) == archive_pin['sha256'],
            'Archive bytes changed')
    require(sha(listing) == listing_pin['sha256'], 'Member manifest changed')
    manifest = json.loads(Path(listing).read_text())
    require(manifest['schema'] == 'sc203-original-train-dev-metadata-v22'
            and manifest['scientific_metric_calls'] == manifest['audio_files'] == manifest['model_files'] == 0,
            'Original metadata-only inventory required')
    pins = {pin['path']:pin for pin in manifest['files']}
    require(pins and len(pins) == len(manifest['files']), 'Duplicate or empty metadata inventory')
    targets = {name:target_path(output_root, name) for name in pins}
    observed = set()
    # Validate all archive members and all existing destinations before writes.
    with tarfile.open(archive, 'r:gz') as stream:
        for member in stream:
            require(member.isfile() and member.name in pins and member.name not in observed,
                    'Unexpected, duplicate or nonregular archive member')
            pin = pins[member.name]
            require(member.size == pin['bytes'], 'Member size changed')
            body = stream.extractfile(member).read()
            require(hashlib.sha256(body).hexdigest() == pin['sha256'], 'Member hash changed')
            target = targets[member.name]
            require(not target.exists() or (target.is_file() and sha(target) == pin['sha256']),
                    'Existing evidence differs; preserve it')
            observed.add(member.name)
    require(observed == set(pins), 'Archive misses original metadata')
    created = reused = 0
    with tarfile.open(archive, 'r:gz') as stream:
        for member in stream:
            require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
            pin = pins[member.name]
            target = target_path(output_root, member.name)
            body = stream.extractfile(member).read()
            require(hashlib.sha256(body).hexdigest() == pin['sha256'], 'Archive changed during restore')
            if target.exists():
                require(target.is_file() and sha(target) == pin['sha256'], 'Evidence changed during restore')
                reused += 1
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('xb') as outgoing:
                    outgoing.write(body)
                require(sha(target) == pin['sha256'], 'Restored bytes differ')
                created += 1
    return dict(status='RESTORED_PINNED_ORIGINAL_METADATA',files=len(pins),created=created,reused=reused,
                archive_sha256=archive_pin['sha256'],members_sha256=listing_pin['sha256'],
                metric_calls=0,model_calls=0,audio_files=0)
