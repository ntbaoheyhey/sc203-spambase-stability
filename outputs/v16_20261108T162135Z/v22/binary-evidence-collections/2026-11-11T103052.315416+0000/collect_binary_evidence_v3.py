"""Collect only the original metadata verifier's small reports, never cached seals."""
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
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

BASE = Path('outputs/v16_20261108T162135Z/v20b')
FOLDER = BASE/'binary-evidence-v22'
WANTED = {'binary-evidence-bootstrap/result.json', 'binary-evidence-bootstrap/tests.log'}


def collect(dest):
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
    import requests
    send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return send(adapter, request, **kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    spec, original = read(FOLDER/'spec.json'), read(FOLDER/'submission.json')
    session = None
    record = dict(utc=utc(), owner=FOLDER.name, account=spec['account'], metric_calls=0,
                  gpu_hours=0, new_jobs=0, remote_retries=0, requested_files=sorted(WANTED))
    try:
        session = Session(spec['account'], dest/'transport',
            {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'}, read_only_account_lock=True)
        status = session.api.kernels_status(spec['ref']).status.name
        status_row = dict(utc=utc(), ref=spec['ref'], status=status)
        (dest/'status.json').write_text(json.dumps(status_row)+'\n')
        (FOLDER/'latest-status.json').write_text(json.dumps(status_row)+'\n')
        if status in ('RUNNING', 'QUEUED'):
            record.update(status='ORIGINAL_VERIFIER_STILL_ACTIVE', kernel_status=status)
            return
        query = ApiGetKernelRequest()
        query.user_name, query.kernel_slug = spec['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(query)
        assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
        assert kernel.metadata.current_version_number == original['version'] == 1
        assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
        listing_query = ApiListKernelSessionOutputRequest()
        listing_query.user_name, listing_query.kernel_slug = spec['ref'].split('/')
        # Match the already-successful original collectors: server default pagination.
        urls, logs, listing_rows = {}, [], []
        for page in range(40):
            with session.api.build_kaggle_client() as client:
                listing = client.kernels.kernels_api_client.list_kernel_session_output(listing_query)
            logs.append(listing.log or '')
            listing_rows.extend(item.file_name for item in listing.files)
            for item in listing.files:
                if item.file_name in WANTED:
                    assert item.file_name not in urls
                    urls[item.file_name] = item.url
            if set(urls) == WANTED or not listing.next_page_token:
                break
            listing_query.page_token = listing.next_page_token
        (dest/'kernel.redacted.log').write_text(redact('\n'.join(logs)))
        (dest/'observed-listing-names.json').write_text(json.dumps(listing_rows, indent=2)+'\n')
        assert status == 'COMPLETE', 'Diagnose original verifier failure from retained log'
        assert set(urls) == WANTED, 'Required verifier summaries missing; preserve original job'
        output = FOLDER/'collected-summary'
        output.mkdir(exist_ok=False)
        files = []
        for name in sorted(WANTED):
            url = urlsplit(urls[name])
            assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com'
                or url.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
            session.storage_hosts.add(url.hostname)
            target = output/name
            target.parent.mkdir(parents=True, exist_ok=True)
            with session.requests.Session() as http, http.get(urls[name], stream=True) as response:
                assert response.status_code == 200
                with target.with_name(target.name+'.partial').open('xb') as stream:
                    size = 0
                    for block in response.iter_content(1024*1024):
                        size += len(block)
                        assert size <= 20_000_000 and not Path('STOP').exists()
                        assert shutil.disk_usage('.').free >= 50_000_000_000
                        stream.write(block)
            target.with_name(target.name+'.partial').rename(target)
            files.append(dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size))
        value = read(output/'binary-evidence-bootstrap/result.json')
        inputs = read(FOLDER/'inputs.json')
        assert value['status'] == 'PASS_PINNED_BINARY_EVIDENCE'
        assert value['account'] == spec['account'] and value['version'] == 1
        assert value['source_hashes'] == inputs['source_hashes']
        assert value['files'] == inputs['files']
        for label in ('baseline', 'f0'):
            first, second = value['first'][label], value['second'][label]
            assert first['files'] == first['created'] == second['reused'] == inputs['expected_files'][label]
            assert first['reused'] == second['created'] == 0
        assert value['metric_calls'] == value['audio_files'] == value['model_calls'] == value['gpu_hours'] == 0
        assert value['tests'] == 6
        receipt = dict(utc=utc(), status='COMPLETE', files=files, metadata_only='selected verifier summaries',
            original_ref=spec['ref'], original_kernel_id=original['kernel_id'], original_version=1,
            full_output_inventory_collected=False, original_metadata_files_recollected=0,
            metric_calls=0, new_jobs=0, gpu_hours=0)
        with (FOLDER/'summary-collection.json').open('x') as stream:
            json.dump(receipt, stream, indent=2); stream.write('\n')
        record.update(status='PASS_ORIGINAL_MOUNTED_METADATA_CERTIFIED', files_verified=sum(r['files'] for r in value['first'].values()),
            receipt=dict(path=str(FOLDER/'summary-collection.json'), sha256=sha(FOLDER/'summary-collection.json')),
            result=dict(path=str(output/'binary-evidence-bootstrap/result.json'), sha256=sha(output/'binary-evidence-bootstrap/result.json')))
    except BaseException as exc:
        record.update(status='PARKED_SUMMARY_OBSERVER_DIAGNOSE', error_type=type(exc).__name__, message=redact(str(exc)))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = send
        (dest/'result.json').write_text(json.dumps(record, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--remote', type=Path)
    args = parser.parse_args()
    if args.remote:
        collect(args.remote)
        return
    reenter()
    progress('PRE-STEP v22/local collector parameter repair: original binary-evidence-v22 is COMPLETE, not failed; ListKernelSessionOutput rejected page_size=1000 with HTTP400. The successful original extension collectors omit page_size. Restore that known-working default, preserving the original job, all receipts and the two-file-only transfer. Root cause is a request-parameter hypothesis until the corrected read succeeds; zero resubmission, model, metric or GPU.')
    assert not (FOLDER/'summary-collection.json').exists() and not (FOLDER/'metadata-collection.json').exists()
    for name in ('spec.json', 'submission.json'):
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(FOLDER/name)]) == (FOLDER/name).read_bytes()
    for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
        pid, command = line.strip().split(None, 1)
        if int(pid) in (os.getpid(), os.getppid()) or ' -lc ' in command:
            continue
        assert not (Path(__file__).name in command or
            ('collect' in command and str(FOLDER) in command)), 'Preserve original collector'
    dest = BASE.parent/'v22/binary-evidence-collections'/utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest/Path(__file__).name)
    progress('PRE-STEP v22/collect original mounted-metadata certification: authority=v22 V change 2 and 5e; duplicate check=original private CPU submission, absent collection/live collector; account=lquangnhtt/GPU=0. Fetch only two verifier summaries; preserve all 33,096 original local metadata files and avoid their repeat transfer. No new scoring or job.')
    env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
    with (dest/'command.log').open('x') as stream:
        child = subprocess.run(['.qa/v15-remote/bin/python', __file__, '--remote', str(dest)], env=env, stdout=stream, stderr=subprocess.STDOUT)
    from common import redact
    (dest/'command.redacted.log').write_text(redact((dest/'command.log').read_text()).replace(str(Path.home()), '<HOME>'))
    record = read(dest/'result.json')
    paths = [p for p in dest.rglob('*') if p.is_file() and p.name != 'command.log']
    paths.append(FOLDER/'latest-status.json')
    if (FOLDER/'summary-collection.json').exists():
        paths += [FOLDER/'summary-collection.json', FOLDER/'collected-summary']
        with Path('docs/v22/PARETO_PROTOCOL.md').open('a') as stream:
            stream.write('\n## '+utc()+' — original mounted metadata certified\n\nThe sole private owner CPU verifier checked all '+str(record['files_verified'])+' original metadata hashes and passed six transport tests. Reuse preserved every original byte; no output was overwritten. Only its two small reports were collected; original caches were neither rescored nor transferred again. Evidence: `'+record['result']['path']+'`, SHA256 `'+record['result']['sha256']+'`. This resolves owner-local mounted transport; other recipients remain unverified.\n')
        paths.append('docs/v22/PARETO_PROTOCOL.md')
    if record['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — metadata verifier summary observation parked\n\n- Item: '+record['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one read-only bounded observation, no retry or new job.\n- Next alternative: diagnose retained original log/transport; resume only missing transfer if permitted.\n- User decision: none for diagnosis; no integrity waiver.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/original metadata certification: '+record['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v22 collect original metadata certification',
        'Bind the first complete F0 train-cache partition and unique blend owner using certified binary metadata; preserve F0/F1 quality gates.', paths)
    print(json.dumps(record), flush=True)


if __name__ == '__main__':
    main()
