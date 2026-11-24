"""Collect the original scorer's existing sealed metadata archive, once."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, reenter, read, sha, utc
from extension_metadata_archive import import_verified, owner_name, verify_archive

BASE = Path('outputs/v16_20261108T162135Z/v20b')


def committed(path):
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == Path(path).read_bytes()


def remote_collect(folder, dest):
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest, ApiGetKernelRequest
    import requests
    original_send = requests.adapters.HTTPAdapter.send

    def bounded_send(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)

    requests.adapters.HTTPAdapter.send = bounded_send
    spec, saved = read(folder/'spec.json'), read(folder/'submission.json')
    ref = saved['ref'].removeprefix('/code/')
    assert ref == spec['ref'] and not spec['gpu']
    session = None
    record = dict(utc=utc(), name=folder.name, ref=ref, account=spec['account'],
        kernel_id=saved['kernel_id'], version=saved['version'], metric_calls=0, new_jobs=0,
        audio_files=0, gpu_hours=0, transport_retries=0)
    try:
        session = Session(spec['account'], dest/'transport', {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
        status = session.api.kernels_status(ref).status.name
        assert status == 'COMPLETE', 'Only complete original owners may be collected'
        req = ApiGetKernelRequest()
        req.user_name, req.kernel_slug = ref.split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(req)
        assert kernel.metadata.is_private and kernel.metadata.current_version_number == saved['version']
        assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
        query = ApiListKernelSessionOutputRequest()
        query.user_name, query.kernel_slug = ref.split('/')
        urls, logs, names = {}, [], set()
        while True:
            session.operation = 'v22_list_original_sealed_metadata'
            with session.api.build_kaggle_client() as client:
                listing = client.kernels.kernels_api_client.list_kernel_session_output(query)
            logs.append(listing.log or '')
            for item in listing.files:
                assert item.file_name not in names
                names.add(item.file_name)
                if item.file_name in ('sealed-metadata.json', 'sealed-metadata.tar.gz'):
                    urls[item.file_name] = item.url
            if not listing.next_page_token:
                break
            query.page_token = listing.next_page_token
        assert set(urls) == {'sealed-metadata.json', 'sealed-metadata.tar.gz'}
        (dest/'listing-names.json').write_text(json.dumps(sorted(names), indent=2)+'\n')
        (dest/'kernel.redacted.log').write_text(redact('\n'.join(logs)))
        cache = Path('.qa/v21/extension-original-archives')/folder.name
        cache.mkdir(parents=True, exist_ok=True)
        def download(name, limit, expected=None):
            target = cache/name
            if target.exists():
                assert expected is not None and target.stat().st_size == expected['bytes'] and sha(target) == expected['sha256']
                return target
            raw = urls[name]
            url = urlsplit(raw)
            assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com' or url.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
            session.storage_hosts.add(url.hostname)
            session.operation = 'v22_download_original_metadata_archive'
            partial = target.with_name(target.name+'.partial-'+utc().replace(':', ''))
            size = 0
            with session.requests.Session() as http, http.get(raw, stream=True) as response:
                assert response.status_code == 200
                with partial.open('xb') as stream:
                    for block in response.iter_content(1024*1024):
                        if block:
                            size += len(block)
                            assert size <= limit
                            assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
                            stream.write(block)
            if expected:
                assert size == expected['bytes'] and sha(partial) == expected['sha256']
            partial.rename(target)
            return target
        # An earlier complete manifest can be reused only with its original saved pin.
        manifest = cache/'sealed-metadata.json'
        pin_path = cache/'manifest-pin.json'
        if manifest.exists():
            pin = read(pin_path)
            assert pin['ref'] == ref and pin['version'] == saved['version'] and sha(manifest) == pin['sha256']
        else:
            manifest = download('sealed-metadata.json', 30_000_000)
            with pin_path.open('x') as stream:
                json.dump(dict(ref=ref, version=saved['version'], sha256=sha(manifest)), stream)
        sealed = read(manifest)
        assert sealed['name'] == folder.name and sealed['schema'] == 'SC203_EXACT_EXTENSION_METADATA_V1'
        assert sealed['metric_calls'] == sealed['audio_files_copied'] == 0
        assert sealed['archive']['path'] == 'sealed-metadata.tar.gz'
        assert {row['path'] for row in sealed['files']} <= names
        archive = download('sealed-metadata.tar.gz', sealed['archive']['bytes'], sealed['archive'])
        verify_archive(archive, sealed)
        files = import_verified(archive, sealed, folder/'collected')
        result = folder/'collected/ablation-scored/result.json'
        assert sha(result) == sealed['original_result_sha256'] and read(result)['status'] == 'COMPLETE'
        manifest_target = folder/'collected/sealed-metadata.json'
        if manifest_target.exists():
            assert sha(manifest_target) == sha(manifest)
        else:
            with manifest_target.open('xb') as stream:
                stream.write(manifest.read_bytes())
        files.append(dict(path=str(manifest_target), sha256=sha(manifest_target), bytes=manifest_target.stat().st_size))
        receipt = dict(utc=utc(), status='COMPLETE', files=sorted(files, key=lambda x:x['path']), metadata_only=True,
            original_ref=ref, original_kernel_id=saved['kernel_id'], original_version=saved['version'],
            method='ORIGINAL_SCORER_SEALED_METADATA_ARCHIVE', metric_calls=0, audio_files=0,
            manifest_sha256=sha(manifest), archive=dict(path=str(archive), **{k:sealed['archive'][k] for k in ('sha256', 'bytes')}))
        with (folder/'metadata-collection.json').open('x') as stream:
            json.dump(receipt, stream, indent=2)
            stream.write('\n')
        record.update(status='EXACT_ORIGINAL_METADATA_IMPORTED', files=len(files),
            receipt=dict(path=str(folder/'metadata-collection.json'), sha256=sha(folder/'metadata-collection.json')))
    except Exception as exc:
        record.update(status='PARKED_METADATA_COLLECTION_DIAGNOSE', error_type=type(exc).__name__, message=redact(str(exc)))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = original_send
        (dest/'result.json').write_text(json.dumps(record, indent=2)+'\n')
    print(json.dumps({k:record[k] for k in ('name', 'status')}), flush=True)
    return 0 if record['status'] == 'EXACT_ORIGINAL_METADATA_IMPORTED' else 2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--remote', type=Path)
    args = p.parse_args()
    folder = BASE/owner_name(args.name)
    if args.remote:
        raise SystemExit(remote_collect(folder, args.remote))
    reenter()
    assert not (folder/'metadata-collection.json').exists(), 'Preserve original collection'
    for path in (folder/'spec.json', folder/'submission.json'):
        committed(path)
    assert read(folder/'latest-status.json')['status'] == 'COMPLETE'
    for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,command'], text=True).splitlines()[1:]:
        pid, ppid, command = line.strip().split(None, 2)
        if int(pid) in (os.getpid(), os.getppid()) or ' -lc ' in command:
            continue
        assert not (str(folder) in command and 'collect-json' in command), 'Preserve active original collector'
        assert not ('collect_extension_archive_v22.py '+args.name in command), 'Preserve active archive collector'
    dest = BASE.parent/'v22/extension-collections'/utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest/'collect_extension_archive_v22.py')
    shutil.copyfile(Path(__file__).with_name('extension_metadata_archive.py'), dest/'extension_metadata_archive.py')
    account = read(folder/'spec.json')['account']
    progress('PRE-STEP v22/R collect original sealed metadata '+args.name+': authority=v22 R.1 and 5e; duplicate check=original COMPLETE identity, absent receipt and collector; account='+account+', GPU=0. Use already-produced hash-sealed archive, byte-verifying v21 importer, no new remote job or metric; preserve every original member.')
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
    with (dest/'command.log').open('x') as stream:
        child = subprocess.run(['.qa/v15-remote/bin/python', __file__, args.name, '--remote', str(dest)], env=env, stdout=stream, stderr=subprocess.STDOUT)
    from common import redact
    (dest/'command.redacted.log').write_text(redact((dest/'command.log').read_text()).replace(str(Path.home()), '<HOME>'))
    record = read(dest/'result.json') if (dest/'result.json').exists() else dict(status='PARKED_LOCAL_TOOLING_DIAGNOSE', returncode=child.returncode)
    paths = [p for p in dest.rglob('*') if p.is_file() and p.name != 'command.log']
    if (folder/'metadata-collection.json').exists():
        assert all(sha(pin['path']) == pin['sha256'] for pin in read(folder/'metadata-collection.json')['files'])
        paths.extend([folder/'metadata-collection.json', folder/'collected'])
    if record['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — extension original metadata collection parked\n\n- Item: '+args.name+' / '+record['status']+'.\n- Evidence: `'+str(dest)+'`.\n- Attempts: one bounded metadata-only collection, no remote retry; all partials preserved.\n- Next alternative: diagnose before resuming unmatched transfer, or existing serialized collect-json; never rescore.\n- User decision: none for permitted transport; integrity guarantees remain.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/R original metadata '+args.name+': '+record['status']+'; evidence='+str(dest))
    checkpoint('v22 collect original extension seals '+args.name,
        'Collect remaining terminal extension scorers; preserve running part-3 owners and keep F0 gated until combined 100-source analysis.', paths)
    print(json.dumps(dict(name=args.name, status=record['status'], evidence=str(dest))), flush=True)


if __name__ == '__main__':
    main()
