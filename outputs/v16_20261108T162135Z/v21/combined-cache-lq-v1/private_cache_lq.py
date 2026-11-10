"""Private alternate-owner cache using existing verified local bytes only."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['.qa/v21/scripts','scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from stage_metric_cache import digest

ROOT = Path('outputs/v16_20261108T162135Z/v21/combined-cache-lq-v1')
OWNER = 'lquangnhtt'
REF = OWNER+'/sc203-v21-pinned-metric-wheels-20261110'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','upload','verify','grant'])
    args = parser.parse_args()
    docs = reenter()
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    from remote_v20c import Session, ACCOUNTS
    from common import redact, artifact, mutex
    root = ROOT.parent
    progress('PRE-STEP 5e/alternate-owner private cache '+args.action+': authority=AUTHORIZATION.md fix-3 allowed-account alternatives and private asset provision; duplicate check=original sirvesta128 dataset/kernel grants denied and preserved, no new metric requests, exact local model/wheel pins reused; account='+OWNER+', GPU=0. No audio/model download or public resource.')
    if args.action == 'prepare':
        assert not ROOT.exists()
        ROOT.mkdir()
        model = root/'metric-cache-v1/manifest.json'
        wheels = root/'offline-wheels-v1/prepared.json'
        failure = root/'private-grants/2026-11-10T220452.931821+0000/result.json'
        assert read(failure)['http_status'] == 403
        files = [dict(pin) for pin in read(model)['files']]
        archive = read(wheels)['archive']
        files.append(dict(name=Path(archive['path']).name,source=archive['path'],
            bytes=archive['bytes'],sha256=archive['sha256']))
        for pin in files:
            assert Path(pin['source']).stat().st_size == pin['bytes']
            assert digest(pin['source']) == pin['sha256']
        session = Session(OWNER,ROOT/'inventory-transport',{'ListDatasets','ListDatasetFiles'},read_only_account_lock=True)
        try:
            inventory = []
            for page in range(1,101):
                rows = session.api.dataset_list(mine=True,search='sc203',page=page)
                for row in rows:
                    ref = row.ref.removeprefix('/datasets/')
                    if ref.startswith(OWNER+'/sc203'):
                        listed = session.api.dataset_list_files(ref,page_size=100)
                        assert not listed.next_page_token, 'Preserve inventory and inspect pagination before upload'
                        inventory.append(dict(ref=ref,private=row.is_private,version=row.current_version_number,
                            files={f.name:f.total_bytes for f in listed.dataset_files}))
                if not rows:
                    break
            else:
                raise RuntimeError('Incomplete owner cache inventory')
        finally:
            session.close()
        assert not any(r['ref'] == REF for r in inventory), 'Verify existing canonical resource; do not create another'
        expected_sizes={pin['name']:pin['bytes'] for pin in files}
        assert not any(r['files'] == expected_sizes for r in inventory), 'Use existing matching private cache'
        manifest = dict(utc=utc(),status='VERIFIED_EXISTING_LOCAL_BYTES_ALTERNATE_OWNER',owner=OWNER,dataset=REF,
            files=files,total_bytes=sum(p['bytes'] for p in files),
            source_manifests=[artifact(model),artifact(wheels)],denied_source_grant=artifact(failure),
            inventory=inventory,downloads=0,new_audio=0,scientific_runtime_changed=False)
        (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        shutil.copyfile(__file__,ROOT/'private_cache_lq.py')
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — sirvesta128 owner IAM unavailable; alternate account cache\n\n'
                '- Item: both the private dataset and private kernel SetIamPolicy returned HTTP 403. The kernel export itself succeeded with unchanged hashes; no grant success is inferred.\n'
                '- Evidence: `'+str(failure)+'`; five recipient read attempts retained, with HTTP denials or a busy local observer lock.\n'
                '- Attempts: one dataset setter and one separately diagnosed kernel setter; no repeat writes. Five unsubmitted cache bootstrap bundles stay parked.\n'
                '- Next alternative: lquangnhtt SC203 private dataset inventory contains no matching combined cache. Upload the same already-local, verified two models and wheel archive once under this allowed owner, then verify private metadata/access before bootstrap or scientific use. The original sirvesta128 owner-local route remains usable.\n'
                '- User decision: none within the already-authorized six-account/private scope; no public resource or permission escalation.\n')
        progress('RESULT 5e/alternate-owner cache preparation: local pins PASS and read-only SC203 inventory complete; evidence='+str(ROOT/'manifest.json'))
        checkpoint('v21 prepare alternate-owner private pinned cache',
            'Upload the committed identical local cache once under lquangnhtt; verify private metadata and access, while preserving all original Phase R jobs.',
            [ROOT,'docs/v21/BLOCKED.md'])
        print(json.dumps(dict(status=manifest['status'],bytes=manifest['total_bytes'],inventory=len(inventory))),flush=True)
        return
    manifest=read(ROOT/'manifest.json')
    assert subprocess.check_output(['git','show','HEAD:'+str(ROOT/'manifest.json')]) == (ROOT/'manifest.json').read_bytes()
    assert manifest['dataset'] == REF
    for pin in manifest['files']:
        assert Path(pin['source']).stat().st_size == pin['bytes'] and digest(pin['source']) == pin['sha256']
    dest=ROOT/'operations'/(args.action+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    result=dict(utc=utc(),action=args.action,account=OWNER,dataset=REF,reentry_documents=docs,
        manifest_sha256=sha(ROOT/'manifest.json'),new_jobs=0,metric_calls=0,gpu_hours=0,downloads=0)
    session=guard=None
    try:
        if args.action == 'upload':
            from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
            from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile
            assert not (ROOT/'upload-intent.json').exists(), 'Reconcile original upload before another action'
            session=Session(OWNER,dest/'transport',{'ListDatasets','StartBlobUpload','CreateDataset'})
            matches=[]
            for page in range(1,101):
                rows=session.api.dataset_list(mine=True,search='sc203',page=page)
                matches.extend(r.ref.removeprefix('/datasets/') for r in rows if r.ref.removeprefix('/datasets/') == REF)
                if not rows: break
            else: raise RuntimeError('Incomplete owner inventory')
            assert not matches
            (ROOT/'upload-intent.json').write_text(json.dumps(dict(utc=utc(),dataset=REF,private=True,
                manifest_sha256=sha(ROOT/'manifest.json'),single_call_per_file=True),indent=2)+'\n')
            uploaded=[]
            for pin in manifest['files']:
                source=Path(pin['source'])
                request=ApiStartBlobUploadRequest()
                request.type=ApiBlobType.DATASET
                request.name=pin['name']
                request.content_length=pin['bytes']
                request.last_modified_epoch_seconds=int(source.stat().st_mtime)
                session.operation='v21_upload_existing_private_cache_alternate_owner'
                with session.api.build_kaggle_client() as client:
                    blob=client.blobs.blob_api_client.start_blob_upload(request)
                session.allow_storage(blob.create_url)
                with source.open('rb') as stream, session.requests.Session() as http:
                    response=http.put(blob.create_url,data=stream,headers={'Content-Length':str(pin['bytes'])})
                assert response.status_code in (200,201)
                file=ApiDatasetNewFile(); file.token=blob.token; uploaded.append(file)
                (dest/(pin['name']+'.receipt.json')).write_text(json.dumps(dict(utc=utc(),name=pin['name'],
                    bytes=pin['bytes'],sha256=pin['sha256'],http_status=response.status_code),indent=2)+'\n')
                print(json.dumps(dict(uploaded_file=pin['name'],bytes=pin['bytes'])),flush=True)
            request=ApiCreateDatasetRequest()
            request.owner_slug,request.slug=REF.split('/')
            request.title='SC203 v21 pinned metric models and wheels 20261110'
            request.is_private=True
            request.license_name='other'
            request.category_ids=[]
            request.description='Private SC203 operational cache of unchanged hash-pinned models and wheels. Original licenses apply. No audio or altered weights.'
            request.files=uploaded
            (ROOT/'create-intent.json').write_text(json.dumps(dict(utc=utc(),dataset=REF,private=True,single_call=True),indent=2)+'\n')
            session.operation='v21_create_private_cache_alternate_owner'
            with session.api.build_kaggle_client() as client:
                created=client.datasets.dataset_api_client.create_dataset(request)
            assert not created.error and created.ref.removeprefix('/datasets/') == REF
            result.update(status='CREATED_PENDING_VERIFICATION',ref=created.ref,created_status=created.status)
            (ROOT/'created.json').write_text(json.dumps(result,indent=2)+'\n')
        else:
            from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
            assert read(ROOT/'created.json')['ref'].removeprefix('/datasets/') == REF
            allowed={'GetDataset','ListDatasetFiles'}
            if args.action == 'grant':
                from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
                from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
                from inspect_sharing import viewer_plan
                from grant_private_inputs import members
                assert read(ROOT/'verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
                allowed |= {'GetIamPolicy','SetIamPolicy'}
                guard=mutex('remote-read-'+OWNER)
            session=Session(OWNER,dest/'transport',allowed,read_only_account_lock=args.action != 'grant')
            with session.api.build_kaggle_client() as client:
                req=ApiGetDatasetRequest(); req.owner_slug,req.dataset_slug=REF.split('/')
                meta=client.datasets.dataset_api_client.get_dataset(req)
                assert meta.ref == REF and meta.is_private
                listing=session.api.dataset_list_files(REF,page_size=100)
                sizes={f.name:f.total_bytes for f in listing.dataset_files}
                assert not listing.next_page_token and sizes == {pin['name']:pin['bytes'] for pin in manifest['files']}
                result.update(dataset_id=meta.id,version=meta.current_version_number,private=True,files=sizes)
                if args.action == 'grant':
                    resource=KaggleResourceId(); resource.type=KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS; resource.id=meta.id
                    req=GetIamPolicyRequest(); req.resource_id=resource
                    before=client.security.iam_client.get_iam_policy(req)
                    assert before.owner.user.avatar.user_name == OWNER
                    (dest/'before.json').write_text(json.dumps(before.to_dict(),indent=2)+'\n')
                    old=members(before); recipients=sorted(set(ACCOUNTS)-{OWNER}); needed={('user',a) for a in recipients}
                    if not needed <= old.get('CANONICAL_ROLE_VIEWER',set()):
                        change=SetIamPolicyRequest(); change.resource_id=resource; change.policy=viewer_plan(before,OWNER,recipients)
                        (dest/'intent.json').write_text(json.dumps(dict(utc=utc(),request=change.to_dict(),before=artifact(dest/'before.json'),single_call=True),indent=2)+'\n')
                        client.security.iam_client.set_iam_policy(change)
                    after=client.security.iam_client.get_iam_policy(req)
                    (dest/'after.json').write_text(json.dumps(after.to_dict(),indent=2)+'\n')
                    new=members(after)
                    assert needed <= new.get('CANONICAL_ROLE_VIEWER',set())
                    assert all(m <= new.get(role,set()) for role,m in old.items())
                    assert all(m == new.get(role,set()) for role,m in old.items() if role != 'CANONICAL_ROLE_VIEWER')
                    result.update(status='PRIVATE_CACHE_VIEWERS_VERIFIED',recipients=recipients)
                    (ROOT/'grant-verified.json').write_text(json.dumps(result,indent=2)+'\n')
                else:
                    result['status']='VERIFIED_PRIVATE_CACHE_METADATA'
                    with (ROOT/'verified.json').open('x') as stream: json.dump(result,stream,indent=2)
    except BaseException as exc:
        result.update(status='PARKED_DIAGNOSE_NO_RETRY',error_type=type(exc).__name__,message=redact(str(exc)))
    finally:
        if session is not None: session.close()
        if guard is not None: guard.close()
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    paths=[ROOT]
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — alternate private cache '+args.action+' parked\n\n- Item: '+result['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one operation, no retry or scientific call.\n- Next alternative: inspect saved request/transport, retain owner-local scoring and original jobs.\n- User decision: none for permitted private alternatives.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT 5e/alternate-owner private cache '+args.action+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 alternate-owner private cache '+args.action,
        'Verify original cache ownership/access before any recipient bootstrap; continue Phase R and unique train-dev baselines with all scientific gates intact.',paths)
    print(json.dumps(dict(status=result['status'],receipt=str(dest/'result.json'))),flush=True)
    if result['status'].startswith('PARKED'): raise SystemExit(2)

if __name__ == '__main__':
    main()
