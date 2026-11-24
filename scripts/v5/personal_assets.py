"""Prepare and create private personal copies with locked content and SDK identity checks."""

import argparse
import os
from pathlib import Path
import zipfile

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json
from sonic_refine.offline_assets import REVISIONS, REPOSITORIES

ROOT = Path('outputs/v5_panel_20261106T025157Z')
OFFLINE_SHA = '637582f00974fd9bca1afe5e11928ad92df13b05961e6cb86b7be085cb13664e'
DEVELOPMENT_SHA = '4132958b57004be3849d81050bc4bf71e7a3b6a6523118894f89c1c069c27a38'


def archive_files(destination, files):
    if destination.exists():
        raise ValueError('Preserve existing archive; reconcile its build receipt')
    temporary = destination.with_suffix('.part')
    with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_STORED, allowZip64=True) as archive:
        for name, path in sorted(files.items()):
            archive.write(path, name)
    temporary.replace(destination)


def prepare(kind, source, out, phase="b2"):
    payload = out / 'payload'
    payload.mkdir(parents=True, exist_ok=True)
    files = {}
    if kind == 'frozen':
        if sha(source / 'SC203_ASSETS.json') != 'db7ec26647a678a0d1b7a757bedc81500765514fd0548ba39f740b8208bc22e1':
            raise ValueError('Frozen asset manifest differs from verified B0')
        manifest = read_json(source / 'SC203_ASSETS.json')
        expected = {role: {'repo': REPOSITORIES[role], 'revision': revision}
                    for role, revision in REVISIONS.items()}
        if manifest['models'] != expected:
            raise ValueError('Frozen model revisions differ from B0')
        for item in manifest['files']:
            path = source / item['file']
            if sha(path) != item['sha256']:
                raise ValueError('Frozen model checksum mismatch')
            files[path.name] = path
        for name in ('SC203_ASSETS.json', 'Notice.txt'):
            files[name] = source / name
    elif kind == 'development':
        path = source / 'SC203_development.bin'
        if sha(path) != DEVELOPMENT_SHA:
            raise ValueError('Development archive differs from the frozen transport')
        files[path.name] = path
        files['RECOVERY_PROVENANCE.json'] = source / 'RECOVERY_PROVENANCE.json'
    elif kind == 'offline':
        if sha(source / 'manifest.json') != OFFLINE_SHA:
            raise ValueError('Offline manifest changed')
        manifest = read_json(source / 'manifest.json')
        for name, item in manifest['files'].items():
            path = source / name
            if not path.resolve().is_relative_to(source.resolve()) or sha(path) != item['sha256']:
                raise ValueError('Offline asset changed')
            files[name] = path
        files['manifest.json'] = source / 'manifest.json'
        archive_files(payload / 'SC203_v5_offline.bin', files)
        files = {}
    elif kind == 'heldout':
        lock = ROOT / 'b2/cp3-lock.json'
        bundle = read_json(ROOT / 'b3/audio-bundle.json')
        if (read_json(lock)['status'] != 'verified_selected' or bundle['cp3_lock_sha256'] != sha(lock)
                or sha(source / bundle['filename']) != bundle['sha256']):
            raise ValueError('Held-out bundle must match the verified CP3 lock')
        files[bundle['filename']] = source / bundle['filename']
    elif kind == 'carry':
        active = read_json(ROOT / phase / 'active-run.json')
        receipt = read_json(active['verification'])
        if (active['pending_verification'] or sha(active['verification']) != active['verification_sha256']
                or sha(source / 'b2-carry.json') != receipt['carry_sha256']):
            raise ValueError('Carry must be the latest verified completed attempt')
        files['b2-carry.json'] = source / 'b2-carry.json'
        for worker in range(2):
            for path in sorted((source / f'worker-{worker}/cache').rglob('*')):
                if path.is_file():
                    name = str(path.relative_to(source))
                    if sha(path) != receipt['files'][name]:
                        raise ValueError('Carry cache changed after verification')
                    files[name] = path
        archive_files(payload / 'SC203_v5_carry.bin', files)
        files = {}
    for name, path in files.items():
        destination = payload / name
        if destination.exists():
            if sha(destination) != sha(path):
                raise ValueError('Prepared personal copy changed')
        else:
            os.link(path, destination)
    return payload


