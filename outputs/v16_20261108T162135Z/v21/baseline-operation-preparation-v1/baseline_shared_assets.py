"""Grant/verify exact existing private model assets for four fixed-baseline jobs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from remote_v20c import Session, ACCOUNTS
from common import artifact, mutex, redact
from inspect_sharing import viewer_plan
from grant_private_inputs import members


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(8*1024*1024),b''):
            h.update(block)
    return h.hexdigest()


def main():
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['grant','verify'])
    parser.add_argument('--account',choices=ACCOUNTS)
    args = parser.parse_args()
    reentry = reenter()
    root = Path('outputs/v16_20261108T162135Z/v21')
    plan_path = root/'baseline-generation-parts-v2/distribution.json'
    assert subprocess.check_output(['git','show','HEAD:'+str(plan_path)]) == plan_path.read_bytes()
    plan = read(plan_path)
    datasets = {j['dataset'] for j in plan['jobs']}
    assert len(datasets) == 1
    dataset, = datasets
    owner = dataset.split('/')[0]
    account = owner if args.action == 'grant' else args.account
    assert owner == 'lquangnhtt' and account in ACCOUNTS
    if args.action == 'grant':
        job = plan['jobs'][0]
    else:
        job, = [j for j in plan['jobs'] if j['account'] == account]
    spec = read(Path(job['folder'])/'spec.json')
    inputs = read(Path(job['folder'])/'inputs.json')
    assert sha(Path(job['folder'])/'spec.json') == job['spec_sha256']
    expected = {p['role']+'__'+p['path'].replace('/','__'):dict(bytes=p['bytes'],sha256=p['sha256']) for p in inputs['assets']['files']}
    old_pin = job['dataset_evidence']
    assert sha(old_pin['path']) == old_pin['sha256']
    original = read(old_pin['path'])
    assert original['status'] == 'verified_private' and original['dataset'] == dataset and original['account'] == owner
    assert all(original['files'].get(name) == pin for name,pin in expected.items())
    expected = original['files']
    progress('PRE-STEP 5e/private baseline model '+args.action+': authority=AUTHORIZATION.md six-account private access and fix-3 baseline queue; duplicate check=committed unique source plan, existing pinned dataset only; account='+account+', quota=read-only/zero GPU. Preserve visibility, dataset version and all existing IAM bindings; no model/data download or kernel submission.')
    dest = root/'operations'/('baseline-model-'+args.action+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    result = dict(utc=utc(),action=args.action,account=account,dataset=dataset,
        plan=artifact(plan_path),reentry_documents=reentry,new_jobs=0,gpu_hours=0,downloads=0,permission_writes=0)
    session = guard = None
    paths = [dest]
    try:
        local_root = Path('../sonicmaster-kaggle/.qa/kaggle-inputs/assets')
        for name,pin in expected.items():
            assert (local_root/name).stat().st_size == pin['bytes']
            assert digest(local_root/name) == pin['sha256']
        if args.action == 'grant':
            guard = mutex('remote-read-'+account)
        session = Session(account,dest/'transport',
            {'GetDataset','ListDatasetFiles','GetIamPolicy','SetIamPolicy'} if args.action == 'grant' else {'GetDataset','ListDatasetFiles'},
            read_only_account_lock=args.action == 'verify')
        session.operation = 'v21_existing_private_baseline_models_'+args.action
        with session.api.build_kaggle_client() as client:
            request = ApiGetDatasetRequest()
            request.owner_slug,request.dataset_slug = dataset.split('/')
            meta = client.datasets.dataset_api_client.get_dataset(request)
            assert meta.ref == dataset and meta.is_private
            listing = session.api.dataset_list_files(dataset,page_size=100)
            assert not listing.next_page_token
            sizes = {f.name:f.total_bytes for f in listing.dataset_files}
            assert sizes == {name:p['bytes'] for name,p in expected.items()}, 'Pinned full-dataset file inventory mismatch'
            result.update(dataset_id=meta.id,dataset_version=meta.current_version_number,private=True,
                file_pins=expected,local_hashes_verified=True,remote_names_sizes=sizes,
                mounted_byte_verification='Required again before model load by fixed immutable worker')
            if args.action == 'grant':
                resource = KaggleResourceId()
                resource.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS
                resource.id = meta.id
                req = GetIamPolicyRequest(); req.resource_id = resource
                before = client.security.iam_client.get_iam_policy(req)
                assert before.owner.user.avatar.user_name == owner
                (dest/'before.json').write_text(json.dumps(before.to_dict(),indent=2)+'\n')
                recipients = sorted({j['account'] for j in plan['jobs']} - {owner})
                assert set(recipients) <= set(ACCOUNTS)
                needed = {('user',r) for r in recipients}
                old = members(before)
                if not needed <= old.get('CANONICAL_ROLE_VIEWER',set()):
                    change = SetIamPolicyRequest(); change.resource_id = resource
                    change.policy = viewer_plan(before,owner,recipients)
                    (dest/'intent.json').write_text(json.dumps(dict(utc=utc(),request=change.to_dict(),before=artifact(dest/'before.json'),single_call=True),indent=2)+'\n')
                    result['permission_writes'] = 1
                    response = client.security.iam_client.set_iam_policy(change)
                    (dest/'setter-response.json').write_text(json.dumps(response.to_dict(),indent=2)+'\n')
                after = client.security.iam_client.get_iam_policy(req)
                (dest/'after.json').write_text(json.dumps(after.to_dict(),indent=2)+'\n')
                new = members(after)
                assert needed <= new.get('CANONICAL_ROLE_VIEWER',set())
                for role,members_before in old.items():
                    assert members_before <= new.get(role,set())
                    if role != 'CANONICAL_ROLE_VIEWER':
                        assert members_before == new.get(role,set())
                again = client.datasets.dataset_api_client.get_dataset(request)
                assert again.is_private and again.id == meta.id and again.current_version_number == meta.current_version_number
                result.update(status='PRIVATE_MODEL_VIEWERS_VERIFIED',recipients=recipients)
            else:
                result['status'] = 'RECIPIENT_PRIVATE_MODEL_MAPPING_VERIFIED'
        if args.action == 'verify':
            mapping = Path(job['asset_mapping'])
            assert not mapping.exists(), 'Use original mapping; never replace its evidence'
            result_path = dest/'result.json'
            result_path.write_text(json.dumps(result,indent=2)+'\n')
            mapping.parent.mkdir(parents=True,exist_ok=True)
            mapping.write_text(json.dumps(dict(account=account,status='verified_private',dataset_sources=[dataset],
                receipts=[artifact(result_path)],file_pins=expected,dataset_version=result['dataset_version'],
                plan_sha256=sha(plan_path),spec_sha256=sha(Path(job['folder'])/'spec.json')),indent=2)+'\n')
            paths.append(mapping)
    except BaseException as exc:
        result.update(status='PARKED_DIAGNOSE_NO_RETRY',error_type=type(exc).__name__,message=redact(str(exc)),http_status=getattr(exc,'status',None))
    finally:
        if session: session.close()
        if guard: guard.close()
    result_path = dest/'result.json'
    if not result_path.exists():
        result_path.write_text(json.dumps(result,indent=2)+'\n')
    else:
        assert read(result_path) == result
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — private baseline model '+args.action+' / '+account+'\n\n'
                '- Item: private model mapping is not verified.\n- Evidence: `'+str(result_path)+'`.\n'
                '- Attempts: one bounded owner/recipient operation; no kernel or download.\n'
                '- Next alternative: diagnose the retained error; retry later after account-lock release or use a verified allowed account without duplicating source ownership.\n'
                '- User decision: none for authorized private access; public resources remain forbidden.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT 5e/private baseline model '+args.action+' '+account+': '+result['status']+'; evidence='+str(result_path))
    checkpoint('v21 verify private baseline models '+args.action+' '+account,
        'Continue original Phase R monitoring; finish the original collector, verify pilot inputs/assets/quota, then run one baseline pilot before the disjoint generation parts.',paths)
    print(json.dumps(dict(status=result['status'],account=account,receipt=str(result_path))),flush=True)
    if result['status'].startswith('PARKED'): raise SystemExit(2)


if __name__ == '__main__':
    main()
