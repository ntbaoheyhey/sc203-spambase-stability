"""Verified SC203 compute accounts and private, version-preserving input grants."""
from collections import Counter
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import re
from pathlib import Path
import sys


from kaggle_access import ALLOWED, authenticate, quota
from dispatch_io import read_json, write_json

ROOT = Path(__file__).resolve().parents[3]
POOL = ROOT/'outputs/account-onboarding/20261119/pool.json'
ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
LANES = Path.home()/'Documents/ChatGPT/sc203-lanes'
LEASES = LANES/'ACCOUNT_LEASES.json'

def lease_record():
    record = read_json(LEASES)
    assert record['authority'] == 'C1' and record['version'] >= 1
    accounts = [a for lane in record['leases'] for a in record['leases'][lane]]
    assert len(accounts) == len(set(accounts)) and set(accounts) <= ALLOWED
    return record

def c3_guard(account=None, kernel_ref=None):
    from guard_c3 import guard
    return guard(account=account, kernel_ref=kernel_ref)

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

WHEELS_REF = 'lquangnhtt/sc203-v25-analysis-wheels'
C1_203_STAGE = 'cementtttt/sc203-c3-v34-val-selector-stage24-r1'
C1_203_READER = 'hngnguynqucc'


def ext_shared_output(kind, ref):
    slug = ref.partition('/')[2]
    return kind == 'kernel' and bool(re.fullmatch(r'sc203-c3-v34-ext-shared-s00[1-8](?:-s00[1-8])?-r[1-9][0-9]*', slug))


def selector_shared_output(kind, ref):
    slug = ref.partition('/')[2]
    return kind == 'kernel' and bool(re.fullmatch(r'sc203-c3-v34-val-selector-pr5-24-r[1-9][0-9]*', slug))


def selector_stage_output(kind, ref):
    return kind == 'kernel' and bool(re.fullmatch(r'sc203-c3-v34-val-selector-stage24-r[1-9][0-9]*', ref.partition('/')[2]))


def val_eval_shared_output(kind, ref):
    shard = r'e(?:00[1-9]|01[0-2])'
    return kind == 'kernel' and bool(re.fullmatch(rf'sc203-c3-v34-val-eval-pr5-{shard}(?:-{shard})?-r[1-9][0-9]*',ref.partition('/')[2]))


def validate_output_audience(record, kind, ref, recipients):
    """Only current C2/C4 viewers may receive a C3 v33 output release."""
    assert record['version'] >= 3 and record['authority'] == 'C1'
    assert kind in {'kernel', 'dataset'}
    owner, slug = ref.split('/')
    assert owner in record['leases']['C3'], 'Output owner is not leased to C3'
    # C1-124 extends the C1-087 wheels grant for the no-prompt ablation.
    legacy_readers = {
        ('kernel', 'lquangnhtt/sc203-v25-t6-vocals-train198-r1'): {'sirvesta128'},
        ('dataset', WHEELS_REF): {'sirvesta128', 'doanemily'},
    }
    if selector_shared_output(kind, ref) or selector_stage_output(kind, ref) or val_eval_shared_output(kind, ref):
        viewers = {'doanemily', 'hoangan269'}
        if ref == C1_203_STAGE and record['version'] >= 4 and C1_203_READER in record['leases']['C2']:
            viewers.add(C1_203_READER)
        assert set(recipients) <= viewers
    elif (kind, ref) in legacy_readers:
        assert set(recipients) <= legacy_readers[kind,ref] & set(record['leases']['C2'])
        if 'doanemily' in recipients:
            assert record['version'] >= 4
    else:
        assert slug.startswith('sc203-c3-v33-') or ext_shared_output(kind, ref), 'Not an authorized C3 output'
    audience = set(record['leases']['C2']) | set(record['leases']['C4'])
    assert recipients and set(recipients) <= audience, 'Output viewers must be current C2/C4 accounts'


