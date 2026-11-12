"""Collect a serial blend owner's new seals, retaining original inherited seals."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import fcntl
from urllib.parse import urlsplit

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

BASE = Path('outputs/v16_20261108T162135Z/v20b')
MARKERS = ('result.json', 'run-lock.json', 'metric-audit.json')


def require(value, message):
    if not value:
        raise ValueError(message)


def metadata_paths(inputs):
    samples = [row['id'] for row in inputs['rows']]
    require(len(samples) == len(set(samples)) and samples, 'Duplicate or absent samples')
    require(all(re.fullmatch(r'[A-Za-z0-9_-]+', sample) for sample in samples), 'Unsafe sample path')
    return {'blend-frontier-scored/' + name for name in MARKERS} | {
        'blend-frontier-scored/' + sample + '/' + name
        for sample in samples for name in ('result.json', 'render-intent.json')}


def new_seal_paths(audit, inherited):
    require(audit['status'] == 'PASS' and audit['pending_intents'] == 0
            and audit['changed_imported_results'] == 0, 'Original audit must be complete')
    new = audit['new_request_results']
    require(all(re.fullmatch(r'(metrics|alignment-metrics|visqol-metrics)/[0-9a-f]{64}', key)
                and re.fullmatch(r'[0-9a-f]{64}', digest) for key, digest in new.items()),
            'Unsafe new seal identity')
    require(not set(new).intersection(inherited), 'New request duplicates an inherited seal')
    require(audit['new_requests'] == len(new) and audit['imported_requests'] == len(inherited)
            and audit['sealed_requests'] == len(new) + len(inherited), 'Seal support differs')
    return {key + '/' + name for key in new for name in ('intent.json', 'result.json', 'complete.json')}


def inherited_seals(inputs):
    from blend_sparse_cache_v22 import verified_cache_root
    seals, sources, seen = {}, [], set()
    for owner in inputs['baseline_owners'] + inputs['prior_blend_owners']:
        pin = owner['collection']
        require(pin['path'] not in seen, 'Repeated original collection')
        seen.add(pin['path'])
        _, current, _ = verified_cache_root(owner)
        for key, digest in current.items():
            require(key not in seals or seals[key] == digest, 'Conflicting original metric seals')
            seals[key] = digest
        sources.append(dict(collection=pin, requests=len(current)))
    return seals, sources


def check_summary(inputs, output):
    from sonic_panel.blend_frontier_execution import verify_inputs
    verified = verify_inputs(inputs)
    root = output / 'blend-frontier-scored'
    result, lock, audit = (read(root / name) for name in MARKERS)
    require(result['status'] == 'COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER'
            and result['owner_name'] == inputs['owner_name']
            and result['official_split'] == 'train' and result['role'] == 'fgd-dev'
            and result['selection'] is False and result['fresh_test_accessed'] is False,
            'Original train-dev owner scope differs')
    require(result['manifest_sha256'] == lock['manifest_sha256'] == inputs['manifest']['sha256']
            and result['ownership_plan_sha256'] == lock['ownership_plan_sha256'] == inputs['ownership_plan']['sha256']
            and result['metric_audit_sha256'] == sha(root / 'metric-audit.json')
            and lock['metric_binding'] == verified['metric_binding']
            and lock['visqol'] == verified['visqol'], 'Original result/runtime binding differs')
    rows = {row['sample_id']: row for row in result['rows']}
    require(len(rows) == len(result['rows']) == result['samples'] == len(inputs['rows'])
            and set(rows) == set(verified['samples'])
            and result['sources'] == len({row['source_id'] for row in inputs['rows']}),
            'Incomplete or repeated owner support')
    for sample, row in rows.items():
        require(read(root / sample / 'result.json') == row, 'Original row summary differs')
        require(row['source_id'] == verified['samples'][sample]['metadata']['source_id'], 'Source differs')
    return audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    folder = args.folder
    require(folder.parent == BASE and re.fullmatch(r'blend-dev-source-\d{2}-v22', folder.name), 'Wrong owner')
    reenter()
    require(not (folder / 'metadata-collection.json').exists(), 'Preserve completed collection')
    for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
        pid, command = line.strip().split(None, 1)
        if int(pid) not in (os.getpid(), os.getppid()) and ' -lc ' not in command:
            require(not ('collect' in command and str(folder) in command), 'Preserve active original collector')
    for name in ('spec.json', 'inputs.json', 'submission.json'):
        path = folder / name
        require(subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(),
                'Uncommitted original identity')
    spec, inputs, original = (read(folder / name) for name in ('spec.json', 'inputs.json', 'submission.json'))
    require(not spec['gpu'] and original['version'] == 1, 'Original private CPU version required')
    progress('PRE-STEP v22/original serial blend collection: authority=v22 V change 2 and 5b/5e; '
             'duplicate check=original committed identity, absent collection and active collector, complete ordered '
             'predecessor receipts; account=' + spec['account'] + '/GPU=0. Download only summaries and new seals; '
             'retain all inherited seals at their original owners. No metric, audio or job execution.')
    inherited, owners = inherited_seals(inputs)
    wanted = metadata_paths(inputs)
    free = shutil.disk_usage('.').free
    require(free >= 60_000_000_000 and free - 100_000_000 >= 50_000_000_000, 'Metadata disk projection')
    progress('PRE-STEP v23/Pareto resume transport: maximum missing metadata transfer 100 MB; projected free bytes=' + str(free - 100_000_000) + '. Adopt original interrupted JSON only after pinned owner/script and full seal/summary verification. No inherited metric downloads.')
    dest = BASE.parent / 'v22/serial-blend-collections' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest / Path(__file__).name)
    output = folder / 'collected'
    output.mkdir(exist_ok=True)
    ledger = folder / 'owned-summary-downloads.jsonl'
    previous = {row['path']: row for row in map(json.loads, ledger.read_text().splitlines())} if ledger.exists() else {}
    record = dict(utc=utc(), owner=folder.name, account=spec['account'], metric_calls=0, new_jobs=0,
                  gpu_hours=0, remote_retries=0, inherited_requests=len(inherited), original_owners=owners,
                  disk_free_before=free, maximum_transfer_bytes=100_000_000, transferred_bytes=0, adopted_original_downloads=[])
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
    import requests
    import remote
    import common
    original_mutex = remote.mutex
    original_send = requests.adapters.HTTPAdapter.send

    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)

    requests.adapters.HTTPAdapter.send = bounded
    def wait_lock(kind='cpu-worker'):
        if kind != 'remote-read-' + spec['account']:
            return original_mutex(kind)
        handle = (common.OUT / ('.' + kind + '.lock')).open('a')
        started = time.monotonic()
        while True:
            common.stop()
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return handle
            except BlockingIOError:
                if time.monotonic() - started > 45:
                    handle.close()
                    raise
                time.sleep(.5)
    remote.mutex = wait_lock
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
    session = None
    try:
        session = Session(spec['account'], dest / 'transport',
            {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
        status = session.api.kernels_status(spec['ref']).status.name
        require(status == 'COMPLETE', 'Preserve original non-complete owner; diagnose separately')
        query = ApiGetKernelRequest()
        query.user_name, query.kernel_slug = spec['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(query)
        require(kernel.metadata.is_private and not kernel.metadata.enable_gpu
                and kernel.metadata.current_version_number == original['version'] == 1
                and hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256'],
                'Original private kernel version changed')
        last_poll = time.monotonic()
        def refresh_peers():
            nonlocal last_poll
            if time.monotonic() - last_poll < 180:
                return
            for peer_name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-dataset-r1-v23', 'f0-dev-io-v23'):
                peer = BASE / peer_name
                if not (peer / 'submission.json').exists():
                    continue
                saved = read(peer / 'latest-status.json') if (peer / 'latest-status.json').exists() else {}
                if saved.get('status') in ('COMPLETE', 'ERROR', 'CANCELLED'):
                    continue
                peer_ref = read(peer / 'submission.json')['ref'].removeprefix('/code/')
                value = dict(utc=utc(), ref=peer_ref, status=session.api.kernels_status(peer_ref).status.name)
                target = dest / ('peer-' + peer_name + '-' + utc().replace(':', '') + '.json')
                target.write_text(json.dumps(value, indent=2) + '\n')
                (peer / 'latest-status.json').write_text(json.dumps(value) + '\n')
            last_poll = time.monotonic()
        query = ApiListKernelSessionOutputRequest()
        query.user_name, query.kernel_slug = spec['ref'].split('/')
        urls, tokens, logs = {}, set(), []
        for _ in range(1000):
            refresh_peers()
            with session.api.build_kaggle_client() as client:
                listing = client.kernels.kernels_api_client.list_kernel_session_output(query)
            logs.append(listing.log or '')
            for item in listing.files:
                if item.file_name.startswith(('blend-frontier-scored/', 'metrics/', 'alignment-metrics/', 'visqol-metrics/')) and item.file_name.endswith('.json'):
                    require(item.file_name not in urls, 'Repeated original listing path')
                    urls[item.file_name] = item.url
            if not listing.next_page_token:
                break
            require(listing.next_page_token not in tokens, 'Repeated output page')
            tokens.add(listing.next_page_token)
            query.page_token = listing.next_page_token
        else:
            raise ValueError('Original listing did not close')
        (dest / 'kernel.redacted.log').write_text(redact('\n'.join(logs)).replace(str(Path.home()), '<HOME>'))
        with session.requests.Session() as http:
            def download(names):
                for name in sorted(names):
                    refresh_peers()
                    require(name in urls, 'Required original output absent')
                    require(not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000, 'STOP or disk floor')
                    target = output / name
                    require(not target.is_symlink(), 'Destination symlink')
                    if target.exists():
                        pin = previous.get(str(target))
                        if pin is None:
                            require(target.is_file() and target.stat().st_size <= 25_000_000, 'Invalid original partial metadata')
                            json.loads(target.read_text())
                            pin = dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size)
                            with ledger.open('a') as stream:
                                stream.write(json.dumps(pin) + '\n')
                            previous[str(target)] = pin
                            record['adopted_original_downloads'].append(pin)
                        require(sha(target) == pin['sha256'] and target.stat().st_size == pin['bytes'],
                                'Existing unreceipted/changed output; preserve and diagnose')
                        continue
                    url = urlsplit(urls[name])
                    require(url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com'
                        or url.hostname.endswith(('.googleusercontent.com', '.googleapis.com'))), 'Unapproved storage host')
                    session.storage_hosts.add(url.hostname)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    partial = target.with_name(target.name + '.partial-' + utc().replace(':', ''))
                    with http.get(urls[name], stream=True) as response:
                        require(response.status_code == 200, 'Original transfer refused')
                        with partial.open('xb') as stream:
                            size = 0
                            for chunk in response.iter_content(1024 * 1024):
                                size += len(chunk)
                                record['transferred_bytes'] += len(chunk)
                                require(record['transferred_bytes'] <= record['maximum_transfer_bytes'], 'Total metadata cap exceeded')
                                require(size <= 25_000_000, 'Metadata transfer bound exceeded')
                                stream.write(chunk)
                    require(not target.exists(), 'Output appeared during transfer')
                    partial.rename(target)
                    pin = dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size)
                    with ledger.open('a') as stream:
                        stream.write(json.dumps(pin) + '\n')
                    previous[str(target)] = pin
            download(wanted)
            audit = check_summary(inputs, output)
            seals = new_seal_paths(audit, inherited)
            download(seals)
            wanted |= seals
        from blend_sparse_cache_v22 import _owned_snapshot, verified_cache_root
        require(_owned_snapshot(output, audit['new_request_results']) == audit['new_request_results'],
                'Actual owned seals differ')
        receipt = dict(utc=utc(), status='COMPLETE', metadata_only=True,
            files=[previous[str(output / name)] for name in sorted(wanted)],
            collection_scope='Exact owner summaries and new seals; inherited seals referenced at original owners',
            reused_original_collections=owners, imported_requests=len(inherited), new_requests=audit['new_requests'],
            original_ref=spec['ref'], original_kernel_id=original['kernel_id'], original_version=1,
            full_output_inventory_collected=False, metric_calls=0, new_jobs=0, gpu_hours=0)
        candidate = dest / 'candidate-collection.json'
        candidate.write_text(json.dumps(receipt, indent=2) + '\n')
        owner = dict(collection=dict(path=str(candidate), sha256=sha(candidate)))
        for key, name in zip(('result', 'run_lock', 'metric_audit'), MARKERS):
            path = output / 'blend-frontier-scored' / name
            owner[key] = dict(path=str(path), sha256=sha(path))
        require(len(verified_cache_root(owner)[1]) == audit['sealed_requests'], 'Complete original union differs')
        with (folder / 'metadata-collection.json').open('x') as stream:
            stream.write(candidate.read_text())
        record.update(status='PASS_SERIAL_OWNED_SEALS_AND_ORIGINAL_INPUT_REUSE',
            collection=dict(path=str(folder / 'metadata-collection.json'), sha256=sha(folder / 'metadata-collection.json')),
            new_requests=audit['new_requests'], sealed_requests=audit['sealed_requests'], collected_files=len(wanted))
    except BaseException as exc:
        record.update(status='PARKED_SERIAL_COLLECTION_DIAGNOSE', error_type=type(exc).__name__,
                      message=redact(str(exc)).replace(str(Path.home()), '<HOME>'))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = original_send
        remote.mutex = original_mutex
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    paths = [dest]
    for peer_name in ('fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'f0-dataset-r1-v23', 'f0-dev-io-v23'):
        if (BASE / peer_name / 'latest-status.json').exists():
            paths.append(BASE / peer_name / 'latest-status.json')
    if ledger.exists():
        paths.append(ledger)
    if (folder / 'metadata-collection.json').exists():
        paths += [folder / 'metadata-collection.json', output]
    else:
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## ' + utc() + ' — serial blend collection parked\n\n- Item: ' + folder.name
                + '.\n- Evidence: `' + str(dest / 'receipt.json')
                + '`.\n- Attempts: one metadata-only observation; no metric replay.\n'
                '- Next alternative: diagnose saved transport; resume only missing metadata.\n'
                '- User decision: none for allowed collection; integrity conflicts remain parked.\n')
        paths.append(blocked)
    progress('RESULT v22/serial blend collection: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 collect original serial Pareto owner ' + folder.name,
        'Monitor original full-cache-r1-v22; bind paired F0 only after its verified audit and fresh quota; '
        'prepare the next registered serial Pareto owner from all completed predecessor seals.', paths)
    print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
