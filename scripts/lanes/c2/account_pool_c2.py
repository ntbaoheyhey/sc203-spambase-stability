"""Verified SC203 compute accounts and private, version-preserving input grants."""
from collections import Counter
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'v24'))
from kaggle_access import ALLOWED, authenticate, quota
from dispatch_io_c2 import read_json, write_json

ROOT = Path(__file__).resolve().parents[3]
POOL = ROOT/'outputs/account-onboarding/20261119/pool.json'
ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
LANES = Path.home()/'Documents/ChatGPT/sc203-lanes'
LEASES = LANES/'ACCOUNT_LEASES.json'
IAM_LOCKS = Path.home()/'Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/account-onboarding/20261119/access'


def iam_lock_path(kind, ref):
    """C1 owns canonical locks; C2 opens existing inodes read-only."""
    key = hashlib.sha256((kind+':'+ref).encode()).hexdigest()[:20]
    path = IAM_LOCKS/(key+'.lock')
    assert path.is_file() and not path.is_symlink(), 'Missing canonical IAM lock; request creation from C1'
    return path

def lease_record():
    record = read_json(LEASES)
    assert record['authority'] == 'C1' and record['version'] >= 1
    assert {'C1', 'C2', 'C3'} <= set(record['leases'])
    accounts = [a for assigned in record['leases'].values() for a in assigned]
    assert len(accounts) == len(set(accounts)) and set(accounts) <= ALLOWED
    return record

def c2_guard(account=None, kernel_ref=None):
    assert not any(p.is_file() for p in [ROOT/'STOP',
        LANES/'STOP_ALL', LANES/'STOP_C2']), 'Active C2 STOP'
    record = lease_record()
    if account is not None:
        assert account in record['leases']['C2'], 'Account is not leased to C2'
        if kernel_ref is not None:
            assert kernel_ref.startswith(account+'/sc203-c2-'), 'C2 kernel prefix required'
    return record

def metadata(api, kind, ref):
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    with api.build_kaggle_client() as client:
        if kind == 'dataset':
            req=ApiGetDatasetRequest(); req.owner_slug,req.dataset_slug=ref.split('/')
            result=client.datasets.dataset_api_client.get_dataset(req)
            return dict(ref=ref,id=result.id,private=result.is_private,
                version=result.current_version_number)
        req=ApiGetKernelRequest();req.user_name,req.kernel_slug=ref.split('/')
        result=client.kernels.kernels_api_client.get_kernel(req)
        return dict(ref=ref,id=result.metadata.id,private=result.metadata.is_private,
            version=result.metadata.current_version_number,
            source_sha256=hashlib.sha256(result.blob.source.encode()).hexdigest())

def member_keys(policy):
    data=policy.to_dict()
    return {b['role']:{json.dumps(m,sort_keys=True) for m in b.get('members',[])}
        for b in data.get('bindings',[])}

def grant_inputs(recipients, kernels=(), datasets=()):
    """Add only private viewer grants requested by the account-expansion user."""
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest, IamPolicy
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    c2_guard()
    recipients=set(recipients)
    assert recipients <= set(c2_guard()['leases']['C2'])
    directory=ROOT/'outputs/lanes/c2/access'
    directory.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for kind, refs in [('dataset',datasets),('kernel',kernels)]:
        for ref in dict.fromkeys(refs):
            owner=ref.split('/')[0]
            assert owner in ALLOWED and ('sc203' in ref or '/sonicmaster' in ref)
            key=hashlib.sha256((kind+':'+ref).encode()).hexdigest()[:20]
            with iam_lock_path(kind, ref).open('r') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                api=authenticate(owner)
                before_meta=metadata(api,kind,ref)
                assert before_meta['private'], 'Expected existing private SC203 input'
                rid=KaggleResourceId();rid.id=before_meta['id']
                rid.type=getattr(KaggleResourceType,'KAGGLE_RESOURCE_TYPE_'+('DATASETS' if kind=='dataset' else 'KERNELS'))
                get=GetIamPolicyRequest();get.resource_id=rid
                with api.build_kaggle_client() as client:
                    before=client.security.iam_client.get_iam_policy(get)
                    assert before.owner.user.avatar.user_name==owner
                    bindings=before.to_dict().get('bindings',[])
                    viewer=next((b for b in bindings if b['role']=='CANONICAL_ROLE_VIEWER'),
                        dict(role='CANONICAL_ROLE_VIEWER',members=[]))
                    names={m.get('user',{}).get('userName') or m.get('user',{}).get('avatar',{}).get('userName')
                        for m in viewer.get('members',[])}
                    missing=recipients-{owner}-names
                    record=dict(utc=datetime.now(timezone.utc).isoformat(),kind=kind,ref=ref,
                        recipients=sorted(recipients),before=before_meta,permission_write=bool(missing))
                    if missing:
                        viewer.setdefault('members',[]).extend({'user':{'userName':a}} for a in sorted(missing))
                        change=SetIamPolicyRequest();change.resource_id=rid
                        change.policy=IamPolicy.from_dict(dict(bindings=[viewer]))
                        # Persist intent; never repeat an ambiguous write without readback.
                        write_json(directory/(key+'-intent.json'),record)
                        assert recipients <= set(c2_guard()['leases']['C2'])
                        client.security.iam_client.set_iam_policy(change)
                    after=client.security.iam_client.get_iam_policy(get)
                old_keys,new_keys=member_keys(before),member_keys(after)
                assert all(members <= new_keys.get(role,set()) for role,members in old_keys.items())
                assert after.owner.user.id==before.owner.user.id
                after_meta=metadata(api,kind,ref);assert after_meta==before_meta
                names={m.get('user',{}).get('userName') or m.get('user',{}).get('avatar',{}).get('userName')
                    for b in after.to_dict().get('bindings',[]) if b['role']=='CANONICAL_ROLE_VIEWER'
                    for m in b.get('members',[])}
                assert recipients-{owner} <= names
                record.update(status='PRIVATE_VIEWERS_VERIFIED',after=after_meta)
                write_json(directory/(key+'.json'),record)
                receipts.append(record)
    return receipts

