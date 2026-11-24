"""Audited, private SC203 group inventory and IAM operations only."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from sc203_group_inventory import bounded_mutex
from remote_v20c import Session, ACCOUNTS
import common

BASE = Path('outputs/v16_20261108T162135Z/v21/sc203-group')
GROUP_RECEIPT = BASE/'read-group-aajayagh-2026-11-11T014908.324545+0000/result.json'
GROUP = 'sc203-sonicmaster'


def put(path, data):
    def safe(value):
        if isinstance(value, dict):
            return {key: ('<REDACTED>' if '/' not in key and any(part in key.lower() for part in
                    ['token','password','secret','credential','authorization']) else safe(item))
                    for key, item in value.items()}
        if isinstance(value, list):
            return [safe(item) for item in value]
        return value
    path.write_text(json.dumps(safe(data), indent=2, sort_keys=True)+'\n')


def metadata(client, kind, ref):
    if kind == 'datasets':
        from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
        req = ApiGetDatasetRequest()
        req.owner_slug, req.dataset_slug = ref.split('/')
        response = client.datasets.dataset_api_client.get_dataset(req)
        item = response
    else:
        from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
        req = ApiGetKernelRequest()
        req.user_name, req.kernel_slug = ref.split('/')
        response = client.kernels.kernels_api_client.get_kernel(req)
        item = response.metadata
    out = dict(kind=kind, ref=item.ref.removeprefix('/code/'), id=item.id,
               private=item.is_private, version=item.current_version_number)
    if kind == 'kernels':
        out['source_sha256'] = hashlib.sha256(response.blob.source.encode()).hexdigest()
    return out


def principal(member):
    if member.get('user'):
        value = member['user']; avatar = value.get('avatar', {})
        return ('user', value.get('userName') or avatar.get('userName') or value.get('id'))
    if member.get('group'):
        value = member['group']; avatar = value.get('avatar', {})
        return ('group', value.get('slug') or avatar.get('slug') or value.get('id'))
    return ('other', json.dumps(member, sort_keys=True))


def bindings(policy):
    return {b['role']: {principal(m) for m in b.get('members', [])}
            for b in policy.get('bindings', [])}


def inventory(client, account, dest):
    from kagglesdk.datasets.types.dataset_api_service import ApiListDatasetsRequest
    from kagglesdk.datasets.types.dataset_enums import DatasetSelectionGroup
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelsRequest
    from kagglesdk.kernels.types.kernels_enums import KernelsListViewType
    resources = []; pages = []
    for kind in ['datasets', 'kernels']:
        seen = set()
        for page in range(1, 201):
            req = ApiListDatasetsRequest() if kind == 'datasets' else ApiListKernelsRequest()
            req.group = DatasetSelectionGroup.DATASET_SELECTION_GROUP_MY if kind == 'datasets' else KernelsListViewType.PROFILE
            # The installed CLI uses numbered pages; do not mix a token cursor with page.
            req.page = page
            if kind == 'kernels':
                req.page_size = 100
                req.language = 'all'; req.kernel_type = 'all'; req.output_type = 'all'
            response = client.datasets.dataset_api_client.list_datasets(req) if kind == 'datasets' else client.kernels.kernels_api_client.list_kernels(req)
            entries = response.datasets if kind == 'datasets' else response.kernels
            rows = []
            for item in entries:
                ref = item.ref.removeprefix('/code/')
                # Record only SC203 resource names, never another project's details.
                if ref.split('/')[0] == account and ref.split('/')[-1].lower().startswith(('sc203', 'sonicmaster')):
                    rows.append(dict(kind=kind, ref=ref, listing_id=item.id or None,
                                     identity_privacy_version_require_get=True))
            page_record = dict(kind=kind, page=page, count=len(entries), resources=rows)
            put(dest/(kind+'-page-'+str(page)+'.json'), page_record)
            pages.append({k: page_record[k] for k in ['kind','page','count']})
            identities = {item.ref.removeprefix('/code/') for item in entries}
            if entries and not identities-seen:
                raise RuntimeError('Numbered inventory page repeated: '+kind+' '+str(page))
            for row in rows:
                if row['ref'] not in seen:
                    resources.append(row)
            seen |= identities
            if not entries or kind == 'kernels' and len(entries) < 100:
                break
        else:
            raise RuntimeError('Inventory page bound exceeded')
    return dict(status='SC203_OWNED_INVENTORY_COMPLETE', resources=resources, pages=pages,
                counts={kind: sum(x['kind']==kind for x in resources) for kind in ['datasets','kernels']})


def operate(client, args, dest, result):
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest, IamPolicy
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    assert args.ref.split('/')[0] in ACCOUNTS
    assert args.ref.split('/')[-1].lower().startswith(('sc203','sonicmaster'))
    before_meta = metadata(client, args.kind, args.ref)
    put(dest/'metadata-before.json', before_meta)
    assert before_meta['ref'] == args.ref and before_meta['private']
    if args.mode == 'verify':
        return dict(status='RECIPIENT_PRIVATE_METADATA_VERIFIED', resource=before_meta)
    assert args.ref.split('/')[0] == args.account
    rid = KaggleResourceId()
    rid.type = getattr(KaggleResourceType, 'KAGGLE_RESOURCE_TYPE_'+args.kind.upper())
    rid.id = before_meta['id']
    req = GetIamPolicyRequest(); req.resource_id = rid
    before = client.security.iam_client.get_iam_policy(req).to_dict()
    put(dest/'policy-before.json', before)
    assert principal(before['owner']) == ('user', args.account)
    role = 'CANONICAL_ROLE_EDITOR' if args.kind == 'kernels' else 'CANONICAL_ROLE_VIEWER'
    old = bindings(before)
    target = ('group', GROUP)
    if target not in old.get(role, set()):
        binding = copy.deepcopy(next((b for b in before.get('bindings', []) if b['role'] == role),
                                     dict(role=role, members=[])))
        binding.setdefault('members', []).append({'group': {'slug': GROUP}})
        change = SetIamPolicyRequest(); change.resource_id = rid
        change.policy = IamPolicy.from_dict(dict(bindings=[binding]))
        put(dest/'intent.json', dict(utc=utc(), request=change.to_dict(), single_call=True,
                                    expected_metadata=before_meta, group_receipt_sha256=sha(GROUP_RECEIPT)))
        result['permission_writes'] = 1
        response = client.security.iam_client.set_iam_policy(change)
        put(dest/'setter-response.json', response.to_dict())
    after = client.security.iam_client.get_iam_policy(req).to_dict()
    put(dest/'policy-after.json', after)
    new = bindings(after)
    assert target in new.get(role, set()), 'Group role missing after readback'
    for old_role, members in old.items():
        assert members <= new.get(old_role, set()), 'Existing binding lost'
        if old_role != role:
            assert members == new.get(old_role, set()), 'Unrelated role changed'
    assert principal(after['owner']) == principal(before['owner'])
    after_meta = metadata(client, args.kind, args.ref)
    put(dest/'metadata-after.json', after_meta)
    assert after_meta == before_meta, 'Resource identity, privacy, version or source changed'
    return dict(status='SC203_GROUP_IAM_VERIFIED', resource=after_meta, role=role,
                group=GROUP, group_principals=[m['group'] for b in after['bindings']
                    for m in b.get('members', []) if m.get('group') and principal(m)==target])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['inventory','share','verify'])
    parser.add_argument('account', choices=ACCOUNTS)
    parser.add_argument('--kind', choices=['datasets','kernels'])
    parser.add_argument('--ref')
    args = parser.parse_args()
    docs = reenter()
    group = read(GROUP_RECEIPT)
    assert group['status'] == 'GROUP_MEMBERSHIP_READ' and group['group_slug'] == GROUP
    assert args.mode == 'inventory' or args.ref and args.kind
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    dest = BASE/('v2-'+args.mode+'-'+args.account+'-'+utc().replace(':',''))
    dest.mkdir(parents=True, exist_ok=False)
    progress('PRE-STEP group/'+args.mode+': authority=AUTHORIZATION.md additional-accounts/group amendment and user exact group URL; duplicate check=existing owner inventory/IAM before change; account='+args.account+', GPU=0; target='+str(args.ref or GROUP)+'. No notebook submission or metric call.')
    result = dict(utc=utc(), documents=docs, mode=args.mode, account=args.account,
                  group=GROUP, permission_writes=0, new_jobs=0, metric_calls=0)
    session = guard = None
    try:
        allowed = {'ListDatasets','ListKernels'} if args.mode=='inventory' else {'GetKernel','GetDataset','GetIamPolicy'}
        if args.mode == 'share':
            allowed.add('SetIamPolicy')
            guard = bounded_mutex('remote-read-'+args.account)
        session = Session(args.account, dest/'transport', allowed, read_only_account_lock=args.mode!='share')
        session.operation = 'sc203_group_'+args.mode
        with session.api.build_kaggle_client() as client:
            data = inventory(client, args.account, dest) if args.mode=='inventory' else operate(client,args,dest,result)
            result.update(data)
    except BaseException as exc:
        result.update(status='PARKED_GROUP_OPERATION', error_type=type(exc).__name__,
                      http_status=getattr(exc,'status',None), message=common.redact(str(exc)))
    finally:
        if session:
            session.close()
        if guard:
            guard.close()
    put(dest/'result.json', result)
    shutil.copyfile(__file__, dest/Path(__file__).name)
    paths = [dest]
    if result['status'] == 'PARKED_GROUP_OPERATION':
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — SC203 group operation parked\n\n- Item: '+args.mode+' '+str(args.ref or args.account)+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one audited operation; no automatic remote retry.\n- Next alternative: inspect endpoint capability or current policy; continue independent SC203 work.\n- User decision: none until the diagnosed platform limitation is established.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT group/'+args.mode+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 group '+args.mode+' '+args.account,
        'Finish private SC203 group IAM coverage and recipient readback; retain original Phase R jobs and scientific gates.', paths)
    summary = {k:result[k] for k in ['status','account','counts','resource','error_type','http_status','message','permission_writes'] if k in result}
    print(json.dumps(dict(receipt=str(dest/'result.json'), **summary)), flush=True)


if __name__ == '__main__':
    main()
