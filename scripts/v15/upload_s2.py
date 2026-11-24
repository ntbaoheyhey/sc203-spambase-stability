"""One authorized private s2 upload/create; immutable intents and no retries."""
from common import *
from remote import Session
from dataset_request import private_dataset_request, create_once
import contextlib
import io
import importlib.metadata


def main():
    ctx = launch('s2-private-upload', 'scripts/v15/upload_s2.py', device='network')
    guard = mutex('uploader')
    dest = OUT / 'new-private-s2'
    dest.mkdir(exist_ok=True)
    account = 'lquangnhtt'
    slug = 'sc203-v15-inputs-s2-20261108'
    ref = account + '/' + slug
    archive = V8 / 'dataset-s2/payload/SC203_v8_inputs.bin'
    build = read(V8 / 'dataset-s2/build.json')
    assert not (dest / 'upload-intent.json').exists(), 'Intent consumed; reconcile only'
    assert sha(archive) == build['sha256'] and archive.stat().st_size == build['bytes']
    assert read(OUT / 'prereg-commit.json')['file']['sha256'] == sha(DOCS / 'PREREG_v15.md')
    result = {'account': account, 'dataset': ref, 'private': True,
              'archive_sha256': build['sha256'], 'bytes': build['bytes'],
              'automatic_retries': 0, 'gpu_submissions': 0,
              'kaggle_version': importlib.metadata.version('kaggle')}
    session = None
    operation = 'authenticate'
    try:
        session = Session(account, dest / 'transport', {'StartBlobUpload', 'CreateDataset'})
        from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
        stop()
        put(dest / 'upload-intent.json', {
            'utc': now(), 'account': account, 'dataset': ref, 'private': True,
            'archive': artifact(archive), 'bytes': build['bytes'],
            'attempt': 1, 'maximum_attempts': 1,
            'authorization': 'v15 A clarification: local locked s2 bytes may be uploaded privately to lquangnhtt',
            'operations': ['StartBlobUpload', 'one signed storage PUT'],
            'credential_values_logged': False})
        operation = session.operation = 'start_blob_upload'
        req = ApiStartBlobUploadRequest()
        req.type = ApiBlobType.DATASET
        req.name = archive.name
        req.content_length = build['bytes']
        req.last_modified_epoch_seconds = int(archive.stat().st_mtime)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with session.api.build_kaggle_client() as client:
                blob = client.blobs.blob_api_client.start_blob_upload(req)
        session.allow_storage(blob.create_url)
        operation = session.operation = 'upload_bytes'
        with archive.open('rb') as stream:
            response = session.requests.Session().put(
                blob.create_url, data=stream, headers={'Content-Length': str(build['bytes'])},
                allow_redirects=False, timeout=(45, 1800))
        assert response.status_code in (200, 201)
        put(dest / 'bytes-uploaded.json', {
            'utc': now(), 'http_status': response.status_code,
            'bytes': build['bytes'], 'archive_sha256': build['sha256'],
            'signed_url_or_blob_token_logged': False})
        stop()
        request = private_dataset_request(account, slug, 'SC203 v15 inputs s2 20261108', blob.token)
        put(dest / 'create-intent.json', {
            'utc': now(), 'account': account, 'dataset': ref, 'private': True,
            'upload_intent': artifact(dest / 'upload-intent.json'),
            'wrapper': artifact('scripts/v15/dataset_request.py'),
            'metadata': {'id': ref, 'title': request.title, 'licenses': [{'name': 'other'}],
                         'files': [{'name': archive.name, 'type': 'ApiDatasetNewFile'}]},
            'attempt': 1, 'maximum_attempts': 1})
        operation = session.operation = 'create_private_dataset'
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            with session.api.build_kaggle_client() as client:
                created = create_once(client.datasets.dataset_api_client, request)
        result.update(status='created_pending_remote_hash', returned_ref=created.ref,
                      returned_status=created.status)
    except BaseException as error:
        result.update(status='blocked', operation=operation, error_type=type(error).__name__,
                      http_status=getattr(error, 'status', getattr(getattr(error, 'response', None), 'status_code', None)),
                      action='STOP_S2_BRANCH; preserve intents; do not resend')
    finally:
        if session:
            result['transport'] = session.transport
            session.close()
        result.update(utc=now(), wall_s=time.monotonic() - ctx['start'])
        put(dest / 'upload-result.json', result)
        record(ctx, 'v15_s2_private_upload', [dest / 'upload-result.json'], status=result['status'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
