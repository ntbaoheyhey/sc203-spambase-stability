"""Verified SC203 compute accounts and private, version-preserving input grants."""
from collections import Counter
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2]/'v25'), str(Path(__file__).resolve().parents[2]/'v24')]
from guards import c4_guard, stop_guard
from kaggle_access import ALLOWED, authenticate, quota
from dispatch_io import read_json, write_json

ROOT = Path(__file__).resolve().parents[3]
C1_ROOT = Path.home()/'Documents/ChatGPT/sc203/.worktrees/research-v5-panel'
POOL = C1_ROOT/'outputs/account-onboarding/20261119/pool.json'
ACTIVE = {'QUEUED','RUNNING','SUBMITTED','SUBMITTING','CANCEL_REQUESTED'}
LANES = Path.home()/'Documents/ChatGPT/sc203-lanes'
LEASES = LANES/'ACCOUNT_LEASES.json'

def lease_record():
    record = c4_guard()
    accounts = [a for values in record['leases'].values() for a in values]
    assert len(accounts) == len(set(accounts)) and set(accounts) <= ALLOWED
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

def ext_output_audience(recipients, kernels, datasets=()):
    lease = c4_guard()
    if datasets or not kernels or not recipients or not set(recipients) <= set(lease["leases"]["C3"]):
        raise ValueError("Released comparator audio requires a current C3 viewer")
    for ref in kernels:
        owner, slug = ref.split("/")
        c4_guard(owner, ref)
        if not re.fullmatch(r"sc203-c4-v35-(?:ext-blend-s00[1-8]|val-blend-v[0-9]{3})-[0-9a-f]{12}-r[1-9][0-9]*", slug):
            raise ValueError("Expected a C4-owned production blend shard")
        if "-val-blend-" in slug:
            from sonic_val_roster_v35 import registered_batches
            batch = slug.split("-val-blend-")[1].split("-")[0]
            if batch not in registered_batches():
                raise ValueError("Unregistered VAL output batch")


def grant_inputs(recipients, kernels=(), datasets=(), *, output_release=False):
    """Add only private viewer grants requested by the account-expansion user."""
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest, IamPolicy
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    stop_guard(ROOT)
    recipients=set(recipients)
    assert recipients <= ALLOWED
    if output_release:
        ext_output_audience(recipients, kernels, datasets)
    else:
        assert recipients <= set(c4_guard()['leases']['C4'])
    directory=ROOT/'outputs/lanes/c4/input_access'
    directory.mkdir(parents=True,exist_ok=True)
    receipts=[]
    for kind, refs in [('dataset',datasets),('kernel',kernels)]:
        for ref in dict.fromkeys(refs):
            owner=ref.split('/')[0]
            assert owner in ALLOWED and ('sc203' in ref or '/sonicmaster' in ref)
            key=hashlib.sha256((kind+':'+ref).encode()).hexdigest()[:20]
            shared_lock=C1_ROOT/'outputs/account-onboarding/20261119/access'/(key+'.lock')
            if output_release:
                shared_lock = ROOT / '.qa/c4/ext-blend-output-sharing.lock'
                shared_lock.parent.mkdir(parents=True, exist_ok=True)
                shared_lock.touch(exist_ok=True)
            elif not shared_lock.is_file():
                raise RuntimeError('Shared grant lock absent; request C1 grant, no unsafe cross-lane lock')
            with shared_lock.open('r') as lock:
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
                        roles = [b for b in bindings if b["role"] != "CANONICAL_ROLE_VIEWER"] if output_release else []
                        change.policy=IamPolicy.from_dict(dict(bindings=[*roles,viewer]))
                        # Persist intent; never repeat an ambiguous write without readback.
                        if output_release:
                            ext_output_audience(recipients, [ref])
                        else:
                            write_json(directory/(key+'-intent.json'),record)
                            assert recipients <= set(c4_guard()['leases']['C4'])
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
                if not output_release:
                    write_json(directory/(key+'.json'),record)
                receipts.append(record)
    return receipts

def ready_accounts(*, lane='C4'):
    if not POOL.exists():return []
    leased = set(lease_record()['leases'][lane]) if lane else ALLOWED
    return [a for a,r in read_json(POOL).get('accounts',{}).items()
        if a in ALLOWED & leased and r.get('status')=='READY' and r.get('bootstrap_pass')]

def ensure_inputs(account, kernels=(), datasets=()):
    """Verify recipient mounts; grant missing private inputs before reuse."""
    from requests.exceptions import HTTPError
    c4_guard(account)
    if not kernels and not datasets:
        return []
    bootstrap=ROOT/'outputs/lanes/c4/provenance'/(account+'_bootstrap_verified.json')
    assert account in ready_accounts(lane=None) or (bootstrap.is_file() and read_json(bootstrap).get('all_pass')), 'Account needs verified bootstrap'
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

