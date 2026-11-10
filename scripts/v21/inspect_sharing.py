"""Read IAM/metadata and save proposed private grants; never apply or submit."""
import argparse
import copy
import importlib.metadata
import json
from pathlib import Path
import sys

sys.path[:0] = ['scripts/v20', 'scripts/v16']
from remote_v20c import ACCOUNTS, Session
from common import now, put, redact, sha


def viewer_plan(policy, owner, recipients=None):
    """Preserve members of the changed role; omit all other roles unchanged."""
    from kagglesdk.security.types.iam_service import IamPolicy
    proposed = copy.deepcopy(policy.to_dict())
    bindings = proposed.get('bindings', [])
    viewer = next((b for b in bindings if b['role'] == 'CANONICAL_ROLE_VIEWER'),
                  {'role': 'CANONICAL_ROLE_VIEWER', 'members': []})
    members = viewer.setdefault('members', [])
    names = {m.get('user', {}).get('userName') or
             m.get('user', {}).get('avatar', {}).get('userName') for m in members}
    for account in (ACCOUNTS if recipients is None else recipients):
        assert account in ACCOUNTS
        if account != owner and account not in names:
            members.append({'user': {'userName': account}})
    return IamPolicy.from_dict({'bindings': [viewer]})


def main(folder):
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    spec_path, submission_path = folder/'spec.json', folder/'submission.json'
    spec = json.loads(spec_path.read_text())
    submission = json.loads(submission_path.read_text())
    account = spec['account']
    assert account in ACCOUNTS
    assert submission['ref'].removeprefix('/code/') == spec['ref']
    assert spec['ref'].split('/')[0] == account
    dest = Path(Path('docs/v16/OUTPUT').read_text().strip())/'v21/access-research'/now().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=now(), account=account, status='PENDING',
                  sources=[dict(path=str(p), sha256=sha(p)) for p in (spec_path, submission_path)],
                  sdk_version=importlib.metadata.version('kagglesdk'),
                  permission_mutations=0, new_jobs=0, metric_calls=0, gpu_hours=0,
                  audio_downloads=0, resources=[])
    session = None
    try:
        session = Session(account, dest/'transport', {'GetIamPolicy', 'GetDataset', 'GetKernel'},
                          read_only_account_lock=True)
        session.operation = 'v21_read_sharing_metadata_and_policy_only'
        with session.api.build_kaggle_client() as client:
            kernel_req = ApiGetKernelRequest()
            kernel_req.user_name, kernel_req.kernel_slug = spec['ref'].split('/')
            meta = client.kernels.kernels_api_client.get_kernel(kernel_req).metadata
            assert meta.ref.removeprefix('/code/') == spec['ref']
            assert meta.current_version_number == submission['version']
            resources = [dict(ref=spec['ref'], id=submission['kernel_id'], kind='KERNELS',
                              private=meta.is_private, version=meta.current_version_number)]
            for ref in spec['datasets']:
                assert ref.split('/')[0] == account
                req = ApiGetDatasetRequest()
                req.owner_slug, req.dataset_slug = ref.split('/')
                dataset = client.datasets.dataset_api_client.get_dataset(req)
                assert dataset.ref == ref
                resources.append(dict(ref=ref, id=dataset.id, kind='DATASETS',
                                      private=dataset.is_private, version=dataset.current_version_number))
            for index, resource in enumerate(resources):
                assert resource['private'], 'Expected existing private resource'
                rid = KaggleResourceId()
                rid.type = getattr(KaggleResourceType, 'KAGGLE_RESOURCE_TYPE_'+resource['kind'])
                rid.id = resource['id']
                req = GetIamPolicyRequest()
                req.resource_id = rid
                policy = client.security.iam_client.get_iam_policy(req)
                assert policy.owner.user.avatar.user_name == account
                policy_path = dest/f'policy-{index}.json'
                put(policy_path, policy.to_dict())
                plan = SetIamPolicyRequest()
                plan.resource_id = rid
                plan.policy = viewer_plan(policy, account)
                plan_path = dest/f'proposed-private-viewer-{index}.json'
                put(plan_path, plan.to_dict())
                # Deliberately no set_iam_policy call; transport allowlist forbids it.
                result['resources'].append(dict(**resource,
                    policy=dict(path=str(policy_path), sha256=sha(policy_path)),
                    proposed_unapplied=dict(path=str(plan_path), sha256=sha(plan_path))))
        result['status'] = 'READ_ONLY_SHARING_INSPECTION_PASS'
    except BaseException as exc:
        result.update(status='READ_ONLY_SHARING_INSPECTION_FAILED', error_type=type(exc).__name__,
                      http_status=getattr(exc, 'status', None), message=redact(str(exc)))
    finally:
        if session:
            session.close()
        put(dest/'result.json', result)
    print(json.dumps(dict(receipt=str(dest/'result.json'), **result)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job_folder', type=Path)
    main(parser.parse_args().job_folder)
