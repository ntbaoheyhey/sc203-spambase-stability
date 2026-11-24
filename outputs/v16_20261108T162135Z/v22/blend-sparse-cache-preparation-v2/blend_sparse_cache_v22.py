"""Verify sparse blend ownership against unchanged original imported seals."""
import hashlib
import json
from pathlib import Path
import shutil

from sonic_panel.fgd_contracts import pinned_json, sha256_file
from sonic_panel.fgd_f0_scoring import verify_collection


def require(value, message):
    if not value:
        raise ValueError(message)


def _owner_from_collection(pin):
    collection = pinned_json(pin)
    suffix = '/blend-frontier-scored/' if collection.get('reused_original_collections') else '/fgd-baseline-scored/'
    owner = dict(collection=pin)
    for key, filename in [('result', 'result.json'), ('run_lock', 'run-lock.json'),
                          ('metric_audit', 'metric-audit.json')]:
        candidates = [p for p in collection['files'] if p['path'].endswith(suffix + filename)]
        require(len(candidates) == 1, 'Exactly one original owner marker required')
        item = candidates[0]
        owner[key] = dict(path=item['path'], sha256=item['sha256'])
    return owner


def _owned_snapshot(root, keys):
    """Inspect only receipted owned requests; incomplete imports are unused."""
    records = {}
    for key in keys:
        parts = key.split('/')
        require(len(parts) == 2 and parts[0] in ('metrics', 'alignment-metrics', 'visqol-metrics')
                and len(parts[1]) == 64 and set(parts[1]) <= set('0123456789abcdef'),
                'Unsafe owned request key')
        folder = root / key
        request = json.loads((folder / 'intent.json').read_text())
        require(hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest() == parts[1],
                'Owned request key differs')
        digest = sha256_file(folder / 'result.json')
        require(json.loads((folder / 'complete.json').read_text())['result_sha256'] == digest,
                'Owned request seal differs')
        result = json.loads((folder / 'result.json').read_text())
        require(result.get('request') == request, 'Owned request result differs')
        records[key] = digest
    return records


def _verify(owner, ancestors=()):
    from audit_metric_cache import snapshot
    identity = (owner['collection']['path'], owner['collection']['sha256'])
    require(identity not in ancestors, 'Cyclic imported provenance')
    data, identities = verify_collection(owner, ('result', 'run_lock', 'metric_audit'))
    collection = pinned_json(owner['collection'])
    result, audit = data['result'], data['metric_audit']
    require(result['metric_audit_sha256'] == owner['metric_audit']['sha256'], 'Metric audit binding changed')
    require(audit['status'] == 'PASS' and audit['pending_intents'] == 0
            and audit['changed_imported_results'] == 0, 'Original audit did not close')
    root = Path(owner['result']['path']).parent.parent
    imports = collection.get('reused_original_collections')
    new = audit['new_request_results']
    local = snapshot(root) if imports is None else _owned_snapshot(root, new)
    locations = {}
    for key, digest in local.items():
        for name in ('intent.json', 'result.json', 'complete.json'):
            path = root / key / name
            require((str(path), sha256_file(path)) in identities, 'Unreceipted local metric seal')
        locations[key] = root
    require(len(new) == audit['new_requests']
            and all(local.get(key) == digest for key, digest in new.items()),
            'Missing or changed originally owned request')
    if imports is None:
        require(len(local) == audit['sealed_requests'] == audit['imported_requests'] + audit['new_requests'],
                'Full original metric seal count differs')
        return root, local, data, locations
    require(collection.get('metadata_only') is True
            and result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER'
            and result['official_split'] == 'train' and result['role'] == 'fgd-dev'
            and result['selection'] is False and result['fresh_test_accessed'] is False,
            'Sparse transport is restricted to original train-dev blend evidence')
    require(collection['new_requests'] == audit['new_requests']
            and collection['imported_requests'] == audit['imported_requests'],
            'Sparse original request counts differ')
    inherited, inherited_locations, seen = {}, {}, set()
    for item in imports:
        pin = item['collection']
        require(pin['path'] not in seen, 'Repeated imported collection')
        seen.add(pin['path'])
        _, seals, prior, paths = _verify(_owner_from_collection(pin), ancestors + (identity,))
        require(item['requests'] == len(seals), 'Imported owner request count differs')
        require(prior['run_lock']['metric_binding'] == data['run_lock']['metric_binding'],
                'Imported metric runtime differs')
        require(prior['run_lock']['visqol'] == data['run_lock']['visqol']
                and prior['result']['manifest_sha256'] == result['manifest_sha256']
                and prior['run_lock']['manifest_sha256'] == data['run_lock']['manifest_sha256']
                and prior['result']['official_split'] == 'train'
                and prior['result']['role'] == 'fgd-dev'
                and prior['result']['selection'] is False
                and prior['result']['fresh_test_accessed'] is False,
                'Imported scope or perceptual runtime differs')
        for key, digest in seals.items():
            require(key not in inherited or inherited[key] == digest, 'Conflicting imported seals')
            inherited[key] = digest
            inherited_locations.setdefault(key, paths[key])
    require(len(inherited) == audit['imported_requests'], 'Incomplete imported support')
    require(not set(new).intersection(inherited), 'Original owner duplicated an inherited request')
    combined = dict(inherited, **new)
    require(len(combined) == audit['sealed_requests'], 'Incomplete combined support')
    require(all(combined.get(key) == digest for key, digest in local.items()),
            'Local extra seal lacks original provenance')
    require(set(local).difference(new) <= set(inherited), 'Unowned local request')
    # A prior interrupted broad collector may have fetched only some original
    # imported files. They are never a source for execution. Validate complete
    # JSON bytes against their unchanged original owner and preserve leftovers.
    for directory in ('metrics', 'alignment-metrics', 'visqol-metrics'):
        base = root / directory
        if not base.exists():
            continue
        for folder in base.iterdir():
            key = directory + '/' + folder.name
            require(folder.is_dir() and key in combined, 'Unowned extra metric directory')
            if key in new:
                continue
            for name in ('intent.json', 'result.json', 'complete.json'):
                path = folder / name
                if path.exists():
                    original = inherited_locations[key] / key / name
                    require(path.is_file() and sha256_file(path) == sha256_file(original),
                            'Unused imported partial collection conflicts with original')
    inherited_locations.update({key: locations[key] for key in new})
    return root, combined, data, inherited_locations


def verified_cache_root(owner):
    root, seals, data, _ = _verify(owner)
    return root, seals, data


def import_verified_cache(owner, destination=Path('.')):
    _, seals, data, locations = _verify(owner)
    destination = Path(destination)
    # Preflight every existing destination before creating any new file.
    prepared = []
    for key in sorted(seals):
        for name in ('intent.json', 'result.json', 'complete.json'):
            source = locations[key] / key / name
            target = destination / key / name
            require(not target.is_symlink(), 'Destination symlink refused')
            require(not target.exists() or (target.is_file()
                    and sha256_file(target) == sha256_file(source)),
                    'Conflicting destination evidence; preserve it')
            prepared.append((source, target, sha256_file(source)))
    for source, target, digest in prepared:
        require(sha256_file(source) == digest, 'Original source changed during transport')
        if target.exists():
            require(sha256_file(target) == digest, 'Destination changed during transport')
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with source.open('rb') as incoming, target.open('xb') as outgoing:
            shutil.copyfileobj(incoming, outgoing)
        require(sha256_file(target) == digest, 'Copied seal changed')
    return seals, data