def ready_accounts(*, lane='C2'):
    leased = set(lease_record()['leases']['C2'])
    inherited = read_json(POOL).get('accounts', {}) if POOL.exists() else {}
    local_path = ROOT/'outputs/lanes/c2/account_readiness.json'
    local = read_json(local_path).get('accounts', {}) if local_path.exists() else {}
    return [account for account, row in {**inherited, **local}.items()
        if account in ALLOWED & leased and row.get('status') == 'READY'
        and row.get('bootstrap_pass')]


def ensure_inputs(account, kernels=(), datasets=(), bootstrap=False):
    """Verify recipient mounts; grant missing private inputs before reuse."""
    from requests.exceptions import HTTPError
    # Readiness is shared by all lanes; owner selection defaults to C1 above.
    c2_guard(account)
    assert account in ready_accounts(lane='C2') or bootstrap, 'Bootstrap required before scientific input use'
    if bootstrap:
        authenticate(account)  # Identity is verified by the credential helper, never logged.
    receipts=[]
    for kind,refs in [('dataset',datasets),('kernel',kernels)]:
        for ref in dict.fromkeys(refs):
            assert ref.split('/')[0] in ALLOWED
            assert 'sc203' in ref or '/sonicmaster' in ref
            try:
                observed=metadata(authenticate(account),kind,ref)
            except HTTPError as error:
                if error.response.status_code not in [403,404]:raise
                grant_inputs([account],**{kind+'s':[ref]})
                observed=metadata(authenticate(account),kind,ref)
            assert observed['private']
            receipts.append(dict(kind=kind,recipient=account,**observed))
    return receipts

def choose_account(gpu=False, fallback='hngnguynqucc'):
    """Only select verified capacity for a new package; never migrate a live job."""
    c2_guard(fallback)
    accounts=ready_accounts()
    if not accounts:raise RuntimeError('No READY account leased to C2')
    counts=Counter()
    for path in (ROOT/'outputs/lanes/c2/jobs').glob('*/manifest.json'):
        row=read_json(path)
        if row.get('status') in ACTIVE|{'PREPARED'}:
            meta=read_json(path.with_name('kernel-metadata.json'))
            if bool(meta['enable_gpu'])==gpu:counts[row['account']]+=1
    inherited=read_json(POOL).get('accounts',{}) if POOL.exists() else {}
    # A locally bootstrapped account need not exist in C1's historical pool.
    # Historical quota only breaks ties; live quota is still mandatory below.
    ranked=sorted(accounts,key=lambda a:(counts[a],
        -inherited.get(a,{}).get('gpu_quota',{}).get('available_hours',0) if gpu else 0,a))
    for account in ranked:
        if counts[account]>=(2 if gpu else 5):continue
        if gpu and quota(authenticate(account))['available_hours']<=0:continue
        return account
    raise RuntimeError('No available READY account leased to C2')

if __name__=='__main__':
    print(json.dumps(dict(ready_accounts=ready_accounts(),pool=str(POOL)),indent=2))
