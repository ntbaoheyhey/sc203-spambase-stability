"""The single explicitly authorized s1 create attempt 2/2; never retry."""
from common import *
from remote import Session
from dataset_request import private_dataset_request, create_once
import contextlib
import io
import importlib.metadata


def main():
    ctx = launch('s1-create-attempt2', 'scripts/v15/create_s1_attempt2.py', device='network')
    guard = mutex('uploader')
    dest = OUT/'s1-create-attempt2'
    dest.mkdir(exist_ok=False)
    approval = read(OUT/'r2-authorization/user-approval.json')
    assert approval['permissions']['s1_create_one_more_attempt'] is True
    amendment = approval['amendment']
    assert sha(amendment['path']) == amendment['sha256']
    assert hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+amendment['path']])).hexdigest() == amendment['sha256']
    account, slug = 'aajayagh', 'sc203-v14-inputs-s1-20261107'
    ref = account+'/'+slug
    archive = V8/'dataset-s1/payload/SC203_v8_inputs.bin'
    build = read(V8/'dataset-s1/build.json')
    assert archive.stat().st_size == build['bytes'] == 3151064995
    assert sha(archive) == build['sha256'] == 'fb4c688cf4bb6529e24a812081083abfaaa8bf72c89fe6ff1097c1053b6e1840'
    result = {'account':account,'dataset':ref,'private':True,'archive_sha256':build['sha256'],
              'bytes':build['bytes'],'automatic_retries':0,'gpu_submissions':0,'create_calls':0,
              'kaggle_version':importlib.metadata.version('kaggle'),'authorization':artifact(OUT/'r2-authorization/user-approval.json')}
    session = None
    operation = 'authenticate'
    try:
        session = Session(account,dest/'transport',{'ListDatasets','StartBlobUpload','CreateDataset'})
        operation = session.operation = 'fresh_owner_listing_before_attempt2'
        items = []
        for page in range(1,101):
            stop()
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                datasets = session.api.dataset_list(mine=True,page=page)
            rows = [{'ref':d.ref,'private':d.is_private,'bytes':d.total_bytes,'version':d.current_version_number} for d in datasets]
            put(dest/('owner-page-'+str(page)+'.json'),{'utc':now(),'rows':rows})
            items.extend(rows)
            if not rows:
                break
        else:
            raise RuntimeError('Owner listing incomplete; no create allowed')
        matches = [r for r in items if r['ref'].removeprefix('/datasets/') == ref]
        put(dest/'owner-list-result.json',{'utc':now(),'listing_complete':True,'matches':matches,'dataset_exists':bool(matches)})
        if matches:
            assert len(matches) == 1 and matches[0]['private'] is True
            result.update(status='already_exists_pending_remote_hash',upload_calls=0,create_calls=0)
        else:
            from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
            stop()
            put(dest/'upload-intent.json',{'utc':now(),'account':account,'dataset':ref,'private':True,
                'archive':artifact(archive),'bytes':build['bytes'],'attempt':2,'maximum_attempts':2,
                'authorization':result['authorization'],'fresh_absence':artifact(dest/'owner-list-result.json'),
                'prior_intent':artifact('outputs/v14_20261107T161546Z/new-private-s1/upload-intent.json'),
                'blob_reuse':'Unavailable: prior process retained token in memory only; no token persisted',
                'operations':['one StartBlobUpload','one signed storage PUT'],'no_retry':True})
            operation = session.operation = 'start_blob_upload_attempt2'
            req = ApiStartBlobUploadRequest()
            req.type, req.name = ApiBlobType.DATASET, archive.name
            req.content_length, req.last_modified_epoch_seconds = build['bytes'], int(archive.stat().st_mtime)
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                with session.api.build_kaggle_client() as client:
                    blob = client.blobs.blob_api_client.start_blob_upload(req)
            session.allow_storage(blob.create_url)
            operation = session.operation = 'upload_bytes_attempt2'
            with archive.open('rb') as stream:
                response = session.requests.Session().put(blob.create_url,data=stream,
                    headers={'Content-Length':str(build['bytes'])},allow_redirects=False,timeout=(45,1800))
            assert response.status_code in (200,201)
            put(dest/'bytes-uploaded.json',{'utc':now(),'http_status':response.status_code,
                'bytes':build['bytes'],'archive_sha256':build['sha256'],'token_or_signed_url_logged':False})
            response.close()
            stop()
            request = private_dataset_request(account,slug,'SC203 v14 inputs s1 20261107',blob.token)
            put(dest/'create-intent.json',{'utc':now(),'account':account,'dataset':ref,'private':True,
                'attempt':2,'maximum_attempts':2,'description':'s1 create attempt 2/2 after TypeError fix',
                'authorization':result['authorization'],'upload_intent':artifact(dest/'upload-intent.json'),
                'wrapper':artifact('scripts/v15/dataset_request.py'),
                'metadata':{'id':ref,'title':request.title,'licenses':[{'name':'other'}],
                            'files':[{'name':archive.name,'type':'ApiDatasetNewFile'}]},'no_retry':True})
            operation = session.operation = 'create_private_dataset_attempt2'
            result['create_calls'] = 1
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                with session.api.build_kaggle_client() as client:
                    created = create_once(client.datasets.dataset_api_client,request)
            result.update(status='created_pending_remote_hash',returned_ref=created.ref,returned_status=created.status)
    except BaseException as error:
        result.update(status='blocked',operation=operation,error_type=type(error).__name__,
            http_status=getattr(error,'status',getattr(getattr(error,'response',None),'status_code',None)),
            action='STOP_S1_BRANCH; no third create or replay')
    finally:
        if session:
            result['transport'] = session.transport
            session.close()
        result.update(utc=now(),wall_s=time.monotonic()-ctx['start'])
        put(dest/'result.json',result)
        record(ctx,'v15_s1_create_attempt2',[dest/'result.json'],status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k != 'transport'}))


if __name__ == '__main__':
    main()
