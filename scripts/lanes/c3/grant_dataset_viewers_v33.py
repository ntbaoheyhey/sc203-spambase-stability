"""Add private dataset readers through DatasetSettings, retaining every other field."""
import argparse
import copy
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path

from account_pool_c3 import c3_guard, member_keys, metadata
from dispatch_io import write_json
from kaggle_access import ALLOWED, authenticate

SETTINGS = {'title', 'subtitle', 'description', 'isPrivate', 'keywords', 'licenses',
            'collaborators', 'data', 'expectedUpdateFrequency', 'userSpecifiedSources'}


def add_readers(info, recipients):
    assert info['isPrivate'] is True, 'Existing dataset must be private'
    settings = {key: copy.deepcopy(value) for key, value in info.items() if key in SETTINGS}
    old = settings.get('collaborators', [])
    names = {row.get('username') for row in old}
    settings['collaborators'] = old + [dict(username=name, role='READER')
                                     for name in sorted(set(recipients) - names)]
    assert {k: v for k, v in settings.items() if k != 'collaborators'} == {
        k: v for k, v in info.items() if k in SETTINGS and k != 'collaborators'}
    return settings


def main(ref, recipients):
    from kagglesdk.datasets.types.dataset_api_service import (
        ApiGetDatasetMetadataRequest, ApiUpdateDatasetMetadataRequest)
    from kagglesdk.datasets.types.dataset_types import DatasetSettings
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    lease = c3_guard()
    assert recipients and set(recipients) <= set(lease['leases']['C3'])
    owner, slug = ref.split('/')
    assert owner in ALLOWED and slug.startswith('sc203-')
    key = hashlib.sha256(('dataset:' + ref).encode()).hexdigest()[:20]
    lock = Path.home() / 'Documents/ChatGPT/sc203/.worktrees/research-v5-panel/outputs/account-onboarding/20261119/access' / (key + '.lock')
    assert lock.is_file(), 'Canonical lock required'
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    destination = Path('outputs/lanes/c3/access') / (key + '-dataset-settings-' + stamp + '.json')
    with lock.open('r') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        api = authenticate(owner)
        before_meta = metadata(api, 'dataset', ref)
        assert before_meta['private']
        get = ApiGetDatasetMetadataRequest()
        get.owner_slug, get.dataset_slug = owner, slug
        rid = KaggleResourceId(); rid.id = before_meta['id']
        rid.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS
        iam = GetIamPolicyRequest(); iam.resource_id = rid
        with api.build_kaggle_client() as client:
            before_policy = client.security.iam_client.get_iam_policy(iam)
            assert before_policy.owner.user.avatar.user_name == owner
            before = client.datasets.dataset_api_client.get_dataset_metadata(get).info.to_dict()
            assert before['ownerUser'] == owner and before['datasetId'] == before_meta['id']
            proposed = add_readers(before, set(recipients) - {owner})
            settings = DatasetSettings.from_dict(proposed)
            assert settings.is_private is True
            # Ensure the two supported read APIs agree before any replacement.
            current_names = {row.get('username') for row in before.get('collaborators', [])}
            policy_names = {m.get('user', {}).get('userName') or m.get('user', {}).get('avatar', {}).get('userName')
                            for b in before_policy.to_dict().get('bindings', []) for m in b.get('members', [])}
            assert policy_names <= current_names, 'Settings omitted an existing IAM member'
            receipt = dict(utc=datetime.now(timezone.utc).isoformat(), ref=ref, recipients=sorted(recipients),
                           before_metadata=before_meta, before_settings=before, proposed_settings=proposed,
                           endpoint='datasets.DatasetApiService/UpdateDatasetMetadata', automatic_retry=False)
            write_json(destination.with_name(key + '-dataset-settings-intent.json'), receipt)
            assert c3_guard() == lease
            if set(recipients) - {owner} - current_names:
                update = ApiUpdateDatasetMetadataRequest()
                update.owner_slug, update.dataset_slug = owner, slug
                update.settings = settings
                try:
                    response = client.datasets.dataset_api_client.update_dataset_metadata(update)
                    receipt['response_errors'] = list(response.errors)
                    assert not response.errors, 'Dataset update returned errors'
                except Exception as error:
                    receipt.update(status='WRITE_FAILED_READBACK_REQUIRED', error_type=type(error).__name__,
                                   http_status=getattr(getattr(error, 'response', None), 'status_code', None))
                    write_json(destination, receipt)
                    raise RuntimeError('Dataset sharing write failed; inspect the safe receipt and read back before retry') from None
            after = client.datasets.dataset_api_client.get_dataset_metadata(get).info.to_dict()
            after_policy = client.security.iam_client.get_iam_policy(iam)
        after_meta = metadata(api, 'dataset', ref)
        assert after_meta == before_meta, 'Owner/privacy/version changed'
        assert after_policy.owner.user.id == before_policy.owner.user.id
        before_keys, after_keys = member_keys(before_policy), member_keys(after_policy)
        assert all(values <= after_keys.get(role, set()) for role, values in before_keys.items())
        assert {k: v for k, v in after.items() if k in SETTINGS and k != 'collaborators'} == {
            k: v for k, v in before.items() if k in SETTINGS and k != 'collaborators'}
        viewers = {row.get('username') for row in after.get('collaborators', []) if row.get('role') == 'READER'}
        existing = {row.get('username') for row in before.get('collaborators', [])}
        assert set(recipients) - {owner} <= viewers | existing
        readbacks = []
        for recipient in sorted(set(recipients)):
            observed = metadata(authenticate(recipient), 'dataset', ref)
            assert observed == before_meta
            readbacks.append(dict(recipient=recipient, metadata=observed))
        receipt.update(status='PRIVATE_VIEWERS_VERIFIED', after_metadata=after_meta,
                       after_settings=after, readbacks=readbacks)
        write_json(destination, receipt)
        print(json.dumps(dict(status=receipt['status'], ref=ref, recipients=sorted(recipients),
                              private=after_meta['private'], version=after_meta['version'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('ref'); parser.add_argument('recipients', nargs='+')
    args = parser.parse_args()
    main(args.ref, args.recipients)
