"""Verify/grant exact private dataset inputs for registered extension owners."""
import argparse
import json
from pathlib import Path
import sys
import subprocess
import shutil
sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16','.qa/v21/scripts']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from remote_v20c import Session, ACCOUNTS
from common import artifact, mutex, redact
from inspect_sharing import viewer_plan
from grant_private_inputs import members
from extension_render_worker import sha as large_sha


def main():
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['verify','grant'])
    p.add_argument('plan', type=Path)
    args = p.parse_args()
    docs = reenter()
    assert subprocess.check_output(['git','show','HEAD:'+str(args.plan)]) == args.plan.read_bytes()
    job, = read(args.plan)['jobs']
    spec = read(Path(job['folder'])/'spec.json')
    inputs = read(Path(job['folder'])/'inputs.json')
    assert spec['account'] == job['account'] in ACCOUNTS
    dataset = job['dataset']; owner = dataset.split('/')[0]
    account = owner if args.action == 'grant' else job['account']
    assert owner == 'lquangnhtt'
    mapping = Path(job['asset_mapping'])
    if args.action == 'verify' and mapping.exists():
        value = read(mapping)
        assert value['plan_sha256'] == sha(args.plan)
        assert all(sha(pin['path']) == pin['sha256'] for pin in value['receipts'])
        print(json.dumps(dict(status='REUSE_VERIFIED_PRIVATE_MAPPING',mapping=str(mapping))))
        return
    progress('PRE-STEP R/extension private dataset '+args.action+': authority=AUTHORIZATION.md private six-account scope and registered extension/fix-3; duplicate check=committed unsubmitted owner plan, existing private datasets, no replaced evidence; account='+account+', GPU=0. No dataset version or visibility change; no download, job or metric.')
    dest = Path('outputs/v16_20261108T162135Z/v21/operations')/('extension-assets-'+args.action+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(__file__,dest/'extension_assets.py')
    result = dict(utc=utc(),action=args.action,account=account,plan=artifact(args.plan),
        reentry_documents=docs,permission_writes=0,new_jobs=0,downloads=0,gpu_hours=0)
    paths = [dest]
    session = guard = None
    try:
        pin = job['dataset_evidence']
        assert sha(pin['path']) == pin['sha256']
        original = read(pin['path'])
        assert original['status'] == 'verified_private' and original['dataset'] == dataset
        expected = original['files']
        for name,pin in expected.items():
            local = Path('../sonicmaster-kaggle/.qa/kaggle-inputs/assets')/name
            assert local.stat().st_size == pin['bytes'] and large_sha(local) == pin['sha256']
        bootstrap = job['required_bootstrap']
        assert sha(bootstrap['path']) == bootstrap['sha256']
        proof = read(bootstrap['path'])
        assert proof['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and proof['target_account'] == job['account']
        assert proof['archive_sha256'] == inputs['offline_bootstrap']['archive_sha256']
        if args.action == 'grant': guard = mutex('remote-read-'+account)
        session = Session(account,dest/'transport',
            {'GetDataset','ListDatasetFiles','GetIamPolicy','SetIamPolicy'} if args.action=='grant' else {'GetDataset','ListDatasetFiles'},
            read_only_account_lock=args.action=='verify')
        session.operation = 'v21_extension_private_dataset_'+args.action
        with session.api.build_kaggle_client() as client:
            listing_receipts = []
            for ref in ([dataset] if args.action=='grant' else spec['datasets']):
                request = ApiGetDatasetRequest(); request.owner_slug,request.dataset_slug=ref.split('/')
                meta = client.datasets.dataset_api_client.get_dataset(request)
                assert meta.ref == ref and meta.is_private
                listing = session.api.dataset_list_files(ref,page_size=100)
                assert not listing.next_page_token
                sizes = {f.name:f.total_bytes for f in listing.dataset_files}
                if ref == dataset:
                    assert sizes == {name:p['bytes'] for name,p in expected.items()}
                else:
                    assert sizes['offline-wheels.bin'] == inputs['offline_bootstrap']['archive_size']
                listing_receipts.append(dict(ref=ref,id=meta.id,version=meta.current_version_number,
                    private=True,names_sizes=sizes))
                if args.action == 'grant':
                    resource=KaggleResourceId(); resource.type=KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS; resource.id=meta.id
                    req=GetIamPolicyRequest(); req.resource_id=resource
                    before=client.security.iam_client.get_iam_policy(req)
                    assert before.owner.user.avatar.user_name == owner
                    (dest/'before.json').write_text(json.dumps(before.to_dict(),indent=2)+'\n')
                    old=members(before); needed={('user',job['account'])}-{('user',owner)}
                    if not needed <= old.get('CANONICAL_ROLE_VIEWER',set()):
                        change=SetIamPolicyRequest(); change.resource_id=resource
                        change.policy=viewer_plan(before,owner,[job['account']])
                        (dest/'intent.json').write_text(json.dumps(change.to_dict(),indent=2)+'\n')
                        result['permission_writes']=1
                        after_write=client.security.iam_client.set_iam_policy(change)
                        (dest/'setter-response.json').write_text(json.dumps(after_write.to_dict(),indent=2)+'\n')
                    after=client.security.iam_client.get_iam_policy(req)
                    (dest/'after.json').write_text(json.dumps(after.to_dict(),indent=2)+'\n')
                    new=members(after)
                    assert needed <= new.get('CANONICAL_ROLE_VIEWER',set())
                    assert all(values <= new.get(role,set()) for role,values in old.items())
                    assert all(values == new.get(role,set()) for role,values in old.items() if role!='CANONICAL_ROLE_VIEWER')
                    again=client.datasets.dataset_api_client.get_dataset(request)
                    assert again.is_private and again.current_version_number==meta.current_version_number
            result.update(status='PRIVATE_MODEL_VIEWERS_VERIFIED' if args.action=='grant' else 'RECIPIENT_PRIVATE_EXTENSION_DATASETS_VERIFIED',
                datasets=listing_receipts,file_pins=expected,local_hashes_verified=True,
                bootstrap=bootstrap,mounted_hash_verification='Mandatory again in committed worker before model loading')
    except BaseException as exc:
        result.update(status='PARKED_DIAGNOSE_NO_JOB',error_type=type(exc).__name__,message=redact(str(exc)),http_status=getattr(exc,'status',None))
    finally:
        if session: session.close()
        if guard: guard.close()
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if result['status']=='RECIPIENT_PRIVATE_EXTENSION_DATASETS_VERIFIED':
        mapping.write_text(json.dumps(dict(account=account,status='verified_private',dataset_sources=spec['datasets'],
            receipts=[artifact(dest/'result.json')],file_pins=expected,
            dataset_versions={r['ref']:r['version'] for r in result['datasets']},
            plan_sha256=sha(args.plan),spec_sha256=sha(Path(job['folder'])/'spec.json')),indent=2)+'\n')
        paths.append(mapping)
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — extension dataset '+args.action+' parked\n\n'
                '- Item: '+result['error_type']+' for '+account+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n'
                '- Attempts: one operation, no job/download or metric.\n'
                '- Next alternative: diagnose exact error; wait for original account collector or use verified independent owner.\n'
                '- User decision: none for approved private six-account access; no public sharing or integrity waiver.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT R/extension dataset '+args.action+' '+account+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 extension private dataset '+args.action+' '+account,
        'Continue independent extension owners; launch only with exact private input/model verification and fresh quota, preserving active original collectors.',paths)
    print(json.dumps(dict(status=result['status'],receipt=str(dest/'result.json'))),flush=True)
    if result['status'].startswith('PARKED'): raise SystemExit(2)


if __name__=='__main__': main()
