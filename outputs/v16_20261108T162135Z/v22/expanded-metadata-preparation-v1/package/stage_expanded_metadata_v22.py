"""Stage Kaggle-expanded original metadata without changing evidence bytes."""
import json
from pathlib import Path

from stage_original_metadata_v22 import require, sha, target_path


def restore_expanded(source_root, listing, listing_pin, output_root):
    source_root, output_root = Path(source_root), Path(output_root)
    require(not (output_root/'STOP').exists(), 'Root STOP')
    require(source_root.is_dir() and not source_root.is_symlink(), 'Invalid expanded metadata root')
    require(Path(listing).is_file() and not Path(listing).is_symlink()
            and sha(listing) == listing_pin['sha256'], 'Member manifest changed')
    manifest = json.loads(Path(listing).read_text())
    require(manifest['schema'] == 'sc203-original-train-dev-metadata-v22'
            and manifest['scientific_metric_calls'] == manifest['audio_files'] == manifest['model_files'] == 0,
            'Original metadata-only inventory required')
    pins = {p['path']: p for p in manifest['files']}
    require(pins and len(pins) == len(manifest['files']), 'Duplicate or empty metadata inventory')
    sources = {name: target_path(source_root, name) for name in pins}
    targets = {name: target_path(output_root, name) for name in pins}
    seen = set()
    for path in source_root.rglob('*'):
        require(not path.is_symlink(), 'Symlink in expanded metadata')
        if path.is_dir():
            continue
        name = path.relative_to(source_root).as_posix()
        require(path.is_file() and name in pins, 'Unexpected expanded member')
        pin = pins[name]
        require(path.stat().st_size == pin['bytes'] and sha(path) == pin['sha256'], 'Expanded member bytes changed')
        seen.add(name)
    require(seen == set(pins), 'Expanded metadata misses original members')
    for name, target in targets.items():
        require(not target.exists() or (target.is_file() and sha(target) == pins[name]['sha256']),
                'Existing evidence differs; preserve it')
    created = reused = 0
    for name, source in sources.items():
        require(not (output_root/'STOP').exists(), 'Root STOP')
        pin, target = pins[name], target_path(output_root, name)
        require(source.is_file() and not source.is_symlink()
                and source.stat().st_size == pin['bytes'] and sha(source) == pin['sha256'],
                'Source changed during restore')
        if target.exists():
            require(target.is_file() and sha(target) == pin['sha256'], 'Evidence changed during restore')
            reused += 1
            continue
        body = source.read_bytes()
        import hashlib
        require(hashlib.sha256(body).hexdigest() == pin['sha256'], 'Source changed during restore')
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(body)
        require(sha(target) == pin['sha256'], 'Restored bytes differ')
        created += 1
    return dict(status='RESTORED_PINNED_EXPANDED_ORIGINAL_METADATA', files=len(pins),
                created=created, reused=reused, members_sha256=listing_pin['sha256'],
                metric_calls=0, model_calls=0, audio_files=0)
