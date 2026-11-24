"""Collect bounded summaries from an original terminal CPU owner only."""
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


def validate(folder, kind, output):
    inputs = read(folder/'inputs.json')
    if kind == 'sparse':
        value = read(output/'sparse-blend-bootstrap/result.json')
        wanted = read(inputs['original_sparse_audit']['path'])
        assert sha(inputs['original_sparse_audit']['path']) == inputs['original_sparse_audit']['sha256']
        assert value['status'] == 'PASS_PINNED_SPARSE_BLEND_PREDECESSOR'
        assert value['account'] == inputs['account'] and value['tests'] == 12
        assert value['source_hashes'] == inputs['sparse_source_hashes']
        assert value['original_sparse_owner'] == inputs['original_sparse_owner']
        assert value['original_sparse_audit'] == inputs['original_sparse_audit']
        assert value['sealed_requests'] == wanted['sealed_requests']
        assert value['new_owned_requests'] == wanted['new_requests']
        assert value['inherited_requests'] == wanted['imported_requests']
        for key in ('model_calls', 'metric_calls', 'new_metric_requests', 'training_steps', 'gpu_hours'):
            assert value[key] == 0
    else:
        value = read(output/'full-train-cache-owner/result.json')
        assert value['status'] == 'PASS_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT'
        assert value['source_hashes'] == inputs['source_hashes']
        assert value['sources'] == 570 and value['samples'] == 3990 and value['partitions'] == 21
        assert value['tests'] == inputs['expected_tests']
        assert sha(output/value['cache']['path']) == value['cache']['sha256']
        bootstrap = read(output/'full-train-cache-owner/bootstrap.json')
        assert bootstrap['status'] == 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
        assert bootstrap['source_hashes'] == value['source_hashes']
        assert bootstrap['tests'] == value['tests'] == inputs['expected_tests']
        assert bootstrap['runtime'] == value['runtime']
        assert bootstrap['target_account'] == inputs['account']
        for key in ('model_calls', 'metric_calls', 'scientific_training_steps', 'gpu_hours'):
            assert value[key] == 0
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--kind', choices=['sparse', 'full-cache'], required=True)
    args = parser.parse_args()
    folder = args.folder
    assert folder.parent == BASE and folder.name != 'ablation-score-2-2'
    reenter()
    assert not (folder/'summary-collection.json').exists()
    assert not (folder/'metadata-collection.json').exists()
    for name in ('spec.json', 'submission.json'):
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(folder/name)]) == (folder/name).read_bytes()
    for line in subprocess.check_output(['ps', '-axo', 'pid,command'], text=True).splitlines()[1:]:
        pid, command = line.strip().split(None, 1)
        if int(pid) in (os.getpid(), os.getppid()) or ' -lc ' in command:
            continue
        assert not ('collect' in command and str(folder) in command), 'Preserve active collector'
    spec, original = read(folder/'spec.json'), read(folder/'submission.json')
    assert not spec['gpu']
    base_name = 'sparse-blend-bootstrap' if args.kind == 'sparse' else 'full-train-cache-owner'
    wanted = {base_name+'/result.json', base_name+'/tests.log'}
    if args.kind == 'full-cache':
        wanted.add(base_name+'/cache.json')
        wanted.add(base_name+'/bootstrap.json')
    progress('PRE-STEP v22/original '+args.kind+' summaries: authority=v22 sections 2/5b/5e; '
             'duplicate check=committed original identity, no live collector or receipt; account='+spec['account']+
             '/GPU=0. Collect only bounded verification reports and preserve original metadata/seals.')
    destination = BASE.parent/'v22/original-summary-collections'/utc().replace(':', '')
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, destination/Path(__file__).name)
    record = dict(utc=utc(), owner=folder.name, account=spec['account'], requested_files=sorted(wanted),
                  metric_calls=0, new_jobs=0, gpu_hours=0, remote_retries=0)
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from common import redact
    from remote_v20c import Session
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest, ApiListKernelSessionOutputRequest
    import requests
    send = requests.adapters.HTTPAdapter.send

    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return send(adapter, request, **kwargs)

    requests.adapters.HTTPAdapter.send = bounded
    session = None
    files = []
    try:
        session = Session(spec['account'], destination/'transport',
                          {'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput'},
                          read_only_account_lock=True)
        status = session.api.kernels_status(spec['ref']).status.name
        saved_status = dict(utc=utc(), ref=spec['ref'], status=status)
        (folder/'latest-status.json').write_text(json.dumps(saved_status, indent=2)+'\n')
        (destination/'status.json').write_text(json.dumps(saved_status, indent=2)+'\n')
        assert status not in ('RUNNING', 'QUEUED'), 'Preserve original active owner'
        query = ApiGetKernelRequest()
        query.user_name, query.kernel_slug = spec['ref'].split('/')
        with session.api.build_kaggle_client() as client:
            kernel = client.kernels.kernels_api_client.get_kernel(query)
        assert kernel.metadata.is_private and not kernel.metadata.enable_gpu
        assert kernel.metadata.current_version_number == original['version'] == 1
        assert hashlib.sha256(kernel.blob.source.encode()).hexdigest() == spec['script_sha256']
        query = ApiListKernelSessionOutputRequest()
        query.user_name, query.kernel_slug = spec['ref'].split('/')
        urls, logs, tokens = {}, [], set()
        for _ in range(100):
            with session.api.build_kaggle_client() as client:
                listing = client.kernels.kernels_api_client.list_kernel_session_output(query)
            logs.append(listing.log or '')
            for item in listing.files:
                if item.file_name in wanted:
                    urls.setdefault(item.file_name, item.url)
            if set(urls) == wanted or not listing.next_page_token:
                break
            assert listing.next_page_token not in tokens, 'Repeated listing cursor'
            tokens.add(listing.next_page_token)
            query.page_token = listing.next_page_token
        (destination/'kernel.redacted.log').write_text(redact('\n'.join(logs)).replace(str(Path.home()), '<HOME>'))
        assert status == 'COMPLETE', 'Inspect retained original failure log'
        assert set(urls) == wanted, 'Required summaries absent'
        output = folder/'collected-summary'
        output.mkdir(exist_ok=True)
        downloads = folder/'summary-downloads.jsonl'
        previous = {row['path']: row for row in map(json.loads, downloads.read_text().splitlines())} if downloads.exists() else {}
        for name in sorted(wanted):
            target = output/name
            if target.exists():
                prior = previous[str(target)]
                assert sha(target) == prior['sha256'] and target.stat().st_size == prior['bytes']
                files.append(prior)
                continue
            url = urlsplit(urls[name])
            assert url.scheme == 'https' and (url.hostname == 'www.kaggleusercontent.com'
                or url.hostname.endswith(('.googleusercontent.com', '.googleapis.com')))
            session.storage_hosts.add(url.hostname)
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_name(target.name+'.partial-'+utc().replace(':', ''))
            with session.requests.Session() as http, http.get(urls[name], stream=True) as response:
                assert response.status_code == 200
                with partial.open('xb') as stream:
                    size = 0
                    for block in response.iter_content(1024*1024):
                        size += len(block)
                        assert size <= 25_000_000 and not Path('STOP').exists()
                        assert shutil.disk_usage('.').free >= 50_000_000_000
                        stream.write(block)
            assert not target.exists()
            partial.rename(target)
            pin = dict(path=str(target), sha256=sha(target), bytes=target.stat().st_size)
            with downloads.open('a') as stream:
                stream.write(json.dumps(pin)+'\n')
            files.append(pin)
        value = validate(folder, args.kind, output)
        receipt = dict(utc=utc(), status='COMPLETE', files=files, metadata_only='selected verification summaries',
                       original_ref=spec['ref'], original_kernel_id=original['kernel_id'], original_version=1,
                       full_output_inventory_collected=False, original_metadata_files_recollected=0,
                       metric_calls=0, new_jobs=0, gpu_hours=0)
        with (folder/'summary-collection.json').open('x') as stream:
            json.dump(receipt, stream, indent=2)
            stream.write('\n')
        record.update(status=value['status'], summary=receipt,
                      result=dict(path=str(output/(base_name+'/result.json')),
                                  sha256=sha(output/(base_name+'/result.json'))))
    except BaseException as error:
        record.update(status='PARKED_ORIGINAL_SUMMARY_DIAGNOSE', error_type=type(error).__name__,
                      message=redact(str(error)).replace(str(Path.home()), '<HOME>'))
    finally:
        if session:
            session.close()
        requests.adapters.HTTPAdapter.send = send
    (destination/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
    paths = [destination]
    for name in ('latest-status.json', 'summary-collection.json', 'summary-downloads.jsonl', 'collected-summary'):
        if (folder/name).exists():
            paths.append(folder/name)
    if record['status'].startswith('PARKED'):
        blocked = Path('docs/v21/BLOCKED.md')
        with blocked.open('a') as stream:
            stream.write('\n## '+utc()+' — original summary collection parked\n\n- Item: '+folder.name+
                         '.\n- Evidence: `'+str(destination/'receipt.json')+'`.\n- Attempts: one read-only bounded observation, no new job.\n'
                         '- Next alternative: inspect retained original log and resume only missing metadata.\n'
                         '- User decision: none for diagnosis; no gate or integrity waiver.\n')
        paths.append(blocked)
    progress('RESULT v22/original '+args.kind+' summaries: '+record['status']+'; evidence='+str(destination/'receipt.json'))
    checkpoint('v22 collect '+folder.name+' verification summaries',
               'Bind matched F0 budgets only from the passing original full-cache audit and fresh quota; '
               'reuse certified sparse predecessor for the remaining blend frontier without rescoring seals.', paths)
    print(json.dumps(dict(status=record['status'], receipt=str(destination/'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
