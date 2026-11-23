"""Grant a project viewer for an owned C2 result without changing its visibility."""
import argparse
import fcntl
from pathlib import Path

from account_pool_c2 import c2_guard, iam_lock_path, metadata
from dispatch_io_c2 import read_json
from kaggle_access import authenticate

ROOT=Path(__file__).resolve().parents[3]


def user_names(binding):
    return {m.get('user',{}).get('userName') or m.get('user',{}).get('avatar',{}).get('userName')
            for m in binding.get('members',[])}


def share(job, viewer):
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest, IamPolicy
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    if Path(job).name != job or not job.startswith('c2-'):
        raise ValueError('Expected an owned C2 job')
    manifest=read_json(ROOT/'outputs/lanes/c2/jobs'/job/'manifest.json')
    owner, ref=manifest['account'],manifest['kernel_ref']
    lease=c2_guard(owner,ref)['leases']
    from package_pr5_timing import ISSUED_PACKAGES
    is_pr5 = (ref in ISSUED_PACKAGES and manifest.get('pr5_timing_request') == 'C1-190'
              and manifest['data_scope'] == 'VAL_SELECTOR' and viewer in ('vanthinhh', 'cementtttt'))
    is_render = manifest['data_scope'] == 'DEV_FIT' or (
        manifest['data_scope'] == 'EXT' and manifest.get('ext_request') == 'SC203-20261122-C2'
        and manifest.get('result_path') == 'hc1/result.json') or (
        manifest['data_scope'] == 'VAL_SELECTOR' and manifest.get('selector_request') == 'SC203-20261122-FILEONLY-R1-C2'
        and manifest.get('result_path') == 'selector/result.json') or (
        manifest['data_scope'] == 'VAL_PRIMARY' and manifest.get('primary_request') == 'C1-171'
        and manifest.get('result_path') == 'hc1_val/result.json')
    if viewer not in lease['C2'] and not ((is_render or is_pr5) and viewer in lease['C3']):
        raise ValueError('Only authorized development, C1-163 or registered VAL render outputs can be granted to C3')
    with iam_lock_path('kernel',ref).open('r') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        api=authenticate(owner)
        resource=metadata(api,'kernel',ref)
        if not resource['private']:
            raise ValueError('Expected a private notebook')
        rid=KaggleResourceId()
        rid.id=resource['id']
        rid.type=KaggleResourceType.KAGGLE_RESOURCE_TYPE_KERNELS
        get=GetIamPolicyRequest()
        get.resource_id=rid
        with api.build_kaggle_client() as client:
            iam=client.security.iam_client
            policy=iam.get_iam_policy(get)
            if policy.owner.user.avatar.user_name != owner:
                raise ValueError('Only the resource owner can release this result')
            bindings=policy.to_dict().get('bindings',[])
            if any(viewer in user_names(b) for b in bindings if b['role'] in ('CANONICAL_ROLE_VIEWER','CANONICAL_ROLE_EDITOR')):
                return
            binding=next((b for b in bindings if b['role']=='CANONICAL_ROLE_VIEWER'),
                         dict(role='CANONICAL_ROLE_VIEWER',members=[]))
            previous=user_names(binding)
            binding.setdefault('members',[]).append({'user':{'userName':viewer}})
            change=SetIamPolicyRequest()
            change.resource_id=rid
            # The SDK replaces the members of listed roles only. Preserve every prior viewer.
            change.policy=IamPolicy.from_dict({'bindings':[binding]})
            current=c2_guard(owner,ref)['leases']
            if viewer not in current['C2'] and not ((is_render or is_pr5) and viewer in current['C3']):
                raise ValueError('Recipient lease changed')
            iam.set_iam_policy(change)
            updated=iam.get_iam_policy(get)
            members=next(b for b in updated.to_dict()['bindings'] if b['role']=='CANONICAL_ROLE_VIEWER')
            if not previous.union({viewer}).issubset(user_names(members)):
                raise RuntimeError('Viewer update could not be confirmed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job')
    parser.add_argument('viewer')
    args=parser.parse_args()
    share(args.job,args.viewer)
    print(args.job,'readable by',args.viewer)
