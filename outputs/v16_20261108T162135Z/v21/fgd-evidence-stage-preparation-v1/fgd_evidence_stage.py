"""Stage byte-identical metadata at its original logical paths in a fresh job.

No remote API, model, metric, audio transfer, or scientific gate is implemented.
The caller must bind a committed plan; all original pins remain unchanged.
"""
import hashlib
import json
from pathlib import Path, PurePosixPath


SUFFIXES = {'.json', '.jsonl', '.txt', '.log'}


def require(value, message):
    if not value:
        raise ValueError(message)


def relative(value):
    require(isinstance(value, str), 'Metadata path must be text')
    path = PurePosixPath(value)
    require(value and not path.is_absolute() and '..' not in path.parts
            and '\\' not in value and str(path) == value,
            'Unsafe metadata path')
    return path


def contained(root, value):
    path = Path(root) / relative(value)
    require(path.resolve().is_relative_to(Path(root).resolve()), 'Metadata path escapes root')
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned_bytes(path, pin):
    require(path.is_file(), 'Pinned metadata is missing')
    data = path.read_bytes()
    require(digest(data) == pin['sha256'], 'Pinned metadata hash mismatch')
    if 'bytes' in pin:
        require(len(data) == pin['bytes'], 'Pinned metadata size mismatch')
    return data


def stage_evidence(plan, payload_root, input_root, output_root):
    """Validate every source/destination before creating any metadata file."""
    require(plan.get('schema') == 'sc203-fgd-evidence-stage-v1'
            and plan.get('metric_calls') == plan.get('model_calls') == 0,
            'Metadata-only staging plan required')
    require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
    prepared, sources = {}, {}

    def add(logical, source, pin):
        require(relative(logical).suffix in SUFFIXES, 'Only metadata files may be staged')
        require(logical not in prepared, 'Duplicate logical metadata ownership')
        data = pinned_bytes(source, pin)
        target = contained(output_root, logical)
        require(not target.is_symlink(), 'Destination symlink refused')
        require(not target.exists() or (target.is_file() and target.read_bytes() == data),
                'Existing evidence differs; preserved unchanged')
        prepared[logical] = (target, data)
        sources[logical] = (source, pin)

    embedded = plan.get('embedded', [])
    require(embedded, 'Bound embedded evidence required')
    for pin in embedded:
        add(pin['path'], contained(payload_root, pin['payload_path']), pin)
    for owner in plan.get('owners', []):
        collection_pin = owner['collection']
        collection_name = collection_pin['path']
        require(collection_name in prepared, 'Original collection must be embedded')
        collection_data = prepared[collection_name][1]
        require(digest(collection_data) == collection_pin['sha256'], 'Collection binding changed')
        collection = json.loads(collection_data)
        require(collection['status'] == 'COMPLETE' and collection['files'],
                'Complete original collection required')
        marker = relative(owner['marker_relative'])
        require(marker.suffix == '.json', 'Original result marker must be JSON')
        prefix = str(relative(owner['logical_root'])) + '/'
        pins = collection['files']
        by_path = {pin['path']: pin for pin in pins}
        require(len(by_path) == len(pins), 'Duplicate original collected path')
        marker_pin = by_path.get(prefix + str(marker))
        require(marker_pin and marker_pin['sha256'] == owner['marker_sha256'],
                'Marker absent from original collection')
        candidates = []
        for path in Path(input_root).rglob(marker.name):
            if path.is_file() and tuple(path.parts[-len(marker.parts):]) == marker.parts:
                if digest(path.read_bytes()) == marker_pin['sha256']:
                    candidates.append(path)
        require(len(candidates) == 1, 'Exactly one original mounted result required')
        mount = candidates[0]
        for _ in marker.parts:
            mount = mount.parent
        require(mount.resolve().is_relative_to(Path(input_root).resolve()), 'Mount escapes input root')
        for pin in pins:
            logical = pin['path']
            require(logical.startswith(prefix), 'Collected path belongs to another owner')
            member = logical[len(prefix):]
            add(logical, contained(mount, member), pin)
    # No preflight failure above can leave newly staged metadata behind.
    for logical, (source, pin) in sources.items():
        require(pinned_bytes(source, pin) == prepared[logical][1], 'Source changed during staging')
    created, reused = [], []
    for logical, (target, data) in sorted(prepared.items()):
        require(not (Path(output_root)/'STOP').exists(), 'Root STOP')
        contained(output_root, logical)
        require(not target.is_symlink(), 'Destination symlink refused')
        if target.exists():
            require(target.is_file() and target.read_bytes() == data,
                    'Existing evidence differs; preserved unchanged')
            reused.append(logical)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as stream:
            stream.write(data)
        require(target.read_bytes() == data, 'Staged metadata bytes differ')
        created.append(logical)
    return dict(status='STAGED_ORIGINAL_METADATA_BYTES', created=created, reused=reused,
                files=len(prepared), hashes={key:digest(value[1]) for key,value in prepared.items()},
                metric_calls=0, model_calls=0, audio_files=0, scientific_gate_opened=False)
