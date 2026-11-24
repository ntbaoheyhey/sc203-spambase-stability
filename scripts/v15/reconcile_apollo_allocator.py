"""Read and collect the already submitted allocator attempt; never submit again."""
from common import *
from remote import Session
from second_model_quota_sdk import fetch_quota
from kagglesdk.kernels.types.kernels_api_service import (
    ApiGetKernelRequest, ApiListKernelSessionOutputRequest,
)


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    ctx = launch('apollo-a2-reconcile-' + stamp,
                 'scripts/v15/reconcile_apollo_allocator.py', device='network')
    folder = OUT/'second-model/gpu-attempt-a2'
    dest = folder/('reconcile-' + stamp)
    dest.mkdir()
    assert not (folder/'collection-complete.json').exists(), 'Already collected; use local evidence'
    submitted = read(folder/'submission.json')
    identity = read(folder/'identity-verified.json')
    ref = identity['kernel']
    assert submitted['version'] == identity['version'] == 2
    assert submitted['ref'].removeprefix('/code/') == ref
    session = None
    result = {'utc': now(), 'kernel': ref, 'version': 2,
              'submission_calls': 0, 'downloaded': []}
    try:
        session = Session('lquangnhtt', dest/'transport', {
            'GetKernel', 'GetKernelSessionStatus', 'ListKernelSessionOutput',
            'GetAcceleratorQuotaStatistics'})
        request = ApiGetKernelRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        session.operation = 'verify_existing_allocator_kernel_source'
        with session.api.build_kaggle_client() as client:
            remote = client.kernels.kernels_api_client.get_kernel(request)
        assert remote.metadata.is_private
        assert hashlib.sha256(remote.blob.source.encode()).hexdigest() == identity['script_sha256']
        session.operation = 'read_allocator_attempt_status'
        status = session.api.kernels_status(ref).status.name
        result.update(status=status)
        if status not in ('COMPLETE', 'ERROR', 'CANCELLED'):
            return
        local = OUT/'local-only'/('apollo-a2-' + stamp)
        local.mkdir()
        request = ApiListKernelSessionOutputRequest()
        request.user_name, request.kernel_slug = ref.split('/')
        page = 0
        while True:
            session.operation = 'list_terminal_allocator_output'
            with session.api.build_kaggle_client() as client:
                output = client.kernels.kernels_api_client.list_kernel_session_output(request)
            if output.log:
                (local/f'kernel-{page}.raw.log').write_text(output.log)
                (dest/f'kernel-{page}.redacted.log').write_text(redact(output.log))
            for item in output.files:
                stop()
                name = Path(item.file_name)
                assert not name.is_absolute() and '..' not in name.parts
                target = local/name
                target.parent.mkdir(parents=True, exist_ok=True)
                url = session.requests.utils.urlparse(item.url)
                assert url.scheme == 'https' and url.hostname == 'www.kaggleusercontent.com'
                session.storage_hosts.add(url.hostname)
                session.operation = 'download_allocator_attempt_output'
                response = session.requests.get(item.url, stream=True,
                                               timeout=(45, 1800), allow_redirects=False)
                assert response.status_code == 200
                with target.open('xb') as stream:
                    for block in response.iter_content(8*1024*1024):
                        stream.write(block)
                result['downloaded'].append(dict(artifact(target), bytes=target.stat().st_size))
            if not output.next_page_token:
                break
            request.page_token = output.next_page_token
            page += 1
        root = local/'sc203-v15-apollo-t4'
        manifest = read(root/'artifact-manifest.json')
        for name, pin in manifest['files'].items():
            path = Path(name)
            assert not path.is_absolute() and '..' not in path.parts
            assert sha(root/path) == pin['sha256']
            assert (root/path).stat().st_size == pin['bytes']
        for path in root.rglob('*'):
            if path.is_file() and path.suffix in ('.json', '.log'):
                target = dest/path.relative_to(root)
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open('x') as stream:
                    stream.write(redact(path.read_text()))
        session.operation = 'fresh_quota_after_allocator_attempt'
        q = fetch_quota(session.api)
        gpu = q.gpu_quota
        quota = {'utc': now(), 'total_hours': gpu.total_time_allowed.total_seconds()/3600,
                 'used_hours': gpu.time_used.total_seconds()/3600,
                 'reserved_hours': gpu.time_reserved.total_seconds()/3600,
                 'available_hours': (gpu.total_time_allowed-gpu.time_used-gpu.time_reserved).total_seconds()/3600,
                 'refresh_utc': str(q.quota_refresh_time)}
        put(dest/'quota-after.json', quota)
        timing = read(root/'session.json')
        delta = quota['used_hours'] - read(folder/'quota-before.json')['used_hours']
        measured = timing['conservative_t4_hours']
        inference = read(root/'inference-result.json') if (root/'inference-result.json').exists() else None
        failure = read(root/'failure.json') if (root/'failure.json').exists() else None
        result.update(status='verified_download', kernel_status=status, manifest_verified=True,
                      output_root=str(root), sources=inference['sources'] if inference else 0,
                      inference_status=inference['status'] if inference else 'no_inference_result',
                      failure=failure, t4_hours=max(measured, delta))
        entry = {'entry_id': 'v15_apollo_a2', 'utc': now(), 'account': 'lquangnhtt',
                 'kernel': ref, 'version': 2, 't4_hours': max(measured, delta),
                 'allocated_runtime_t4_hours': measured, 'quota_delta_hours': delta,
                 'accounting': 'conservative max(measured two-T4 runtime, fresh quota delta)',
                 'session': artifact(dest/'session.json'),
                 'quota_after': artifact(dest/'quota-after.json'),
                 'outcome': result['inference_status'], 'sources': result['sources']}
        with Path('registry/v15-gpu-ledger.jsonl').open('a+') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            stream.seek(0)
            rows = [json.loads(line) for line in stream if line.strip()]
            assert not any(row['entry_id'] == entry['entry_id'] for row in rows)
            stream.write(json.dumps(entry, ensure_ascii=False) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        put(folder/'collection-complete.json', {'utc': now(), 'receipt': str(dest/'result.json'),
            'sources': result['sources'], 'resubmit_allowed': False, 'terminal_attempt': True})
    except BaseException as error:
        result.update(status='blocked', error_type=type(error).__name__,
                      http_status=getattr(error, 'status', None), message=redact(str(error)))
    finally:
        if session:
            session.close()
        result['utc'] = now()
        put(dest/'result.json', result)
        record(ctx, 'v15_apollo_a2_reconcile_' + stamp, list(dest.rglob('*.json')),
               status=result['status'])
        print(json.dumps({key: value for key, value in result.items() if key != 'downloaded'}))


if __name__ == '__main__':
    main()
