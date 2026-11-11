"""Read-only verification of Kaggle's expanded original metadata inventory."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

ROOT = Path('outputs/v16_20261108T162135Z/v22/blend-metadata-transport-v1')
reenter()
manifest = read(ROOT/'manifest.json')
owner, ref = manifest['owner'], manifest['dataset']
assert (ROOT/'created.json').is_file()
assert not (ROOT/'expanded-verified.json').exists()
members_pin = next(p for p in manifest['files'] if p['name'] == 'members.json')
assert sha(members_pin['source']) == members_pin['sha256']
members = read(members_pin['source'])
expected = {'blend-original-metadata-v22/'+p['path']: p['bytes'] for p in members['files']}
assert len(expected) == len(members['files'])
expected['members.json'] = members_pin['bytes']
dest = ROOT/'operations'/('verify-expanded-'+utc().replace(':', ''))
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/verify expanded original metadata: authority=v22 private SC203 access and section 5e; duplicate check=one original creation, preserved 403 and partial-listing receipts, zero upload/grant/job/metric retry; account='+owner+', GPU=0. Repair local SDK version-path format from owner/slug/versions/1 to documented owner/slug/1; prior attempt made no file-list request. Diagnose automatic archive expansion using complete paginated listing and original member inventory; byte hashes still required on mount.')
record = dict(utc=utc(), dataset=ref, account=owner, members_sha256=members_pin['sha256'], pages=[],
              scientific_metric_calls=0, new_jobs=0, gpu_hours=0, downloads=0, permission_writes=0)
session = None
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
from remote_v20c import Session
from common import redact
import requests
original_send = requests.adapters.HTTPAdapter.send
def bounded_send(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded_send
try:
    session = Session(owner, dest/'transport', {'ListDatasets', 'ListDatasetFiles', 'GetIamPolicy'}, read_only_account_lock=True)
    matches = []
    for page in range(1, 101):
        rows = session.api.dataset_list(mine=True, search='sc203-v22-original-dev-metadata', page=page)
        matches += [dict(ref=r.ref.removeprefix('/datasets/'), id=r.id, private=r.is_private,
                         version=r.current_version_number) for r in rows if r.ref.removeprefix('/datasets/') == ref]
        if not rows:
            break
    else:
        raise ValueError('Incomplete owner inventory')
    assert len(matches) == 1 and matches[0]['private'] and matches[0]['version'] == 1
    record['identity'] = matches[0]
    observed, token, seen_tokens = {}, None, set()
    for page in range(1, 1001):
        listing = session.api.dataset_list_files(ref+'/1', page_token=token, page_size=1000)
        values = {f.name: f.total_bytes for f in listing.dataset_files}
        assert values and len(values) == len(listing.dataset_files) and not (set(values) & set(observed))
        assert all(name in expected and expected[name] == size for name, size in values.items()), 'Unexpected expanded member or size'
        observed.update(values)
        record['pages'].append(dict(page=page, files=len(values), first=min(values), last=max(values),
            listing_sha256=hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()))
        if not listing.next_page_token:
            break
        token = listing.next_page_token
        assert token not in seen_tokens, 'Pagination cycle'
        seen_tokens.add(token)
    else:
        raise ValueError('Incomplete expanded dataset inventory')
    assert observed == expected, 'Missing expanded original members'
    record.update(status='VERIFIED_PRIVATE_EXPANDED_METADATA_INVENTORY', files=len(observed),
                  byte_verification='REQUIRED_AT_MOUNT_BEFORE_SCIENTIFIC_USE', dataset_id=matches[0]['id'])
    from kagglesdk.security.types.iam_service import GetIamPolicyRequest
    from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType
    resource = KaggleResourceId()
    resource.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_DATASETS
    resource.id = matches[0]['id']
    req = GetIamPolicyRequest(); req.resource_id = resource
    try:
        with session.api.build_kaggle_client() as client:
            policy = client.security.iam_client.get_iam_policy(req)
        assert policy.owner.user.avatar.user_name == owner
        (dest/'owner-policy.json').write_text(json.dumps(policy.to_dict(), indent=2)+'\n')
        record['owner_policy'] = dict(path=str(dest/'owner-policy.json'), sha256=sha(dest/'owner-policy.json'))
    except Exception as exc:
        record['iam_readback'] = dict(status='PARKED', error_type=type(exc).__name__, message=redact(str(exc)))
    with (ROOT/'expanded-verified.json').open('x') as stream:
        stream.write(json.dumps(record, indent=2)+'\n')
except Exception as exc:
    record.update(status='PARKED_EXPANDED_METADATA_DIAGNOSIS', error_type=type(exc).__name__, message=redact(str(exc)))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = original_send
(dest/'result.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+record['utc']+' — original metadata archive expansion\n\n- Item: '+record['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: original upload preserved; new read-only paginated inventory, no repeated GetDataset, upload, grant or scientific call.\n- Next alternative: verify exact expanded member hashes inside the owner or a verified recipient CPU session; keep original two-file assumption and failed readbacks as evidence.\n- User decision: none for this transport-only alternative; integrity and private visibility remain required.\n')
progress('RESULT v22/expanded metadata inventory: '+record['status']+'; evidence='+str(dest/'result.json'))
paths = [dest, 'docs/v21/BLOCKED.md']
if (ROOT/'expanded-verified.json').exists():
    paths.append(ROOT/'expanded-verified.json')
checkpoint('v22 verify expanded original metadata inventory',
    'Verify original private recipient access and mounted metadata hashes; prepare unique blend scoring owner. Continue original Phase R polling; both training arms remain gated.', paths)
print(json.dumps(dict(status=record['status'], files=record.get('files'), pages=len(record['pages']), receipt=str(dest/'result.json'))), flush=True)
