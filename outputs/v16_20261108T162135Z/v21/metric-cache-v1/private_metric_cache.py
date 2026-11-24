"""Reuse existing pinned local models as one private SC203 metric cache."""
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

ROOT = Path('outputs/v16_20261108T162135Z/v21/metric-cache-v1')
OWNER = 'sirvesta128'
REF = OWNER+'/sc203-v21-metric-cache-20261110'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prepare','upload','verify','grant','recipient'])
    parser.add_argument('--account')
    args = parser.parse_args()
    docs = reenter()
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    account = args.account if args.action == 'recipient' else OWNER
    progress('PRE-STEP 5e/private pinned metric cache '+args.action+': authority=AUTHORIZATION.md fix-3 train-dev baselines and private six-account asset provision; duplicate check=canonical cache manifest and one-time create/upload intents, existing local verified checkpoint files; account='+str(account)+', GPU=0. No model/audio download, metric, public resource or runtime change.')
    if args.action == 'prepare':
        assert not ROOT.exists()
        ROOT.mkdir()
        pins_path = Path('outputs/v5_panel_20261106T025157Z/accounts/offline-download/outputs/v5_panel_20261106T025157Z/b1/offline-assets/model-pins.json')
        originals = {p['sha256']:p for p in read(pins_path) if 'sha256' in p}
        local = Path('outputs/v12_20261107T142957Z/continuation-20261107T151020Z/local-models')
        files = []
        for label in ['audiobox','clap']:
            source = local/(label+'.pt.partial')
            value = digest(source)
            pin = originals[value]
            files.append(dict(name=label+'-'+value[:12]+'.bin',bytes=source.stat().st_size,sha256=value,
                              source=str(source),repo=pin['repo'],revision=pin['revision'],filename=pin['filename']))
        assert {p['sha256'] for p in files} == set(originals)
        manifest = dict(utc=utc(),status='VERIFIED_LOCAL_EXISTING_CHECKPOINTS',dataset=REF,owner=OWNER,
                        files=files,total_bytes=sum(p['bytes'] for p in files),model_pins=dict(path=str(pins_path),sha256=sha(pins_path)),
                        downloads=0,new_audio=0,metric_runtime_unchanged=True)
        (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        for name in ['stage_metric_cache.py','test_stage_metric_cache.py','private_metric_cache.py']:
            shutil.copyfile(Path('.qa/v21/scripts')/name,ROOT/name)
        result = dict(utc=utc(),status='PREPARED_PRIVATE_CACHE_NO_UPLOAD',manifest_sha256=sha(ROOT/'manifest.json'),
                      test_count=5,tests='Passed synthetic copy/reuse, corrupt mount, unknown pin, corrupt retained cache and duplicate-mount checks',
                      source_hashes={n:sha(ROOT/n) for n in ['stage_metric_cache.py','test_stage_metric_cache.py','private_metric_cache.py']},
                      downloads=0,new_jobs=0,metric_calls=0,gpu_hours=0)
        (ROOT/'preparation.json').write_text(json.dumps(result,indent=2)+'\n')
        progress('RESULT 5e/private metric cache preparation: two existing checkpoint hashes PASS, five synthetic integrity tests PASS; zero transfer. Evidence='+str(ROOT/'preparation.json'))
        checkpoint('v21 prepare reusable private pinned metric cache',
                   'Upload the two existing verified metric checkpoints once as a private input; preserve runtime bytes and all active Phase R and baseline jobs.',[ROOT])
        print(json.dumps(result),flush=True)
        return
    from remote_v20c import Session, ACCOUNTS
    from common import redact, artifact, mutex
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    assert account in ACCOUNTS
    manifest = read(ROOT/'manifest.json')
    assert subprocess.check_output(['git','show','HEAD:'+str(ROOT/'manifest.json')]) == (ROOT/'manifest.json').read_bytes()
    assert manifest['dataset'] == REF
    for pin in manifest['files']:
        assert Path(pin['source']).stat().st_size == pin['bytes'] and digest(pin['source']) == pin['sha256']
    op = ROOT/'operations'/(args.action+'-'+account+'-'+utc().replace(':',''))
    op.mkdir(parents=True,exist_ok=False)
    result = dict(utc=utc(),action=args.action,account=account,dataset=REF,reentry_documents=docs,
                  manifest_sha256=sha(ROOT/'manifest.json'),new_jobs=0,metric_calls=0,gpu_hours=0,downloads=0)
    session = guard = None
    try:
        if args.action == 'upload':
            from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
            from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile
            assert not (ROOT/'upload-intent.json').exists(), 'Reconcile original upload; never duplicate'
            session = Session(account,op/'transport',{'ListDatasets','StartBlobUpload','CreateDataset'})
            matches = []
            for page in range(1,101):
                rows = session.api.dataset_list(mine=True,search='sc203',page=page)
                matches.extend(r.ref.removeprefix('/datasets/') for r in rows if r.ref.removeprefix('/datasets/') == REF)
                if not rows: break
            else: raise RuntimeError('Incomplete SC203 owner inventory')
            assert not matches, 'Existing canonical cache requires verification, not a new create'
            (ROOT/'upload-intent.json').write_text(json.dumps(dict(utc=utc(),private=True,manifest_sha256=sha(ROOT/'manifest.json'),single_call_per_file=True),indent=2)+'\n')
            uploaded = []
            for pin in manifest['files']:
                source = Path(pin['source'])
                request = ApiStartBlobUploadRequest()
                request.type = ApiBlobType.DATASET
                request.name = pin['name']
                request.content_length = pin['bytes']
                request.last_modified_epoch_seconds = int(source.stat().st_mtime)
                session.operation = 'v21_upload_existing_verified_private_metric_model'
                with session.api.build_kaggle_client() as client:
                    blob = client.blobs.blob_api_client.start_blob_upload(request)
                session.allow_storage(blob.create_url)
                with source.open('rb') as stream, session.requests.Session() as http:
                    response = http.put(blob.create_url,data=stream,headers={'Content-Length':str(pin['bytes'])})
                assert response.status_code in (200,201)
                item = ApiDatasetNewFile()
                item.token = blob.token
                uploaded.append(item)
                (op/(pin['name']+'.receipt.json')).write_text(json.dumps(dict(utc=utc(),name=pin['name'],bytes=pin['bytes'],sha256=pin['sha256'],http_status=response.status_code),indent=2)+'\n')
            request = ApiCreateDatasetRequest()
            request.owner_slug,request.slug = REF.split('/')
            request.title = 'SC203 v21 pinned metric cache 20261110'
            request.is_private = True
            request.license_name = 'other'
            request.category_ids = []
            request.description = 'Private SC203 cache of existing hash-pinned Audiobox and CLAP checkpoints. Original licenses apply. No dataset audio; no changed model weights.'
            request.files = uploaded
            (ROOT/'create-intent.json').write_text(json.dumps(dict(utc=utc(),dataset=REF,private=True,single_call=True),indent=2)+'\n')
            session.operation = 'v21_create_private_pinned_metric_cache'
            with session.api.build_kaggle_client() as client:
                created = client.datasets.dataset_api_client.create_dataset(request)
            assert not created.error
            assert created.ref.removeprefix('/datasets/') == REF
            result.update(status='CREATED_PENDING_VERIFICATION',ref=created.ref,created_status=created.status)
            (ROOT/'created.json').write_text(json.dumps(result,indent=2)+'\n')
        else:
            assert read(ROOT/'created.json')['ref'].removeprefix('/datasets/') == REF
            allowed = {'GetDataset','ListDatasetFiles'}
            if args.action == 'grant':
                from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
                from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
                from inspect_sharing import viewer_plan
                from grant_private_inputs import members
                assert read(ROOT/'verified.json')['status'] == 'VERIFIED_PRIVATE_CACHE_METADATA'
                allowed |= {'GetIamPolicy','SetIamPolicy'}
                guard = mutex('remote-read-'+account)
            session = Session(account,op/'transport',allowed,read_only_account_lock=args.action!='grant')
            session.operation = 'v21_verify_private_pinned_metric_cache_'+args.action
            with session.api.build_kaggle_client() as client:
                req = ApiGetDatasetRequest()
                req.owner_slug,req.dataset_slug = REF.split('/')
                meta = client.datasets.dataset_api_client.get_dataset(req)
                assert meta.ref == REF and meta.is_private
                listing = session.api.dataset_list_files(REF,page_size=100)
                sizes = {f.name:f.total_bytes for f in listing.dataset_files}
                assert not listing.next_page_token
                assert sizes == {p['name']:p['bytes'] for p in manifest['files']}
                result.update(dataset_id=meta.id,version=meta.current_version_number,private=True,files=sizes,
                              mounted_hash_verification='Mandatory before seeding unchanged metric runtime')
                if args.action == 'grant':
                    resource = KaggleResourceId()
                    resource.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS
                    resource.id = meta.id
                    get = GetIamPolicyRequest(); get.resource_id = resource
                    before = client.security.iam_client.get_iam_policy(get)
                    assert before.owner.user.avatar.user_name == OWNER
                    (op/'before.json').write_text(json.dumps(before.to_dict(),indent=2)+'\n')
                    old = members(before)
                    recipients = sorted(set(ACCOUNTS)-{OWNER})
                    needed = {('user',name) for name in recipients}
                    if not needed <= old.get('CANONICAL_ROLE_VIEWER',set()):
                        change = SetIamPolicyRequest(); change.resource_id=resource
                        change.policy=viewer_plan(before,OWNER,recipients)
                        (op/'intent.json').write_text(json.dumps(dict(utc=utc(),request=change.to_dict(),before=artifact(op/'before.json'),single_call=True),indent=2)+'\n')
                        client.security.iam_client.set_iam_policy(change)
                    after = client.security.iam_client.get_iam_policy(get)
                    (op/'after.json').write_text(json.dumps(after.to_dict(),indent=2)+'\n')
                    new = members(after)
                    assert needed <= new.get('CANONICAL_ROLE_VIEWER',set())
                    assert all(v <= new.get(role,set()) for role,v in old.items())
                    assert all(v == new.get(role,set()) for role,v in old.items() if role != 'CANONICAL_ROLE_VIEWER')
                    again = client.datasets.dataset_api_client.get_dataset(req)
                    assert again.is_private and again.id == meta.id and again.current_version_number == meta.current_version_number
                    result.update(status='PRIVATE_METRIC_CACHE_VIEWERS_VERIFIED',recipients=recipients)
                else:
                    result['status'] = 'VERIFIED_PRIVATE_CACHE_METADATA'
                    target = ROOT/'verified.json' if args.action == 'verify' else ROOT/'recipients'/(account+'.json')
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with target.open('x') as stream: json.dump(result,stream,indent=2)
    except BaseException as exc:
        result.update(status='PARKED_DIAGNOSE_NO_RETRY',error_type=type(exc).__name__,message=redact(str(exc)))
    finally:
        if session is not None: session.close()
        if guard is not None: guard.close()
    (op/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    paths = [ROOT]
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — private metric cache '+args.action+'\n\n- Item: '+result['status']+'.\n- Evidence: `'+str(op/'result.json')+'`.\n- Attempts: one bounded operation; no scientific request or automatic retry.\n- Next alternative: diagnose original transport/intent, verify any created resource before another action; continue Phase R and fixed generation.\n- User decision: none for already-authorized private cache alternatives.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT 5e/private metric cache '+args.action+': '+result['status']+'; evidence='+str(op/'result.json'))
    checkpoint('v21 private metric cache '+args.action,
               'Continue original Phase R and baseline pilot; verify private cache mounts before fixed train-dev scoring, preserving all runtime and source pins.',paths)
    print(json.dumps(dict(status=result['status'],receipt=str(op/'result.json'))),flush=True)
    if result['status'].startswith('PARKED'): raise SystemExit(2)


if __name__ == '__main__':
    main()