def grant_inputs(recipients, kernels=(), datasets=(), *, output_release=False):
    """Add only private viewer grants requested by the account-expansion user."""
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest, IamPolicy
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    c3_guard()
    recipients=set(recipients)
    lease = c3_guard()
    if not output_release:
        assert recipients <= set(lease['leases']['C3'])
    directory=ROOT/'outputs/lanes/c3/access'
    directory.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for kind, refs in [('dataset',datasets),('kernel',kernels)]:
        for ref in dict.fromkeys(refs):
            if output_release:
                validate_output_audience(lease, kind, ref, recipients)
            owner=ref.split('/')[0]
            assert owner in ALLOWED and ('sc203' in ref or '/sonicmaster' in ref)
            key=hashlib.sha256((kind+':'+ref).encode()).hexdigest()[:20]
            shared=Path.home()/'Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/account-onboarding/20261119/access'/(key+'.lock')
            internal_v34 = (not output_release and kind == 'kernel'
                            and owner in lease['leases']['C3']
                            and ref.startswith(owner + '/sc203-c3-v34-'))
            shared_release = output_release and (ext_shared_output(kind, ref) or selector_shared_output(kind, ref)
                                                 or selector_stage_output(kind, ref) or val_eval_shared_output(kind, ref))
            wheels_release_v34 = output_release and kind=='dataset' and ref==WHEELS_REF and 'doanemily' in recipients
            save_legacy_record = not (internal_v34 or wheels_release_v34 or shared_release)
            if internal_v34 or shared_release:
                # C3 owns these new outputs and serializes sharing within its own worktree.
                shared = ROOT / '.qa/c3/v34-output-sharing.lock'
                shared.parent.mkdir(parents=True, exist_ok=True)
            elif not shared.is_file():
                raise RuntimeError('Missing shared resource lock; request C1 setup before grant')
            with shared.open('a' if internal_v34 or shared_release else 'r') as lock:
                fcntl.flock(lock,fcntl.LOCK_EX)
                api=authenticate(owner)
                before_meta=metadata(api,kind,ref)
                assert before_meta['private'], 'Expected existing private SC203 input'
                if output_release and ref == C1_203_STAGE and C1_203_READER in recipients:
                    assert before_meta['version'] == 1, 'C1-203 uses the original native selector stage v1'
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
                        change.policy=IamPolicy.from_dict(dict(bindings=[b for b in bindings if b['role']!='CANONICAL_ROLE_VIEWER']+[viewer]))
                        # Persist intent; never repeat an ambiguous write without readback.
                        if save_legacy_record:
                            write_json(directory/(key+'-intent.json'),record)
                        current_lease = c3_guard()
                        assert current_lease == lease, 'Lease changed during permission preparation'
                        if output_release:
                            validate_output_audience(current_lease, kind, ref, recipients)
                        else:
                            for recipient in recipients:c3_guard(recipient)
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
                record.update(status='PRIVATE_VIEWERS_VERIFIED',after=after_meta,
                              output_release=output_release,lease_version=lease['version'])
                if save_legacy_record:
                    write_json(directory/(key+'.json'),record)
                receipts.append(record)
    return receipts


def grant_outputs(recipients, *, kernels=(), datasets=()):
    return grant_inputs(recipients, kernels, datasets, output_release=True)

def ready_accounts(*, lane='C3'):
    assert lane == 'C3'
    leased = set(c3_guard()['leases']['C3'])
    rows = read_json(POOL).get('accounts', {}) if POOL.exists() else {}
    local = ROOT/'outputs/lanes/c3/account_pool.json'
    if local.exists():
        rows.update(read_json(local).get('accounts', {}))
    return [a for a,r in rows.items() if a in leased and r.get('status')=='READY' and r.get('bootstrap_pass')]

def ensure_inputs(account, kernels=(), datasets=(), bootstrap=False):
    """Verify recipient mounts; grant missing private inputs before reuse."""
    from requests.exceptions import HTTPError
    # Readiness is shared by all lanes; owner selection defaults to C1 above.
    c3_guard(account)
    assert bootstrap or account in ready_accounts()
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

def choose_account(gpu=False, fallback='vanthinhh'):
    """Only select verified capacity for a new package; never migrate a live job."""
    c3_guard(fallback)
    accounts=ready_accounts()
    if not accounts:raise RuntimeError('No READY account leased to C3')
    counts=Counter()
    for path in (ROOT/'outputs/lanes/c3/jobs').glob('*/manifest.json'):
        row=read_json(path)
        if row.get('status') in ACTIVE|{'PREPARED'}:
            meta=read_json(path.with_name('kernel-metadata.json'))
            if bool(meta['enable_gpu'])==gpu:counts[row['account']]+=1
    pool=read_json(POOL)['accounts']
    local=ROOT/'outputs/lanes/c3/account_pool.json'
    if local.exists():pool.update(read_json(local).get('accounts',{}))
    ranked=sorted(accounts,key=lambda a:(counts[a],-pool[a]['gpu_quota']['available_hours'],a))
    for account in ranked:
        if counts[account]>=(2 if gpu else 5):continue
        if gpu and quota(authenticate(account))['available_hours']<=0:continue
        return account
    raise RuntimeError('No available READY account leased to C3')

if __name__=='__main__':
    print(json.dumps(dict(ready_accounts=ready_accounts(),pool=str(POOL)),indent=2))
