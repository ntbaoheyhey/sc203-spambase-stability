"""Grant only approved prepared-job readers on one existing private kernel."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from common import now, put, read, artifact, mutex, redact
from remote_v20c import Session, ACCOUNTS
from inspect_sharing import viewer_plan


def principal_key(member):
    for kind in ('user', 'group', 'organization'):
        if kind in member:
            value = member[kind]
            name = value.get('userName') or value.get('avatar', {}).get('userName')
            return (kind, name or value.get('id') or value.get('slug'))
    return ('name', member.get('name'))


def members(policy):
    return {b['role']: {principal_key(m) for m in b.get('members', [])}
            for b in policy.to_dict().get('bindings', [])}


def main(plan_path, index):
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    plan = read(plan_path)
    refs = sorted({ref for job in plan['jobs'] for ref in job['source_refs']})
    ref = refs[index]
    owner = ref.split('/')[0]
    recipients = sorted({job['account'] for job in plan['jobs'] if ref in job['source_refs']})
    assert owner in ACCOUNTS and set(recipients) <= set(ACCOUNTS)
    assert owner not in recipients
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(plan_path)]) == plan_path.read_bytes()
    base = Path(Path('docs/v16/OUTPUT').read_text().strip())
    matches = [p for p in (base/'v20b').glob('*/submission.json')
               if read(p)['ref'].removeprefix('/code/') == ref]
    assert len(matches) == 1
    submission_path = matches[0]
    saved = read(submission_path)
    source_spec = read(submission_path.with_name('spec.json'))
    assert source_spec['account'] == owner
    assert subprocess.check_output(['git', 'show', 'HEAD:'+source_spec['script']]) == Path(source_spec['script']).read_bytes()
    dest = base/'v21/private-grants'/now().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=now(), ref=ref, owner=owner, recipients=recipients,
                  plan=artifact(plan_path), original_submission=artifact(submission_path),
                  kernel_id=saved['kernel_id'], version=saved['version'],
                  new_jobs=0, metric_calls=0, gpu_hours=0, permission_writes=0)
    session = guard = None
    try:
        guard = mutex('remote-read-'+owner)
        session = Session(owner, dest/'transport', {'GetKernel', 'GetIamPolicy', 'SetIamPolicy'})
        session.operation = 'v21_preserve_private_original_and_add_approved_viewers'
        with session.api.build_kaggle_client() as client:
            kernel_req = ApiGetKernelRequest()
            kernel_req.user_name, kernel_req.kernel_slug = ref.split('/')

            def verify_original():
                k = client.kernels.kernels_api_client.get_kernel(kernel_req)
                assert k.metadata.is_private
                assert k.metadata.current_version_number == saved['version']
                assert hashlib.sha256(k.blob.source.encode()).hexdigest() == source_spec['script_sha256']
                return dict(private=True, version=k.metadata.current_version_number,
                            source_sha256=source_spec['script_sha256'])

            before_kernel = verify_original()
            rid = KaggleResourceId()
            rid.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_KERNELS
            rid.id = saved['kernel_id']
            req = GetIamPolicyRequest()
            req.resource_id = rid
            before = client.security.iam_client.get_iam_policy(req)
            assert before.owner.user.avatar.user_name == owner
            put(dest/'before.json', before.to_dict())
            expected = {('user', r) for r in recipients}
            role = 'CANONICAL_ROLE_VIEWER'
            old = members(before)
            if not expected <= old.get(role, set()):
                change = SetIamPolicyRequest()
                change.resource_id = rid
                change.policy = viewer_plan(before, owner, recipients)
                put(dest/'intent.json', dict(utc=now(), request=change.to_dict(),
                    before=artifact(dest/'before.json'), original_kernel=before_kernel,
                    single_call=True, retry_without_reconciliation=False))
                # A timeout is ambiguous: preserve intent, read back before any recovery.
                result['permission_writes'] = 1
                reply = client.security.iam_client.set_iam_policy(change)
                put(dest/'setter-response.json', reply.to_dict())
            after = client.security.iam_client.get_iam_policy(req)
            put(dest/'after.json', after.to_dict())
            new = members(after)
            assert expected <= new.get(role, set())
            for existing_role, existing in old.items():
                assert existing <= new.get(existing_role, set()), 'Existing member lost'
                if existing_role != role:
                    assert existing == new.get(existing_role, set()), 'Unrelated role changed'
            assert after.owner.user.id == before.owner.user.id
            result.update(status='PRIVATE_VIEWERS_VERIFIED', kernel=verify_original(),
                          before=artifact(dest/'before.json'), after=artifact(dest/'after.json'))
    except BaseException as exc:
        result.update(status='RECONCILE_BEFORE_FURTHER_WRITES', error_type=type(exc).__name__,
                      http_status=getattr(exc, 'status', None), message=redact(str(exc)))
    finally:
        if session:
            session.close()
        if guard:
            guard.close()
        put(dest/'result.json', result)
    print(json.dumps(dict(receipt=str(dest/'result.json'), **result)), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan', type=Path)
    p.add_argument('source_index', type=int)
    a = p.parse_args()
    main(a.plan, a.source_index)
