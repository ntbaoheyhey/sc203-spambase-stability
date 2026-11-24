"""Read exact group membership or private SC203 resource inventory; no grants."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import time

sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint,progress,read,reenter,utc
from remote_v20c import Session,ACCOUNTS
import remote
import common

original_mutex = remote.mutex
def bounded_mutex(kind='cpu-worker'):
    if not kind.startswith('remote-read-'):
        return original_mutex(kind)
    stream = (common.OUT/('.'+kind+'.lock')).open('a')
    started = time.monotonic()
    while True:
        common.stop()
        try:
            fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
            return stream
        except BlockingIOError:
            if time.monotonic()-started >= 45:
                stream.close()
                raise
            time.sleep(.5)
remote.mutex = bounded_mutex

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['group','inventory'])
    parser.add_argument('account',choices=ACCOUNTS)
    parser.add_argument('--group',default='sc203')
    args=parser.parse_args()
    docs=reenter()
    os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
    root=Path('outputs/v16_20261108T162135Z/v21')
    dest=root/'sc203-group'/('read-'+args.mode+'-'+args.account+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    progress('PRE-STEP user steering/SC203 '+args.mode+' read: authority=AUTHORIZATION.md additional-accounts/group amendment; duplicate check=read-only inventory and existing owner identities; account='+args.account+'/GPU=0. No grants, submissions, downloads or visibility changes.')
    result=dict(utc=utc(),account=args.account,mode=args.mode,documents=docs,permission_writes=0,new_jobs=0,metric_calls=0)
    session=None
    try:
        session=Session(args.account,dest/'transport',{'ListUserManagedGroupMemberships'} if args.mode=='group' else {'ListDatasets','ListKernels'},read_only_account_lock=True)
        session.operation='user_authorized_sc203_'+args.mode+'_inventory'
        with session.api.build_kaggle_client() as client:
            if args.mode=='group':
                from kagglesdk.users.types.group_api_service import ApiListUserManagedGroupMembershipsRequest
                members=[]; token=None
                while True:
                    request=ApiListUserManagedGroupMembershipsRequest()
                    request.group_slug=args.group; request.page_size=100
                    if token: request.page_token=token
                    reply=client.users.group_api_client.list_user_managed_group_memberships(request)
                    members.extend(dict(username=x.username,user_id=x.user_id) for x in reply.memberships)
                    token=reply.next_page_token
                    if not token: break
                result.update(status='GROUP_MEMBERSHIP_READ',group_slug=args.group,memberships=members,
                    authenticated_account_is_member=any(x['username']==args.account for x in members),
                    approved_members=sorted({x['username'] for x in members}&set(ACCOUNTS)))
            else:
                from kagglesdk.datasets.types.dataset_api_service import ApiListDatasetsRequest
                from kagglesdk.datasets.types.dataset_enums import DatasetSelectionGroup
                from kagglesdk.kernels.types.kernels_api_service import ApiListKernelsRequest
                from kagglesdk.kernels.types.kernels_enums import KernelsListViewType
                resources=[]; counts={}
                for kind in ['datasets','kernels']:
                    token=None; page=1; seen=set(); examined=0
                    while True:
                        request=ApiListDatasetsRequest() if kind=='datasets' else ApiListKernelsRequest()
                        request.group=DatasetSelectionGroup.DATASET_SELECTION_GROUP_MY if kind=='datasets' else KernelsListViewType.KERNELS_LIST_VIEW_TYPE_YOURS
                        request.page_size=100
                        if token: request.page_token=token
                        else: request.page=page
                        reply=client.datasets.dataset_api_client.list_datasets(request) if kind=='datasets' else client.kernels.kernels_api_client.list_kernels(request)
                        entries=reply.datasets if kind=='datasets' else reply.kernels
                        if not entries: break
                        for item in entries:
                            ref=item.ref.removeprefix('/code/')
                            assert ref not in seen, 'Repeated inventory page'
                            seen.add(ref); examined+=1
                            if ref.split('/')[0]!=args.account: continue
                            slug=ref.split('/')[-1].lower()
                            if not (slug.startswith('sc203') or slug.startswith('sonicmaster')): continue
                            resources.append(dict(kind=kind,ref=ref,id=item.id,private=item.is_private,version=item.current_version_number))
                        token=getattr(reply,'next_page_token',None)
                        if not token and len(entries)<100: break
                        page+=1
                        assert page<=100, 'Inventory pagination bound exceeded'
                    counts[kind]=dict(examined=examined,sc203=sum(r['kind']==kind for r in resources))
                result.update(status='SC203_OWNED_RESOURCE_INVENTORY',resources=resources,counts=counts)
    except BaseException as exc:
        result.update(status='PARKED_READ_DIAGNOSIS',error_type=type(exc).__name__,http_status=getattr(exc,'status',None),message=common.redact(str(exc)))
    finally:
        if session: session.close()
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    progress('RESULT user steering/SC203 '+args.mode+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 SC203 '+args.mode+' inventory '+args.account,
        'Resolve exact SC203 group identity, preserve private owners/versions and provision group access with readback; keep Phase R original jobs monitored.',[dest])
    print(json.dumps({key:result[key] for key in ['status','account','group_slug','memberships','approved_members','counts','error_type','http_status','message'] if key in result}|dict(receipt=str(dest/'result.json'))),flush=True)

if __name__=='__main__': main()
