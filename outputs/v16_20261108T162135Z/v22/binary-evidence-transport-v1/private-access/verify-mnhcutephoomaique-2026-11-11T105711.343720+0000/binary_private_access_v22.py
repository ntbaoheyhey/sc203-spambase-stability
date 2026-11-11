"""Share only the verified private SC203 binary evidence dataset, preserving policy."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['grant', 'verify'])
    parser.add_argument('--account', default='lquangnhtt')
    args = parser.parse_args()
    reenter()
    root = Path('outputs/v16_20261108T162135Z/v22/binary-evidence-transport-v1')
    original = read(root / 'verified.json')
    manifest = read(root / 'manifest.json')
    identity = original['identity']
    owner, slug = identity['ref'].split('/')
    assert owner == 'lquangnhtt' and original['status'] == 'VERIFIED_PRIVATE_NONEXPANDING_EVIDENCE_INVENTORY'
    assert sha(root / 'manifest.json') == original['manifest_sha256']
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(root / 'verified.json')]) == (root / 'verified.json').read_bytes()
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
    from remote_v20c import Session, ACCOUNTS
    from common import redact, mutex
    from grant_private_inputs import members
    from inspect_sharing import viewer_plan
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest, SetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    assert args.account in ACCOUNTS
    account = owner if args.action == 'grant' else args.account
    previous = [read(p) for p in (root / 'private-access').glob('*/result.json')]
    assert not any(r.get('action') == args.action and r.get('account') == account and r.get('status') == 'VERIFIED_PRIVATE_ACCESS' for r in previous), 'Reuse original passing access receipt'
    assert args.action != 'grant' or not any(r.get('permission_write_attempted') for r in previous), 'Diagnose prior write, never repeat blindly'
    dest = root / 'private-access' / (args.action + '-' + account + '-' + utc().replace(':', ''))
    progress('PRE-STEP v22/binary evidence private ' + args.action + ': authority=AUTHORIZATION.md SC203 private sharing and v22 section 5e; duplicate check=original dataset creation/id/version/private listing, prior exact-operation receipts, no new upload; account=' + account + '/GPU=0. Preserve owners/versions/bindings; verify recipients before their first cache job.')
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=utc(), action=args.action, account=account, dataset=identity['ref'], dataset_id=identity['id'],
                  version=identity['version'], new_jobs=0, metric_calls=0, gpu_hours=0, permission_write_attempted=False)
    session = guard = None
    import requests
    original_send = requests.adapters.HTTPAdapter.send
    def bounded(adapter, request, **kwargs):
        kwargs['timeout'] = (20, 45)
        return original_send(adapter, request, **kwargs)
    requests.adapters.HTTPAdapter.send = bounded
    try:
        allowed = {'ListDatasetFiles'}
        if args.action == 'grant':
            allowed |= {'ListDatasets', 'GetIamPolicy', 'SetIamPolicy'}
            guard = mutex('remote-read-' + owner)
        session = Session(account, dest / 'transport', allowed, read_only_account_lock=args.action == 'verify')
        if args.action == 'grant':
            matches = []
            for page in range(1, 101):
                rows = session.api.dataset_list(mine=True, search=slug, page=page)
                matches.extend(dict(ref=r.ref.removeprefix('/datasets/'), id=r.id, private=r.is_private, version=r.current_version_number)
                               for r in rows if r.ref.removeprefix('/datasets/') == identity['ref'])
                if not rows:
                    break
            else:
                raise ValueError('Incomplete original owner inventory')
            assert matches == [identity]
            result['owner_readback'] = matches[0]
        listing = session.api.dataset_list_files(identity['ref'] + '/' + str(identity['version']), page_size=100)
        observed = {f.name: f.total_bytes for f in listing.dataset_files}
        assert not listing.next_page_token and len(observed) == len(listing.dataset_files)
        assert observed == {p['name']: p['bytes'] for p in manifest['files']}
        result['inventory'] = observed
        if args.action == 'grant':
            resource = KaggleResourceId()
            resource.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS
            resource.id = identity['id']
            request = GetIamPolicyRequest()
            request.resource_id = resource
            with session.api.build_kaggle_client() as client:
                before = client.security.iam_client.get_iam_policy(request)
                assert before.owner.user.avatar.user_name == owner
                (dest / 'before.json').write_text(json.dumps(before.to_dict(), indent=2) + '\n')
                old = members(before)
                recipients = sorted(set(ACCOUNTS) - {owner})
                needed = {('user', name) for name in recipients}
                if not needed <= old.get('CANONICAL_ROLE_VIEWER', set()):
                    change = SetIamPolicyRequest()
                    change.resource_id = resource
                    change.policy = viewer_plan(before, owner, recipients)
                    (dest / 'intent.json').write_text(json.dumps(dict(utc=utc(), request=change.to_dict(), single_call=True), indent=2) + '\n')
                    result['permission_write_attempted'] = True
                    client.security.iam_client.set_iam_policy(change)
                after = client.security.iam_client.get_iam_policy(request)
                (dest / 'after.json').write_text(json.dumps(after.to_dict(), indent=2) + '\n')
                new = members(after)
                assert after.owner.user.avatar.user_name == owner
                assert needed <= new.get('CANONICAL_ROLE_VIEWER', set())
                assert all(m <= new.get(role, set()) for role, m in old.items())
                assert all(m == new.get(role, set()) for role, m in old.items() if role != 'CANONICAL_ROLE_VIEWER')
                result['recipients'] = recipients
        result.update(status='VERIFIED_PRIVATE_ACCESS', mounted_hashes_required=True)
    except BaseException as exc:
        result.update(status='PARKED_PRIVATE_ACCESS', error_type=type(exc).__name__, message=redact(str(exc)))
    finally:
        if session:
            session.close()
        if guard:
            guard.close()
        requests.adapters.HTTPAdapter.send = original_send
    (dest / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    paths = [dest]
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## ' + utc() + ' — binary evidence private access\n\n- Item: ' + result['status'] + '.\n- Evidence: `' + str(dest / 'result.json') + '`.\n- Attempts: one bounded original-resource operation; no upload or science.\n- Next alternative: diagnose the retained status; use original owner-local jobs or a verified private kernel transport, without repeating a denied write.\n- User decision: none for already-authorized private alternatives; no public access or gate waiver.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT v22/binary evidence private ' + args.action + ': ' + result['status'] + '; evidence=' + str(dest / 'result.json'))
    checkpoint('v22 binary evidence private ' + args.action + ' ' + account,
               'Verify all required recipient inputs before dispatching unique train-cache owners; monitor original EC and blend; prepare matched GPU profile.', paths)
    print(json.dumps({'status': result['status'], 'receipt': str(dest / 'result.json')}), flush=True)


if __name__ == '__main__':
    main()