def main(args):
    if args.source.is_absolute() or args.account not in {'aajayagh', 'lquangnhtt'}:
        raise ValueError('Use a relative source and a configured personal account')
    if not args.slug.startswith('sc203-') or '/' in args.slug:
        raise ValueError('Use an SC203 personal dataset slug')
    out = ROOT / 'accounts' / args.account / args.slug
    build_path = out / 'build.json'
    if build_path.exists():
        build = read_json(build_path)
        if build['kind'] != args.kind or build['source'] != str(args.source):
            raise ValueError('Prepared dataset identity differs')
        payload = out / 'payload'
        for name, item in build['files'].items():
            if sha(payload / name) != item['sha256']:
                raise ValueError('Prepared dataset content changed')
    else:
        payload = prepare(args.kind, args.source, out, args.phase)
        ref = args.account + '/' + args.slug
        write_json(payload / 'dataset-metadata.json', {
            'id': ref, 'title': args.slug.replace('-', ' ')[:50], 'licenses': [{'name': 'other'}],
            'description': 'Private personal SC203 research copy. Original licenses and attribution apply. No sharing.'})
        build = {'utc': now(), 'account': args.account, 'dataset': ref, 'kind': args.kind,
                 'source': str(args.source), 'files': {path.name: {'sha256': sha(path), 'bytes': path.stat().st_size}
                    for path in sorted(payload.iterdir()) if path.name != 'dataset-metadata.json'}}
        write_json(build_path, build)
    if not args.push:
        print({'status': 'prepared', 'dataset': build['dataset'], 'bytes': sum(x['bytes'] for x in build['files'].values())}, flush=True)
        return
    api = authenticate(args.account)
    ref = build['dataset']
    uploaded = out / 'upload.json'
    if not uploaded.exists():
        intent = out / 'upload-intent.json'
        if intent.exists():
            # A prior request may have succeeded despite a client interruption.
            status = api.dataset_status(ref)
            write_json(uploaded, {'utc': now(), 'dataset': ref, 'reconciled_status': status})
        else:
            write_json(intent, {'utc': now(), 'dataset': ref, 'private': True, 'build_sha256': sha(build_path)})
            response = api.dataset_create_new(str(payload), public=False, quiet=True, convert_to_csv=False)
            if response.error:
                raise RuntimeError('Dataset creation rejected; reconcile remote state before retry')
            write_json(uploaded, {'utc': now(), 'dataset': ref, 'response': response.to_dict()})
    status = api.dataset_status(ref)
    if status != 'ready':
        print({'dataset': ref, 'status': status, 'next': 'Rerun to verify once processing completes'}, flush=True)
        return
    metadata = read_json(api.dataset_metadata(ref, str(out / 'remote')))
    info = metadata.get('info', metadata)
    if not info['isPrivate'] or info['ownerUser'] + '/' + info['datasetSlug'] != ref:
        raise ValueError('Remote owner or privacy differs')
    remote_files = api.dataset_list_files(ref, page_size=100).to_dict()['datasetFiles']
    if {item['name']: item['totalBytes'] for item in remote_files} != {name: item['bytes'] for name, item in build['files'].items()}:
        raise ValueError('Remote file inventory differs from prepared content')
    receipt = {'utc': now(), 'dataset': ref, 'account': args.account, 'status': 'verified_private',
               'build_sha256': sha(build_path), 'files': build['files'],
               'hash_scope': 'Local SHA256 verified; remote names and sizes verified. GPU transport verifies every content hash before inference.'}
    verified = out / 'verified.json'
    if not verified.exists():
        write_json(verified, receipt)
    print({'dataset': ref, 'status': 'verified_private', 'receipt': str(verified)}, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account', required=True)
    parser.add_argument('--kind', choices=['frozen', 'development', 'offline', 'carry', 'heldout'], required=True)
    parser.add_argument('--phase', choices=['b2', 'b3'], default='b2')
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--slug', required=True)
    parser.add_argument('--push', action='store_true')
    try:
        main(parser.parse_args())
    except Exception as exc:
        # SDK exceptions can contain signed URLs; keep logs limited to the error class.
        print({'status': 'failed', 'error_type': type(exc).__name__}, flush=True)
        raise SystemExit(1)
