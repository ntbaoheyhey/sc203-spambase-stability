"""Hash-verified W.2 cache transport and exact original F0 window lookup.

No model, metric, sampling change, credentials or remote mutation interface.
This fixed 77-step cache cannot supply an unbound F1 schedule.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tarfile


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def safe_member(name):
    require(isinstance(name, str) and name and '\\' not in name, 'Invalid member name')
    path = PurePosixPath(name)
    require(not path.is_absolute() and '..' not in path.parts and '.' not in path.parts
            and str(path) == name, 'Unsafe or noncanonical member')
    return path


def pinned_file(path, pin):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), 'Missing or linked pinned file')
    require(path.stat().st_size == pin['size'] and sha(path) == pin['sha256'], 'Pinned file bytes differ')
    return path


def unpack_verified_cache(archive, package_path, package_sha256, destination):
    """Preserve incomplete output; reuse only a fully verified original tree."""
    require(not Path('STOP').exists(), 'Root STOP')
    package_path = Path(package_path)
    require(package_path.is_file() and not package_path.is_symlink()
            and sha(package_path) == package_sha256, 'Unbound package manifest')
    package = json.loads(package_path.read_text())
    require(package['status'] == 'VERIFIED_ORIGINAL_F0_ARCHIVE'
            and package['official_split'] == 'train'
            and package['model_calls'] == package['metric_calls'] == 0,
            'Original official-train package required')
    pins = {}
    for pin in package['files']:
        name = str(safe_member(pin['path']))
        require(name not in pins, 'Duplicate package member')
        require(type(pin['size']) is int and pin['size'] >= 0, 'Invalid member size')
        pins[name] = pin
    require({'manifest.json', 'sigma.json'} <= set(pins), 'Missing original manifest/sigma')
    pinned_file(archive, package['archive'])
    root = Path(destination)
    require(not root.is_symlink(), 'Linked cache destination')
    receipt_path = root / 'mounted-verification.json'
    if root.exists():
        require(receipt_path.is_file() and not receipt_path.is_symlink(),
                'Partial output retained; do not replay or overwrite')
        prior = json.loads(receipt_path.read_text())
        require(prior['status'] == 'PASS_PREPARED_F0_MOUNT'
                and prior['package_sha256'] == package_sha256, 'Different cache receipt')
        found = set()
        for path in root.rglob('*'):
            require(not path.is_symlink(), 'Linked cache member/directory')
            if path.is_file() and path != receipt_path:
                found.add(path.relative_to(root).as_posix())
        require(found == set(pins), 'Changed mounted cache inventory')
        for name, pin in pins.items():
            pinned_file(root / name, pin)
        return prior
    with tarfile.open(archive, 'r') as tar:
        members = tar.getmembers()
        require(len(members) == len(pins), 'Archive member count differs')
        seen = set()
        for member in members:
            name = str(safe_member(member.name))
            require(member.isfile() and name not in seen and name in pins,
                    'Archive contains duplicate/extra/nonfile member')
            require(member.size == pins[name]['size'], 'Archive member size differs')
            seen.add(name)
        require(seen == set(pins), 'Archive inventory differs')
        root.mkdir(parents=True, exist_ok=False)
        for member in members:
            require(not Path('STOP').exists(), 'Root STOP')
            target = root / member.name
            target.parent.mkdir(parents=True, exist_ok=True)
            with tar.extractfile(member) as incoming, target.open('xb') as outgoing:
                shutil.copyfileobj(incoming, outgoing)
            pinned_file(target, pins[member.name])
    receipt = dict(status='PASS_PREPARED_F0_MOUNT', package_sha256=package_sha256,
                   archive_sha256=package['archive']['sha256'], members=len(pins),
                   member_bytes=sum(p['size'] for p in pins.values()), official_split='train',
                   model_calls=0, metric_calls=0, training_steps=0)
    with receipt_path.open('x') as stream:
        json.dump(receipt, stream, indent=2)
        stream.write('\n')
    return receipt


class PreparedF0Windows:
    """Use only original sample IDs, offsets, steps and bytes; no resampling."""

    def __init__(self, root, *, prepared_manifest_sha256, replay_path, replay_sha256,
                 bindings, train_manifest_path):
        self.root = Path(root)
        require(not Path('STOP').exists(), 'Root STOP')
        require(not self.root.is_symlink() and self.root.is_dir(), 'Missing/linked cache root')
        path = self.root / 'manifest.json'
        require(path.is_file() and not path.is_symlink()
                and sha(path) == prepared_manifest_sha256, 'Prepared manifest hash mismatch')
        replay_path = Path(replay_path)
        require(replay_path.is_file() and not replay_path.is_symlink()
                and sha(replay_path) == replay_sha256, 'Original replay hash mismatch')
        replay = json.loads(replay_path.read_text())
        require(replay['status'] == 'PASS_EXACT_ORIGINAL_F0_SAMPLER_REPLAY'
                and replay['tests'] == 9 and replay['violations'] == []
                and replay['hop'] == 2048 and replay['seed'] == 20261111
                and replay['arms']['FGD'] == replay['arms']['DFT']
                and replay['arms']['FGD']['steps'] == 77
                and replay['arms']['FGD']['windows'] == 308
                and replay['prepared_manifest']['sha256'] == prepared_manifest_sha256,
                'W.1 exact original replay must pass')
        manifest = json.loads(path.read_text())
        require(manifest['status'] == 'PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC'
                and manifest['official_split'] == 'train'
                and manifest['model_calls'] == manifest['metric_calls'] == manifest['new_encodings'] == 0,
                'Original preparation required')
        for key in ('original_manifest', 'original_cache', 'sigma', 'training'):
            require(manifest[key] == bindings[key], 'Original binding differs: ' + key)
        cfg = manifest['training']
        require(cfg['max_steps'] == 77 and cfg['batch_size'] == 4 and cfg['latent_window'] == 64
                and cfg['seed'] == 20261111 and cfg['dtype'] == 'float32', 'F0 schedule differs')
        train_manifest_path = Path(train_manifest_path)
        require(train_manifest_path.is_file() and not train_manifest_path.is_symlink()
                and sha(train_manifest_path) == bindings['original_manifest']['sha256'],
                'Original train manifest hash mismatch')
        train_manifest = json.loads(train_manifest_path.read_text())
        require(train_manifest['role'] == 'fgd-train' and train_manifest['sources'] == 570,
                'Complete original train manifest required')
        rows = train_manifest['rows']
        require(len(rows) == len({r['id'] for r in rows}) == 3990
                and len({r['source_id'] for r in rows}) == 570
                and all(r['role'] == 'fgd-train' and r['official_split'] == 'train' for r in rows),
                'Original source/split support differs')
        self.rows, self.cfg, self.windows = rows, cfg, {}
        for record in manifest['window_records']:
            identity = record['identity']
            key = (identity['step'], identity['index'])
            require(key not in self.windows and set(record['files']) == {'X', 'C', 'EC'},
                    'Duplicate or incomplete window')
            require(identity['audio_bounds'] == [identity['offset'] * 2048,
                    (identity['offset'] + 64) * 2048] and 0 <= identity['offset'] <= 645 - 64,
                    'Window exceeds original latent/audio bounds')
            for pin in record['files'].values():
                safe_member(pin['path'])
            self.windows[key] = record
        require(set(self.windows) == {(s, i) for s in range(1, 78) for i in range(4)},
                'Incomplete exact original schedule')
        require(len(manifest['full_ec']) == len({r['source_id'] for r in manifest['full_ec']}) == 570,
                'Complete original clean latent inventory required')
        require(sha(self.root / 'sigma.json') == bindings['sigma']['sha256'], 'Original sigma changed')

    def load(self, step, index):
        import numpy as np
        from sonic_panel.paired_decoder_training import window_schedule
        require(not Path('STOP').exists(), 'Root STOP')
        require(type(step) is int and type(index) is int and (step, index) in self.windows,
                'Unbound step/index; this cache cannot supply another F1 schedule')
        record = self.windows[(step, index)]
        expected = window_schedule(self.rows, self.cfg['seed'], step, 4, 645, 64)[index]
        require(all(record['identity'].get(k) == v for k, v in expected.items()),
                'Prepared window differs from original sampler')
        arrays = {}
        for key in ('X', 'C', 'EC'):
            pin = record['files'][key]
            path = self.root / str(safe_member(pin['path']))
            require(path.resolve().is_relative_to(self.root.resolve()), 'Cache member escapes through link')
            for parent in path.parents:
                if parent == self.root:
                    break
                require(not parent.is_symlink(), 'Linked cache member directory')
            value = np.load(pinned_file(path, pin), allow_pickle=False)
            shape = (64, 64) if key == 'EC' else (2, 64 * 2048)
            require(value.shape == shape and value.dtype == np.float32 and np.isfinite(value).all(),
                    'Invalid prepared window tensor')
            header = json.dumps(dict(shape=list(value.shape), dtype=str(value.dtype)), sort_keys=True).encode()
            digest = hashlib.sha256(header + b'\n' + np.ascontiguousarray(value).tobytes()).hexdigest()
            require(digest == record['identity'][key], 'Window array differs from original replay')
            arrays[key] = value
        return arrays['X'], arrays['C'], arrays['EC']
