"""Verify the authorized s1 ref via owner inventory, file list, full SHA256."""
from common import *
from remote import Session
import contextlib
import io


def main():
    ctx = launch('s1-attempt2-verify', 'scripts/v15/verify_s1_attempt2.py', device='network')
    dest = OUT/'s1-create-attempt2/verification'
    dest.mkdir(exist_ok=False)
    created = read(OUT/'s1-create-attempt2/result.json')
    assert created['status'] in ('created_pending_remote_hash','already_exists_pending_remote_hash')
    account, slug = created['dataset'].split('/')
    assert account == 'aajayagh' and slug == 'sc203-v14-inputs-s1-20261107'
    result = {'dataset':created['dataset'],'account':account,'gpu_submissions':0,'automatic_retries':0,
        'expected_sha256':created['archive_sha256'],'create_receipt':artifact(OUT/'s1-create-attempt2/result.json'),
        'metadata_route':'Complete private owner inventory; no GetDataset needed'}
    session = None
    try:
        session = Session(account,dest/'transport',{'ListDatasets','ListDatasetFiles','DownloadDataset'})
        session.operation = 'verify_private_owner_inventory'
        matches = []
        for page in range(1,101):
            stop()
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                rows = session.api.dataset_list(mine=True,page=page)
            matches.extend(d for d in rows if d.ref.removeprefix('/datasets/') == created['dataset'])
            if not rows:
                break
        else:
            raise RuntimeError('Incomplete owner inventory')
        assert len(matches) == 1, 'Created s1 not found uniquely in owner inventory'
        meta = matches[0]
        assert meta.is_private is True
        put(dest/'remote-metadata.json',{'utc':now(),'ref':created['dataset'],'private':meta.is_private,
            'bytes':meta.total_bytes,'version':meta.current_version_number,'source':'owner dataset listing'})
        session.operation = 'verify_remote_file_list'
        inventory = session.api.dataset_list_files(created['dataset'],page_size=100)
        files = [{'name':x.name,'bytes':x.total_bytes} for x in inventory.dataset_files]
        put(dest/'remote-files.json',{'utc':now(),'files':files,'has_next_page':bool(inventory.next_page_token)})
        assert not inventory.next_page_token
        assert files == [{'name':'SC203_v8_inputs.bin','bytes':created['bytes']}]
        from kagglesdk.datasets.types.dataset_api_service import ApiDownloadDatasetRequest
        request = ApiDownloadDatasetRequest()
        request.owner_slug, request.dataset_slug = account, slug
        request.dataset_version_number = meta.current_version_number
        request.file_name, request.raw = 'SC203_v8_inputs.bin', True
        session.operation = 'full_archive_readback'
        with session.api.build_kaggle_client() as client:
            response = client.datasets.dataset_api_client.download_dataset(request)
        if response.status_code in (301,302,303,307,308):
            url = response.headers['Location']
            session.allow_storage(url)
            response.close()
            response = session.requests.Session().get(url,stream=True,allow_redirects=False,timeout=(45,1800))
        assert response.status_code == 200
        local = OUT/'local-only/s1-attempt2-remote-readback.bin'
        local.parent.mkdir(exist_ok=True)
        size, digest = 0, hashlib.sha256()
        with local.open('xb') as stream:
            for chunk in response.iter_content(8*1024*1024):
                stop()
                size += len(chunk)
                assert size <= created['bytes']
                digest.update(chunk)
                stream.write(chunk)
        response.close()
        assert size == created['bytes'] and digest.hexdigest() == created['archive_sha256'], 'Remote hash mismatch'
        result.update(status='verified_private',sha256=digest.hexdigest(),remote_sha256=digest.hexdigest(),
            bytes=size,private=True,verification='full remote download SHA256',local_readback=str(local))
        put(dest/'verified.json',dict(result,utc=now()))
    except BaseException as error:
        result.update(status='blocked',error_type=type(error).__name__,http_status=getattr(error,'status',None),
            operation=session.operation if session else 'authenticate',action='STOP_S1_BRANCH_NO_RETRY',
            reason=redact(str(error)) if isinstance(error,(AssertionError,AttributeError,TypeError,RuntimeError)) else 'Remote read failed; do not retry')
    finally:
        if session:
            result['transport'] = session.transport
            session.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v15_s1_attempt2_verify',[dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k != 'transport'}))


if __name__ == '__main__':
    main()
