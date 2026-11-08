"""Read back the private s2 archive; remote SHA256 required before GPU."""
from common import *
from remote import Session
import contextlib
import io
import zipfile


def main():
    ctx = launch('s2-remote-verify', 'scripts/v15/verify_s2.py', device='network')
    dest = OUT / 'new-private-s2'
    source = read(dest / 'upload-result.json')
    assert source['status'] == 'created_pending_remote_hash'
    account, slug = source['dataset'].split('/')
    result = {'dataset': source['dataset'], 'account': account, 'gpu_submissions': 0,
              'automatic_retries': 0, 'expected_sha256': source['archive_sha256']}
    session = None
    try:
        session = Session(account, dest / 'verify-transport',
                          {'GetDataset', 'ListDatasetFiles', 'DownloadDataset'})
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest, ApiDownloadDatasetRequest
        session.operation = 'verify_private_metadata'
        req = ApiGetDatasetRequest()
        req.owner_slug, req.dataset_slug = account, slug
        with session.api.build_kaggle_client() as client:
            metadata = client.datasets.dataset_api_client.get_dataset(req)
        assert metadata.is_private and metadata.ref == source['dataset']
        put(dest / 'remote-metadata.json', {'utc': now(), 'ref': metadata.ref,
            'private': metadata.is_private, 'bytes': metadata.total_bytes,
            'version': metadata.current_version_number})
        session.operation = 'verify_remote_inventory'
        inventory = session.api.dataset_list_files(source['dataset'], page_size=100)
        files = [{'name': x.name, 'bytes': x.total_bytes} for x in inventory.dataset_files]
        put(dest / 'remote-files.json', {'utc': now(), 'files': files, 'has_next_page': bool(inventory.next_page_token)})
        assert not inventory.next_page_token
        assert files == [{'name': 'SC203_v8_inputs.bin', 'bytes': source['bytes']}]
        session.operation = 'download_locked_archive'
        request = ApiDownloadDatasetRequest()
        request.owner_slug, request.dataset_slug = account, slug
        request.dataset_version_number = metadata.current_version_number
        request.file_name = 'SC203_v8_inputs.bin'
        request.raw = True
        with session.api.build_kaggle_client() as client:
            response = client.datasets.dataset_api_client.download_dataset(request)
        if response.status_code in (301, 302, 303, 307, 308):
            url = response.headers['Location']
            session.allow_storage(url)
            response.close()
            response = session.requests.Session().get(url, stream=True, allow_redirects=False, timeout=(45, 1800))
        assert response.status_code == 200
        local = OUT / 'local-only/s2-remote-readback.bin'
        local.parent.mkdir(exist_ok=True)
        digest = hashlib.sha256()
        size = 0
        with local.open('xb') as stream:
            for chunk in response.iter_content(8 * 1024 * 1024):
                stop()
                size += len(chunk)
                assert size <= source['bytes'], 'Unexpected download length'
                digest.update(chunk)
                stream.write(chunk)
        response.close()
        assert size == source['bytes'] and digest.hexdigest() == source['archive_sha256'], 'Remote hash mismatch'
        result.update(status='verified_private', remote_sha256=digest.hexdigest(), sha256=digest.hexdigest(),
                      bytes=size, private=True, verification='full remote download SHA256', local_readback=str(local))
        put(dest / 'verified.json', dict(result, utc=now()))
    except BaseException as error:
        result.update(status='blocked', error_type=type(error).__name__,
                      http_status=getattr(error, 'status', getattr(getattr(error, 'response', None), 'status_code', None)),
                      operation=session.operation if session else 'authenticate',
                      reason=redact(str(error)) if isinstance(error, (AssertionError, AttributeError, TypeError)) else 'Remote read failed; do not retry',
                      action='STOP_S2_BRANCH_NO_RETRY')
    finally:
        if session:
            session.close()
        result.update(utc=now(), wall_s=time.monotonic() - ctx['start'])
        put(dest / 'verify-result.json', result)
        record(ctx, 'v15_s2_remote_verify', [dest / 'verify-result.json'], status=result['status'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
